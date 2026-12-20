from fastapi.testclient import TestClient

from demo.app import app

client = TestClient(app)


def test_health_does_not_expose_secrets(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("MODEL_ID", raising=False)
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "provider_configured": False,
        "model_configured": False,
    }


def test_chat_requires_server_side_provider_config(monkeypatch):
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
