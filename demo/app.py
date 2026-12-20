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
    "پاسخ را متناسب با درخواست کاربر کوتاه یا مفصل تنظیم کن."
)
MAX_MESSAGES = 40
MAX_MESSAGE_CHARS = 12_000
MAX_TOTAL_CHARS = 80_000


def demo_mode_enabled():
    return os.getenv("DEMO_MODE", "").strip().lower() in {"1", "true", "yes"}


def json_error(status, detail):
    return web.json_response({"detail": detail}, status=status)


async def home(request):
    return web.FileResponse(STATIC_DIR / "index.html")


async def health(request):
    return web.json_response({
        "status": "ok",
        "demo_mode": demo_mode_enabled(),
        "provider_configured": bool(os.getenv("OPENAI_API_KEY")),
        "model_configured": bool(os.getenv("MODEL_ID")),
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


async def chat(request):
    try:
        payload = await request.json()
    except (json.JSONDecodeError, aiohttp.ContentTypeError):
        return json_error(400, "بدنه درخواست باید JSON معتبر باشد.")

    messages, error = validate_messages(payload)
    if error:
        return json_error(400, error)

    if demo_mode_enabled():
        last_user_message = next(
            (message["content"] for message in reversed(messages) if message["role"] == "user"),
            "",
        )
        return web.json_response({
            "answer": (
                f"پیامت دریافت شد: «{last_user_message[:1000]}»\n\n"
                "این یک پاسخ نمایشی است؛ هنوز به مدل واقعی وصل نشده‌ام."
            ),
            "model": "demo/mock",
        })

    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    model = os.getenv("MODEL_ID", "").strip()
    base_url = os.getenv(
        "OPENAI_BASE_URL", "https://router.huggingface.co/v1"
    ).strip().rstrip("/")

    if not api_key or not model:
        return json_error(
            503,
            "مدل هنوز پیکربندی نشده است. مدیر سرویس باید کلید API و شناسه مدل را تنظیم کند.",
        )

    provider_messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    provider_messages.extend(messages[-20:])
    timeout = aiohttp.ClientTimeout(total=90, connect=15)

    try:
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(
                f"{base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": model,
                    "messages": provider_messages,
                    "temperature": 0.7,
                    "max_tokens": 700,
                },
            ) as response:
                if response.status >= 400:
                    status = response.status
                    if status in (401, 403):
                        detail = "احراز هویت سرویس مدل ناموفق بود. تنظیمات کلید API را بررسی کنید."
                    elif status == 429:
                        detail = "محدودیت درخواست سرویس مدل فعال شده است. کمی بعد دوباره تلاش کن."
                    else:
                        detail = f"سرویس مدل خطا برگرداند (HTTP {status})."
                    return json_error(502, detail)
                data = await response.json()
                answer = data["choices"][0]["message"]["content"]
                if not isinstance(answer, str) or not answer.strip():
                    raise ValueError("Empty provider response")
                return web.json_response({"answer": answer.strip(), "model": model})
    except asyncio.TimeoutError:
        return json_error(504, "پاسخ‌گویی مدل بیش از حد طول کشید. دوباره تلاش کن.")
    except (aiohttp.ClientError, asyncio.TimeoutError):
        return json_error(502, "اتصال به سرویس مدل برقرار نشد.")
    except (KeyError, IndexError, TypeError, ValueError):
        return json_error(502, "پاسخ سرویس مدل قابل پردازش نبود.")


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
