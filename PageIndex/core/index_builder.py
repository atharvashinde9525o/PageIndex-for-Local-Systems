"""Build a section tree from numbered PDF headings."""

from .heading_detector import detect_headings
from .llm_client import call_llm
from .pdf_parser import get_page_text

SCHEMA_VERSION = 2


def _tree(heads, total_pages):
    nodes = {h["structure"]: {**h, "children": []} for h in heads}
    roots = []
    for i, head in enumerate(heads):
        node = nodes[head["structure"]]
        depth = head["structure"].count(".")
        node["node_id"] = f"{i:04d}"
        node["end_index"] = total_pages
        for following in heads[i + 1:]:
            if following["structure"].count(".") <= depth:
                node["end_index"] = max(head["start_index"], following["start_index"] - 1)
                break
        parent = head["structure"].rpartition(".")[0]
        while parent and parent not in nodes:
            parent = parent.rpartition(".")[0]
        (nodes[parent]["children"] if parent else roots).append(node)
    return roots


def _summarize(nodes, pages):
    for node in nodes:
        text = get_page_text(pages, node["start_index"], node["end_index"])[:6000]
        node["summary"] = call_llm(
            f"Section: {node['title']}\n\n{text}",
            system="Summarize the section's topics using only the provided text.",
            max_tokens=500,
        ) if text else ""
        _summarize(node["children"], pages)


def build_index(pages, add_summaries=True, add_description=True):
    heads = detect_headings(pages)
    if not heads:
        raise ValueError("No numbered headings detected.")
    tree = _tree(heads, len(pages))
    if add_summaries:
        _summarize(tree, pages)
    description = ""
    if add_description:
        text = get_page_text(pages, 1, len(pages))[:8000]
        description = call_llm(
            text, system="Summarize the document using only the provided text.",
            max_tokens=250,
        ) if text else ""
    return {
        "schema_version": SCHEMA_VERSION,
        "total_pages": len(pages),
        "doc_description": description,
        "children": tree,
    }
