from fastapi.testclient import TestClient

import demo.app as app_module

client = TestClient(app_module.app)


def test_health_does_not_expose_secrets(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("MODEL_ID", raising=False)
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "demo_mode": False,
        "provider_configured": False,
        "model_configured": False,
    }


def test_chat_requires_server_side_provider_config(monkeypatch):
    monkeypatch.delenv("DEMO_MODE", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("MODEL_ID", raising=False)
    response = client.post(
        "/api/chat",
        json={"messages": [{"role": "user", "content": "سلام"}]},
    )
    assert response.status_code == 503
    assert "پیکربندی نشده" in response.json()["detail"]


def test_homepage_is_served():
    response = client.get("/")
    assert response.status_code == 200
    assert "وان نکس" in response.text


def test_chat_uses_mocked_provider_and_returns_answer(monkeypatch):
    monkeypatch.delenv("DEMO_MODE", raising=False)
    monkeypatch.setenv("OPENAI_API_KEY", "test-token")
    monkeypatch.setenv("MODEL_ID", "Qwen/Qwen3.5-9B")
    monkeypatch.setenv("OPENAI_BASE_URL", "https://router.huggingface.co/v1")

    captured = {}

    class FakeResponse:
        def raise_for_status(self):
            return None

        def json(self):
            return {
                "choices": [
                    {"message": {"content": "سلام! من وان نکس هستم."}}
                ]
            }

    class FakeAsyncClient:
        def __init__(self, *args, **kwargs):
            captured["timeout"] = kwargs.get("timeout")

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, traceback):
            return False

        async def post(self, url, headers, json):
            captured["url"] = url
            captured["headers"] = headers
            captured["payload"] = json
            return FakeResponse()

    monkeypatch.setattr(app_module.httpx, "AsyncClient", FakeAsyncClient)

    response = client.post(
        "/api/chat",
        json={"messages": [{"role": "user", "content": "سلام"}]},
    )

    assert response.status_code == 200
    assert response.json() == {
        "answer": "سلام! من وان نکس هستم.",
        "model": "Qwen/Qwen3.5-9B",
    }
    assert captured["url"] == (
        "https://router.huggingface.co/v1/chat/completions"
    )
    assert captured["headers"]["Authorization"] == "Bearer test-token"
    assert captured["payload"]["messages"][0]["role"] == "system"
    assert captured["payload"]["messages"][-1] == {
        "role": "user",
        "content": "سلام",
    }


def test_chat_maps_provider_rate_limit_to_safe_error(monkeypatch):
    import httpx

    monkeypatch.delenv("DEMO_MODE", raising=False)
    monkeypatch.setenv("OPENAI_API_KEY", "test-token")
    monkeypatch.setenv("MODEL_ID", "Qwen/Qwen3.5-9B")

    class FakeResponse:
        status_code = 429

        def raise_for_status(self):
            request = httpx.Request("POST", "https://provider.invalid")
            response = httpx.Response(429, request=request)
            raise httpx.HTTPStatusError(
                "rate limited", request=request, response=response
            )

    class FakeAsyncClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, traceback):
            return False

        async def post(self, *args, **kwargs):
            return FakeResponse()

    monkeypatch.setattr(app_module.httpx, "AsyncClient", FakeAsyncClient)

    response = client.post(
        "/api/chat",
        json={"messages": [{"role": "user", "content": "سلام"}]},
    )

    assert response.status_code == 502
    assert "محدودیت درخواست" in response.json()["detail"]
    assert "test-token" not in response.text



def test_demo_mode_works_without_credentials_and_makes_no_provider_call(monkeypatch):
    monkeypatch.setenv("DEMO_MODE", "1")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("MODEL_ID", raising=False)

    response = client.post(
        "/api/chat",
        json={"messages": [{"role": "user", "content": "سلام وان نکس"}]},
    )

    assert response.status_code == 200
    assert response.json()["model"] == "demo/mock"
    assert "سلام وان نکس" in response.json()["answer"]
    assert "پاسخ نمایشی" in response.json()["answer"]

    health = client.get("/api/health")
    assert health.json()["demo_mode"] is True
