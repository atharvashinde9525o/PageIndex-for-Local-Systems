from core.retriever import retrieve


def test_retrieval_returns_cited_matching_page():
    tree = {"children": [{
        "title": "Leave", "structure": "2", "node_id": "0001",
        "start_index": 2, "end_index": 2,
    }]}
    result = retrieve("What is annual leave?", tree, [
        (1, "Office hours are flexible."),
        (2, "Annual leave is 20 days."),
    ])
    assert "[p. 2]" in result["answer"]
    assert result["node_id"] == "0001"


def test_no_match():
    result = retrieve("parking", {"children": []}, [(1, "Annual leave.")])
    assert result["answer"] == "Not found in this document."
