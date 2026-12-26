"""Extract PDF text by physical page, with OCR for image-only pages."""

import re

import pymupdf

TOC_TAG = "<<TOC_BLOCK>>"
TOC_ENTRY = re.compile(
    r"^\s*\d{1,3}(?:\.\d{1,3})*\.?\s+.+?(?:\.{2,}|\s{2,})\s*\d+\s*$"
)


def extract_pages(pdf_path: str) -> list[tuple[int, str]]:
    pages = []
    with pymupdf.open(pdf_path) as doc:
        if doc.needs_pass:
            raise ValueError("This PDF requires a password.")

        for number, page in enumerate(doc, 1):
            text = page.get_text("text", sort=True).strip()
            if not text and page.get_images():
                try:
                    ocr = page.get_textpage_ocr(language="eng", dpi=200, full=True)
                    text = page.get_text("text", textpage=ocr, sort=True).strip()
                except Exception as exc:
                    raise RuntimeError(
                        f"Page {number} needs Tesseract OCR. Install and configure it."
                    ) from exc

            # Skip TOC headings during indexing while retaining the page text.
            if number <= max(3, int(len(doc) * 0.3)):
                if sum(bool(TOC_ENTRY.match(line)) for line in text.splitlines()) >= 3:
                    text = f"{TOC_TAG}\n{text}"
            pages.append((number, text))
    return pages


def get_page_text(pages, start, end):
    return "\n\n".join(
        text.removeprefix(TOC_TAG).lstrip("\n")
        for number, text in pages
        if start <= number <= end
    )
