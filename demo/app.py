import asyncio
import json
import os
from pathlib import Path

import aiohttp
from aiohttp import web

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
SYSTEM_PROMPT = (
    "تو وان نکس هستی؛ یک دستیار هوش مصنوعی فارسی‌زبان. "
    "شفاف، دقیق و مفید پاسخ بده. اگر پاسخ چیزی را نمی‌دانی، صادقانه بگو. "
    "پاسخ را متناسب با درخواست کاربر کوتاه یا مفصل تنظیم کن. "
    "برای خوانایی می‌توانی از Markdown ساده استفاده کنی."
)
MAX_MESSAGES = 40
MAX_MESSAGE_CHARS = 12_000
MAX_TOTAL_CHARS = 80_000


def demo_mode_enabled():
    return os.getenv("DEMO_MODE", "").strip().lower() in {"1", "true", "yes"}


def json_error(status, code, detail, *, upstream_status=None, retryable=False):
    body = {"error": {"code": code, "detail": detail, "retryable": retryable}}
    if upstream_status is not None:
        body["error"]["upstream_status"] = upstream_status
    return web.json_response(body, status=status)


async def home(request):
    return web.FileResponse(STATIC_DIR / "index.html")


async def health(request):
    return web.json_response({
        "status": "ok",
        "demo_mode": demo_mode_enabled(),
        "provider_configured": bool(os.getenv("OPENAI_API_KEY")),
        "model_configured": bool(os.getenv("MODEL_ID")),
        "provider": "openrouter" if "openrouter.ai" in os.getenv("OPENAI_BASE_URL", "") else "openai-compatible",
        "configured_model": os.getenv("MODEL_ID", "") or None,
    })


def validate_messages(payload):
    if not isinstance(payload, dict):
        return None, "بدنه درخواست باید یک شیء JSON باشد."
    messages = payload.get("messages")
    if not isinstance(messages, list) or not 1 <= len(messages) <= MAX_MESSAGES:
        return None, f"تعداد پیام‌ها باید بین ۱ تا {MAX_MESSAGES} باشد."
    total_chars = 0
    clean = []
    for item in messages:
        if not isinstance(item, dict) or item.get("role") not in {"user", "assistant"}:
            return None, "ساختار پیام یا نقش آن معتبر نیست."
        content = item.get("content")
        if not isinstance(content, str) or not content.strip():
            return None, "متن پیام نمی‌تواند خالی باشد."
        if len(content) > MAX_MESSAGE_CHARS:
            return None, "طول یکی از پیام‌ها بیش از حد مجاز است."
        total_chars += len(content)
        clean.append({"role": item["role"], "content": content})
    if total_chars > MAX_TOTAL_CHARS:
        return None, "حجم کل گفتگو بیش از حد مجاز است."
    if clean[-1]["role"] != "user":
        return None, "آخرین پیام گفتگو باید از طرف کاربر باشد."
    return clean, None


def provider_error(status):
    if status == 401:
        return json_error(502, "provider_auth", "کلید API پذیرفته نشد (HTTP 401). کلید OpenRouter را بررسی کن.")
    if status == 403:
        return json_error(502, "provider_forbidden", "درخواست توسط سرویس یا لایه امنیتی آن رد شد (HTTP 403). ممکن است محدودیت شبکه، IP یا سیاست حساب باشد.", upstream_status=403)
    if status == 402:
        return json_error(502, "provider_payment", "سرویس برای این درخواست اعتبار کافی ندارد یا مدل رایگان در دسترس نیست.", upstream_status=402)
    if status == 429:
        return json_error(502, "provider_rate_limit", "سهمیه یا محدودیت درخواست فعال شده؛ کمی بعد دوباره تلاش کن.", upstream_status=429, retryable=True)
    if status >= 500:
        return json_error(502, "provider_unavailable", f"سرویس مدل موقتاً خطا دارد (HTTP {status}).", upstream_status=status, retryable=True)
    return json_error(502, "provider_request", f"سرویس مدل درخواست را نپذیرفت (HTTP {status}).", upstream_status=status)


async def chat(request):
    try:
        payload = await request.json()
    except (json.JSONDecodeError, aiohttp.ContentTypeError):
        return json_error(400, "invalid_json", "بدنه درخواست باید JSON معتبر باشد.")
    messages, error = validate_messages(payload)
    if error:
        return json_error(400, "invalid_messages", error)

    if demo_mode_enabled():
        last_user_message = next(m["content"] for m in reversed(messages) if m["role"] == "user")
        return web.json_response({
            "answer": f"پیامت دریافت شد: «{last_user_message[:1000]}»\n\nاین یک پاسخ نمایشی است؛ هنوز به مدل واقعی وصل نشده‌ام.",
            "model": "demo/mock",
            "provider": "demo",
        })

    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    model = os.getenv("MODEL_ID", "").strip()
    base_url = os.getenv("OPENAI_BASE_URL", "https://openrouter.ai/api/v1").strip().rstrip("/")
    if not api_key or not model:
        return json_error(503, "not_configured", "مدل هنوز پیکربندی نشده است.")

    provider_messages = [{"role": "system", "content": SYSTEM_PROMPT}, *messages[-20:]]
    timeout = aiohttp.ClientTimeout(total=90, connect=15)
    try:
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(
                f"{base_url}/chat/completions",
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                json={"model": model, "messages": provider_messages, "temperature": 0.7, "max_tokens": 700},
            ) as response:
                if response.status >= 400:
                    return provider_error(response.status)
                try:
                    data = await response.json()
                    choice = data["choices"][0]
                    answer = choice["message"]["content"]
                except (json.JSONDecodeError, KeyError, IndexError, TypeError):
                    return json_error(502, "invalid_provider_response", "پاسخ دریافتی از سرویس مدل ساختار معتبری نداشت.")
                if isinstance(answer, list):
                    answer = "".join(
                        part.get("text", "") for part in answer if isinstance(part, dict)
                    )
                if not isinstance(answer, str) or not answer.strip():
                    return json_error(502, "empty_provider_response", "مدل پاسخ متنی معتبری برنگرداند.")
                actual_model = data.get("model") or model
                return web.json_response({
                    "answer": answer.strip(),
                    "model": actual_model,
                    "requested_model": model,
                    "provider": "openrouter" if "openrouter.ai" in base_url else "openai-compatible",
                    "usage": data.get("usage"),
                    "request_id": data.get("id"),
                })
    except asyncio.TimeoutError:
        return json_error(504, "provider_timeout", "زمان پاسخ‌گویی مدل تمام شد؛ دوباره تلاش کن.", retryable=True)
    except aiohttp.ClientConnectorError:
        return json_error(502, "network_unreachable", "به میزبان سرویس مدل وصل نشدیم؛ دسترسی شبکه یا DNS را بررسی کن.", retryable=True)
    except aiohttp.ClientSSLError:
        return json_error(502, "tls_error", "برقراری ارتباط امن با سرویس مدل ناموفق بود؛ گواهی یا مسیر شبکه را بررسی کن.")
    except aiohttp.ClientError:
        return json_error(502, "network_error", "ارتباط با سرویس مدل قطع شد؛ اتصال اینترنت را بررسی کن.", retryable=True)


def create_app():
    app = web.Application(client_max_size=512 * 1024)
    app.router.add_get("/", home)
    app.router.add_get("/api/health", health)
    app.router.add_post("/api/chat", chat)
    app.router.add_static("/static/", STATIC_DIR, show_index=False)
    return app


app = create_app()

if __name__ == "__main__":
    web.run_app(app, host="0.0.0.0", port=8000)
