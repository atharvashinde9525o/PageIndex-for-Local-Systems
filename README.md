![PageIndex RAG banner](assets/pageindex-banner.svg)

# PageIndex RAG

PageIndex RAG is a Streamlit app for asking questions about PDF documents. It extracts page text, builds a section tree, and returns matching excerpts with page citations.

## How it works

1. Upload a PDF in the sidebar.
2. Build an index from numbered headings. The app saves the section tree as JSON.
3. Ask a question. The current retriever ranks pages by matching words and shows relevant excerpts with physical page numbers.

Optional section summaries and document descriptions use the configured LLM. When enabled, document text is sent to that provider. Retrieval itself currently runs locally.

## Who it is for

This app is useful for students, researchers, analysts, and teams reviewing long documents.

Good starting PDFs include policy manuals, technical proposals, research papers, reports, and text-based user guides with numbered headings.

The app accepts PDF uploads. Convert Word documents, presentations, or other supported text documents to PDF first. Scanned pages require Tesseract OCR. Complex tables and multi-column layouts may need manual review.

## Setup

Install Python 3.10 or later. From the repository root, run:

```powershell
Set-Location PageIndex
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

For Groq summaries, create a `.env` file in this folder:

```dotenv
LLM_API_KEY=your_groq_api_key
LLM_BASE_URL=https://api.groq.com/openai/v1
MODEL_ID=your_groq_model_id
```

Choose a model available in your Groq account. Keep the key in `.env` and do not commit it.

## Run

```powershell
python -m streamlit run app.py
```

Upload a PDF, select **Build Index**, and enter a question. To avoid sending document text to an LLM, turn off both **Add node summaries** and **Generate doc description** before building.

## Project files

| File | Purpose |
| --- | --- |
| `app.py` | Starts the Streamlit app |
| `core/pdf_parser.py` | Extracts text by physical page |
| `core/heading_detector.py` | Detects numbered headings |
| `core/index_builder.py` | Builds the section tree |
| `core/index_store.py` | Saves and loads indexes |
| `core/retriever.py` | Finds matching page excerpts |
| `core/llm_client.py` | Calls the configured LLM |
| `ui/` | Contains the sidebar and document view |

## Tests

```powershell
python -m pip install pytest
python -m pytest
```

The integration test uses a local mock of the Groq-compatible chat endpoint and a synthetic PDF. It needs no real API key.

## Limitations

- Heading detection currently expects numbered headings.
- Page matching is keyword-based and can miss paraphrases.
- Image-only pages require Tesseract OCR and its English language data.
- Complex tables and multi-column layouts may extract imperfectly.
- Saved indexes are named after the PDF filename. Different files with the same name can conflict.
