"""Index tree and question-answering presentation."""

import logging

import streamlit as st

from core.chatbot import answer_question


logger = logging.getLogger(__name__)


def _render_tree(nodes: list[dict], indent: int = 0) -> None:
    for node in nodes:
        prefix = "─" * indent
        title = node.get("title", "Untitled")
        structure = node.get("structure", "")
        start = node.get("start_index", "?")
        end = node.get("end_index", "?")
        node_id = node.get("node_id", "")
        label = f"{prefix} **{structure}** {title} `p.{start}–{end}` `#{node_id}`"

        with st.expander(label, expanded=(indent == 0)):
            summary = node.get("summary", "")
            if summary:
                st.caption(summary)
            _render_tree(node.get("children", []), indent + 2)


def render_document_view() -> None:
    tree = st.session_state.get("tree")
    pages = st.session_state.get("pages")

    if not tree:
        st.info("Upload a PDF and build (or load) its index using the sidebar to get started.")
        st.stop()

    description = tree.get("doc_description", "")
    if description:
        st.info(f"**Document:** {description}")

    col_tree, col_query = st.columns([1, 1], gap="large")

    with col_tree:
        st.subheader("Index Tree")
        _render_tree(tree.get("children", []))

    with col_query:
        st.subheader("Ask a Question")
        query = st.text_area(
            "Enter your question:",
            placeholder="e.g. What was the total revenue in 2023?",
            height=100,
        )

        if st.button("Get Answer", use_container_width=True) and query.strip():
            with st.spinner("Searching document pages…"):
                try:
                    result = answer_question(query.strip(), tree, pages)
                    st.markdown("### Answer")
                    st.write(result["answer"])

                    if not result.get("citations"):
                        return

                    st.divider()
                    st.markdown("### Citation")
                    c1, c2, c3 = st.columns(3)
                    c1.metric("Section", result["structure"] or "—")
                    c2.metric("Pages", f"{result['start_page']} – {result['end_page']}")
                    c3.metric("Node ID", result["node_id"])
                    st.caption(f"**Cited pages:** {', '.join(map(str, result['citations']))}")
                    st.caption(f"**Section title:** {result['section']}")

                    st.divider()
                    st.markdown("### Navigation Path")
                    path = result.get("navigation_path", [])
                    st.write(" → ".join(path) if path else "—")
                except Exception as exc:
                    st.error(f"Retrieval failed: {exc}")
                    logger.exception("Retrieval error")
