from core.heading_detector import detect_headings


def test_detects_numbered_heading_on_a_page() -> None:
    pages = [(1, "1. Introduction\nSome document text.")]

    headings = detect_headings(pages)

    assert headings == [
        {
            "structure": "1",
            "title": "Introduction",
            "start_index": 1,
        }
    ]
