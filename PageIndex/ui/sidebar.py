"""Document upload and index controls."""

import logging

import streamlit as st

from core.config import INPUT_DOCS_DIR
from core.index_builder import build_index
from core.index_store import index_exists, load_index, save_index
from core.pdf_parser import extract_pages


logger = logging.getLogger(__name__)


def render_sidebar() -> None:
    with st.sidebar:
        st.header("1 · Document")
        uploaded_file = st.file_uploader("Upload a PDF", type=["pdf"])

        if not uploaded_file:
            return

        INPUT_DOCS_DIR.mkdir(parents=True, exist_ok=True)
        pdf_path = INPUT_DOCS_DIR / uploaded_file.name
        pdf_path.write_bytes(uploaded_file.read())
        st.success(f"Saved: {uploaded_file.name}")

        already_indexed = index_exists(uploaded_file.name)
        rebuild = False
        if already_indexed:
            st.info("An index already exists.")
            rebuild = st.checkbox("Rebuild existing index", value=False)

        st.divider()
        st.header("2 · Index Options")
        add_summaries = st.checkbox("Add node summaries", value=True)
        add_description = st.checkbox("Generate doc description", value=True)
        st.divider()

        if st.button("Build Index", use_container_width=True, disabled=already_indexed and not rebuild):
            with st.spinner("Building index — this may take a few minutes…"):
                try:
                    pages = extract_pages(str(pdf_path))
                    tree = build_index(
                        pages,
                        add_summaries=add_summaries,
                        add_description=add_description,
                    )
                    save_index(tree, uploaded_file.name)
                    st.session_state["tree"] = tree
                    st.session_state["pages"] = pages
                    st.success("Index built and saved")
                except Exception as exc:
                    st.error(f"Indexing failed: {exc}")
                    logger.exception("Indexing error")

        if already_indexed and "tree" not in st.session_state:
            if st.button("Load Existing Index", use_container_width=True):
                tree = load_index(uploaded_file.name)
                if tree is None:
                    st.error("The saved index could not be loaded.")
                    return
                pages = extract_pages(str(pdf_path))
                st.session_state["tree"] = tree
                st.session_state["pages"] = pages
                st.success("Index loaded")
