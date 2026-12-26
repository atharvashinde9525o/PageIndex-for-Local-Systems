import pytest

from core import chatbot, index_builder


def test_verification_keeps_only_approved_candidates(monkeypatch):
    monkeypatch.setattr(index_builder, "call_llm", lambda *a, **k: '{"accepted":["2"]}')
    tree = index_builder.build_index(
        [(1, "1. Introduction\nText"), (2, "2. Results\nResult text")],
        add_summaries=False, add_description=False,
    )
    assert [node["title"] for node in tree["children"]] == ["Results"]


def test_invalid_verification_is_reported(monkeypatch):
    monkeypatch.setattr(index_builder, "call_llm", lambda *a, **k: "not JSON")
    with pytest.raises(ValueError, match="invalid JSON"):
        index_builder.build_index([(1, "1. Introduction")], False, False)


def test_chatbot_rejects_unretrieved_citations(monkeypatch):
    from types import SimpleNamespace
    responses = iter([
        SimpleNamespace(content=None, tool_calls=[SimpleNamespace(
            id="1", function=SimpleNamespace(name="search_document", arguments='{"query":"annual leave"}')
        )]),
        SimpleNamespace(content="Answer [p. 99]", tool_calls=None),
    ])
    monkeypatch.setattr(chatbot, "call_with_tools", lambda *a, **k: next(responses))
    monkeypatch.setattr(chatbot, "call_llm", lambda *a, **k: "Answer [p. 99]")
    result = chatbot.answer_question("annual leave", {"children": []}, [(1, "Annual leave is 20 days.")])
    assert result["citations"] == []
    assert "couldn't verify" in result["answer"]


def test_invalid_citation_is_repaired_from_evidence(monkeypatch):
    from types import SimpleNamespace
    responses = iter([
        SimpleNamespace(content=None, tool_calls=[SimpleNamespace(
            id="1", function=SimpleNamespace(name="search_document", arguments='{"query":"annual leave"}')
        )]),
        SimpleNamespace(content="Leave is 20 days.", tool_calls=None),
    ])
    monkeypatch.setattr(chatbot, "call_with_tools", lambda *a, **k: next(responses))
    monkeypatch.setattr(chatbot, "call_llm", lambda *a, **k: "Leave is 20 days. [p. 1]")
    result = chatbot.answer_question("annual leave", {"children": []}, [(1, "Annual leave is 20 days.")])
    assert result["citations"] == [1]


def test_chatbot_does_not_call_llm_without_matches(monkeypatch):
    from types import SimpleNamespace
    monkeypatch.setattr(chatbot, "call_with_tools", lambda *a, **k: SimpleNamespace(
        content="Hello! I can help with this document.", tool_calls=None
    ))
    result = chatbot.answer_question("Hello", {"children": []}, [])
    assert result["answer"].startswith("Hello!")
    assert result["citations"] == []
