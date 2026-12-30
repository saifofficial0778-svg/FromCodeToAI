"""Chatbot API tests — Groq aur Supabase mock hain, asli key nahi chahiye."""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("GROQ_API_KEY", "test-key")

from fastapi.testclient import TestClient

import app.api.routes.chat as chat_route
from app.core.rate_limit import reset_rate_limits
from app.main import app

client = TestClient(app)


def setup_function():
    reset_rate_limits()


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_empty_question_rejected():
    response = client.post("/chat", json={"question": "   "})
    assert response.status_code == 422


def test_too_long_question_rejected():
    response = client.post("/chat", json={"question": "x" * 501})
    assert response.status_code == 422


def test_chat_streams_answer(monkeypatch):
    async def fake_ask(question, resume_text, history):
        assert history == []
        assert "Mohd Saif" in resume_text
        yield "Hello "
        yield "from the candidate."

    monkeypatch.setattr(chat_route, "ask_candidate", fake_ask)
    monkeypatch.setattr(chat_route, "log_chat", lambda **kwargs: None)

    response = client.post("/chat", json={"question": "Who is Mohd Saif?"})
    assert response.status_code == 200
    assert response.text == "Hello from the candidate."


def test_rate_limit_returns_429(monkeypatch):
    async def fake_ask(question, resume_text, history):
        yield "ok"

    monkeypatch.setattr(chat_route, "ask_candidate", fake_ask)
    monkeypatch.setattr(chat_route, "log_chat", lambda **kwargs: None)

    for _ in range(20):
        assert client.post("/chat", json={"question": "hi"}).status_code == 200

    response = client.post("/chat", json={"question": "hi"})
    assert response.status_code == 429
    assert "Retry-After" in response.headers
