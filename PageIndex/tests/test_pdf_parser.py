"""Tests for page extraction and page numbering."""

import pymupdf
import pytest

from core.pdf_parser import extract_pages, get_page_text


def test_extract_pages_preserves_text_and_numbers(tmp_path):
    path = tmp_path / "sample.pdf"
    with pymupdf.open() as doc:
        page = doc.new_page()
        page.insert_text((72, 72), "1. Introduction")
        page.insert_text((72, 100), "Repeated line")
        page.insert_text((72, 120), "Repeated line")
        doc.new_page().insert_text((72, 72), "2. Details")
        doc.save(path)

    pages = extract_pages(str(path))
    assert [number for number, _ in pages] == [1, 2]
    assert pages[0][1].count("Repeated line") == 2
    assert "2. Details" in get_page_text(pages, 2, 2)
    assert "Introduction" not in get_page_text(pages, 2, 2)


def test_page_text_removes_internal_toc_marker():
    pages = [(1, "<<TOC_BLOCK>>\n1. Introduction .... 2")]
    assert get_page_text(pages, 1, 1) == "1. Introduction .... 2"
