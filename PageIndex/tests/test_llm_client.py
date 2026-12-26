from types import SimpleNamespace

import pytest

from core import llm_client


def test_reasoning_model_budget_and_empty_response(monkeypatch):
    captured = {}

    def create(**kwargs):
        captured.update(kwargs)
        return SimpleNamespace(choices=[
            SimpleNamespace(finish_reason="length", message=SimpleNamespace(content=None))
        ])

    client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
    monkeypatch.setattr(llm_client, "OpenAI", lambda **kwargs: client)
    monkeypatch.setenv("LLM_API_KEY", "mock")
    monkeypatch.setenv("LLM_BASE_URL", "http://localhost")
    monkeypatch.setenv("MODEL_ID", "openai/gpt-oss-20b")
    with pytest.raises(ValueError, match="token limit"):
        llm_client.call_llm("test", json_mode=True, max_tokens=300)
    assert captured["max_tokens"] >= 1500
    assert captured["reasoning_effort"] == "low"
    assert captured["response_format"] == {"type": "json_object"}


def test_empty_completion_reports_reason(monkeypatch):
    choice = SimpleNamespace(finish_reason="stop", message=SimpleNamespace(content=None))
    client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(
        create=lambda **kwargs: SimpleNamespace(choices=[choice])
    )))
    monkeypatch.setattr(llm_client, "OpenAI", lambda **kwargs: client)
    monkeypatch.setenv("LLM_API_KEY", "mock")
    monkeypatch.setenv("LLM_BASE_URL", "http://localhost")
    monkeypatch.setenv("MODEL_ID", "mock")
    with pytest.raises(ValueError, match="empty response"):
        llm_client.call_llm("test")
