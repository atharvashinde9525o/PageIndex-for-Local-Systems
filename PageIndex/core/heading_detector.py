"""Detect numbered section headings in extracted pages."""

import re

from .pdf_parser import TOC_TAG

NUMBER = r"\d{1,3}(?:\.\d{1,3}){0,6}"
DOTTED = re.compile(rf"^[ \t]*(?:[-•][ \t]*)?({NUMBER})\.[ \t]+(.+)$")
UNDOTTED = re.compile(r"^[ \t]*(\d{1,3}(?:\.\d{1,3}){1,6})[ \t]+([A-Z].+)$")
BARE = re.compile(rf"^[ \t]*({NUMBER})\.[ \t]*$")
CONTENTS = re.compile(
    rf"^\s*({NUMBER})\.?\s+(.+?)(?:\.{{2,}}|\s{{2,}})\s*(\d+)\s*$"
)


def headings_from_contents(pages):
    """Match printed TOC titles to body lines using physical page numbers."""
    entries = []
    body = []
    for page, text in pages:
        if text.startswith(TOC_TAG):
            for line in text.removeprefix(TOC_TAG).splitlines():
                if match := CONTENTS.match(line):
                    number, title, _ = match.groups()
                    entries.append((number, title.strip()))
        else:
            body.extend((page, line.strip()) for line in text.splitlines() if line.strip())

    def normalize(line):
        return " ".join(line.casefold().split())

    headings, seen, cursor = [], set(), 0
    for number, title in entries:
        if number in seen:
            continue
        for i in range(cursor, len(body)):
            page, line = body[i]
            if normalize(line) == normalize(title):
                headings.append({"structure": number, "title": title, "start_index": page})
                seen.add(number)
                cursor = i + 1
                break
    return headings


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
