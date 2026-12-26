import pytest

from core.index_builder import build_index
from core.pdf_parser import TOC_TAG
from core.retriever import retrieve


def test_printed_contents_matches_unnumbered_body_on_physical_pages():
    pages = [
        (1, TOC_TAG + "\n1 Introduction        1\n1.1 Background        1\n2 Results        3"),
        (2, "Introduction\nSome text.\nBackground\nMore text."),
        (3, "More background."),
        (4, "Results\nThe result is 42."),
    ]
    tree = build_index(pages, add_summaries=False, add_description=False, verify_with_llm=False)
    first, second = tree["children"]
    assert (first["title"], first["start_index"], first["end_index"]) == ("Introduction", 2, 3)
    assert first["children"][0]["title"] == "Background"
    assert (second["title"], second["start_index"]) == ("Results", 4)


def test_headingless_document_uses_physical_pages():
    tree = build_index([(1, "First page."), (2, "Second page.")], False, False, verify_with_llm=False)
    assert [node["title"] for node in tree["children"]] == ["Page 1", "Page 2"]


def test_empty_document_has_clear_error():
    with pytest.raises(ValueError, match="No readable document text"):
        build_index([(1, "")], False, False)


def test_retrieval_does_not_quote_printed_contents():
    pages = [(1, TOC_TAG + "\n1 Leave policy        1"), (2, "Leave policy\nLeave is 20 days.")]
    tree = build_index(pages, False, False, verify_with_llm=False)
    answer = retrieve("Leave policy", tree, pages)["answer"]
    assert "[p. 1]" not in answer
    assert "[p. 2]" in answer
