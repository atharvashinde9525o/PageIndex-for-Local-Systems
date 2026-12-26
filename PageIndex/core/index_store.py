"""Save and load section indexes as local JSON files."""

import json
from pathlib import Path

from .config import RESULTS_DIR


def _index_path(pdf_name):
    return RESULTS_DIR / f"{Path(pdf_name).stem}_index.json"


def save_index(tree, pdf_name):
    path = _index_path(pdf_name)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(tree, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def load_index(pdf_name):
    path = _index_path(pdf_name)
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def index_exists(pdf_name):
    return _index_path(pdf_name).exists()
