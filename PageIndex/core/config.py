"""Project-level paths and application settings."""

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
INPUT_DOCS_DIR = PROJECT_ROOT / "input_docs"
RESULTS_DIR = PROJECT_ROOT / "results"
