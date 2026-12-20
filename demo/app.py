import os
from typing import Literal

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")

app = FastAPI(title="One Next", version="0.1.0")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

SYSTEM_PROMPT = (
    "تو وان نکس هستی؛ یک دستیار هوش مصنوعی فارسی‌زبان. "
    "شفاف، دقیق و مفید پاسخ بده. اگر پاسخ چیزی را نمی‌دانی، صادقانه بگو. "
    "پاسخ را متناسب با درخواست کاربر کوتاه یا مفصل تنظیم کن."
)


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=12000)


class ChatRequest(BaseModel):
    messages: list[Message] = Field(min_length=1, max_length=40)


@app.get("/")
async def home():
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


@app.get("/api/health")
async def health():
    demo_mode = os.getenv("DEMO_MODE", "").strip().lower() in {"1", "true", "yes"}
    return {
        "status": "ok",
        "demo_mode": demo_mode,
        "provider_configured": bool(os.getenv("OPENAI_API_KEY")),
        "model_configured": bool(os.getenv("MODEL_ID")),
    }


@app.post("/api/chat")
async def chat(payload: ChatRequest):
    demo_mode = os.getenv("DEMO_MODE", "").strip().lower() in {"1", "true", "yes"}
    if demo_mode:
        last_user_message = next(
            (message.content for message in reversed(payload.messages) if message.role == "user"),
            "",
        )
        return {
            "answer": (
                f"پیامت دریافت شد: «{last_user_message[:1000]}»\\n\\n"
                "این یک پاسخ نمایشی است؛ هنوز به مدل واقعی وصل نشده‌ام."
            ),
            "model": "demo/mock",
        }

    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    model = os.getenv("MODEL_ID", "").strip()
    base_url = os.getenv("OPENAI_BASE_URL", "https://router.huggingface.co/v1").strip().rstrip("/")

    if not api_key or not model:
        raise HTTPException(
            status_code=503,
            detail="مدل هنوز پیکربندی نشده است. مدیر سرویس باید کلید API و شناسه مدل را تنظیم کند.",
        )

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(message.model_dump() for message in payload.messages[-20:])

    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(90.0, connect=15.0)) as client:
            response = await client.post(
                f"{base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": model,
                    "messages": messages,
                    "temperature": 0.7,
                    "max_tokens": 700,
                },
            )
            response.raise_for_status()
            data = response.json()
            answer = data["choices"][0]["message"]["content"]
            if not isinstance(answer, str) or not answer.strip():
                raise ValueError("The provider returned an empty response.")
            return {"answer": answer.strip(), "model": model}
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="پاسخ‌گویی مدل بیش از حد طول کشید. دوباره تلاش کن.")
    except httpx.HTTPStatusError as error:
        status = error.response.status_code
        if status in (401, 403):
            detail = "احراز هویت سرویس مدل ناموفق بود. تنظیمات کلید API را بررسی کنید."
        elif status == 429:
            detail = "محدودیت درخواست سرویس مدل فعال شده است. کمی بعد دوباره تلاش کن."
        else:
            detail = f"سرویس مدل خطا برگرداند (HTTP {status})."
        raise HTTPException(status_code=502, detail=detail)
    except (KeyError, IndexError, ValueError):
        raise HTTPException(status_code=502, detail="پاسخ سرویس مدل قابل پردازش نبود.")
    except httpx.RequestError:
        raise HTTPException(status_code=502, detail="اتصال به سرویس مدل برقرار نشد.")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)
