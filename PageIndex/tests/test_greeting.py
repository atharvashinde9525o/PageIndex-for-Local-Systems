import json
from types import SimpleNamespace

from core import chatbot


def test_model_can_greet_without_search(monkeypatch):
    monkeypatch.setattr(chatbot, "call_with_tools", lambda *a, **k: SimpleNamespace(
        content="Good to see you! Ask me about the document.", tool_calls=None
    ))
    result = chatbot.answer_question("Good to see you", {"children": []}, [])
    assert result["citations"] == []
    assert "document" in result["answer"]


def test_model_searches_and_receives_tool_context(monkeypatch):
    calls = []

    def complete(messages, tools):
        calls.append(list(messages))
        if len(calls) == 1:
            return SimpleNamespace(content=None, tool_calls=[SimpleNamespace(
                id="1", function=SimpleNamespace(name="search_document", arguments=json.dumps({"query": "annual leave"}))
            )])
        return SimpleNamespace(content="Leave is 20 days. [p. 1]", tool_calls=None)

    monkeypatch.setattr(chatbot, "call_with_tools", complete)
    result = chatbot.answer_question("Hello, what is annual leave?", {"children": []}, [(1, "Annual leave is 20 days.")])
    assert result["citations"] == [1]
    assert calls[1][-1]["role"] == "tool"
    assert "20 days" in calls[1][-1]["content"]