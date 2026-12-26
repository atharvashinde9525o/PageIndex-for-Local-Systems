"""Detect numbered section headings in extracted pages."""

import re

from .pdf_parser import TOC_TAG

NUMBER = r"\d{1,3}(?:\.\d{1,3}){0,6}"
DOTTED = re.compile(rf"^[ \t]*(?:[-•][ \t]*)?({NUMBER})\.[ \t]+(.+)$")
UNDOTTED = re.compile(r"^[ \t]*(\d{1,3}(?:\.\d{1,3}){1,6})[ \t]+([A-Z].+)$")
BARE = re.compile(rf"^[ \t]*({NUMBER})\.[ \t]*$")


def detect_headings(pages):
    headings, seen = [], set()
    for page, text in pages:
        if text.startswith(TOC_TAG):
            continue
        lines = text.splitlines()
        for i, line in enumerate(lines):
            match = DOTTED.match(line) or UNDOTTED.match(line)
            if match:
                number, title = match.groups()
            else:
                match = BARE.match(line)
                if not match:
                    continue
                number = match.group(1)
                title = next((s.strip() for s in lines[i + 1:i + 3] if s.strip()), "")
                if not title or len(title.split()) > 8 or not title[0].isupper() or title.endswith(","):
                    continue
            if number in seen:
                continue
            seen.add(number)
            title = re.sub(r"\s+", " ", title.split("•")[0]).strip()[:150]
            headings.append({"structure": number, "title": title, "start_index": page})
    return headings
