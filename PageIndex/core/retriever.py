"""Local retrieval of relevant page excerpts."""

import re

STOPWORDS = set("a an the is are was were what who when where why how of and to in for on".split())


def _words(text):
    return set(re.findall(r"\b\w+\b", text.lower())) - STOPWORDS


def _sections(nodes, path=()):
    for node in nodes:
        trail = (*path, node.get("title", "Untitled"))
        yield node, trail
        yield from _sections(node.get("children", []), trail)


def retrieve(query: str, tree_root: dict, pages):
    empty = {
        "answer": "Not found in this document.",
        "section": "—", "structure": "—", "start_page": "—",
        "end_page": "—", "node_id": "—", "navigation_path": [],
    }
    terms = _words(query)
    if not terms:
        return empty

    sections = list(_sections(tree_root.get("children", [])))
    ranked = []
    for number, text in pages:
        matches = [
            (node, path) for node, path in sections
            if node["start_index"] <= number <= node["end_index"]
        ]
        node, path = max(matches, key=lambda item: len(item[1]), default=({}, ()))
        score = len(terms & _words(text))
        if score:
            ranked.append((score, number, text, node, path))

    ranked.sort(key=lambda item: (-item[0], item[1]))
    if not ranked:
        return empty

    excerpts = []
    for _, number, text, _, _ in ranked[:3]:
        sentences = re.split(r"(?<=[.!?])\s+|\n+", text)
        sentences = [s.strip() for s in sentences if s.strip() and not s.startswith("<<TOC_BLOCK>>")]
        sentences.sort(key=lambda s: len(terms & _words(s)), reverse=True)
        for sentence in sentences[:2]:
            if terms & _words(sentence):
                excerpts.append(f"[p. {number}] {sentence[:500]}")

    if not excerpts:
        return empty

    _, number, _, node, path = ranked[0]
    return {
        "answer": "\n\n".join(excerpts),
        "section": node.get("title", "—"),
        "structure": node.get("structure", "—"),
        "start_page": number,
        "end_page": number,
        "node_id": node.get("node_id", "—"),
        "navigation_path": list(path),
    }
