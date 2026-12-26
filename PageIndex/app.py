"""Streamlit application entry point."""

import logging

import streamlit as st

from ui.document_view import render_document_view
from ui.sidebar import render_sidebar


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)


def main() -> None:
    st.set_page_config(
        page_title="PageIndex RAG",
        layout="wide",
    )

    st.title("PageIndex RAG")
    st.caption("PDF indexing and local retrieval")

    render_sidebar()
    render_document_view()


if __name__ == "__main__":
    main()
