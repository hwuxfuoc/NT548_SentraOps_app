from fastapi.testclient import TestClient

from app import main
from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_metrics_exposed():
    client.get("/health")
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "http_requests_total" in response.text


def test_chat_returns_answer(monkeypatch):
    # Mock RAG + Ollama: test không cần Chroma/Ollama thật
    monkeypatch.setattr(main, "rag_query", lambda q: "GitOps uses Git as source of truth.")

    async def fake_ollama(prompt, context):
        return f"answer based on: {context}"

    monkeypatch.setattr(main, "call_ollama", fake_ollama)

    response = client.post("/chat", json={"query": "What is GitOps?"})
    assert response.status_code == 200
    body = response.json()
    assert body["blocked"] is False
    assert "GitOps uses Git" in body["response"]


def test_chat_returns_503_when_backend_down(monkeypatch):
    def broken_rag(q):
        raise ConnectionError("chroma unreachable")

    monkeypatch.setattr(main, "rag_query", broken_rag)
    response = client.post("/chat", json={"query": "hi"})
    assert response.status_code == 503


def test_chat_blocked_by_guardrail(monkeypatch):
    monkeypatch.setattr(main, "check_input", lambda q: (False, "pii"))
    response = client.post("/chat", json={"query": "my phone is 0901234567"})
    assert response.status_code == 200
    assert response.json() == {"response": "", "blocked": True, "block_reason": "pii"}