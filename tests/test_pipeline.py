"""Tests for the document indexing pipeline."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.pipeline import build_indexing_pipeline

SAMPLE_DIR = Path(__file__).resolve().parent.parent / "data" / "sample_docs"

DEFAULT_CONFIG = {
    "file_routing": {"mime_types": ["text/plain", "application/pdf"]},
    "text_converter": {"encoding": "utf-8"},
    "cleaner": {
        "remove_empty_lines": True,
        "remove_extra_whitespaces": True,
        "remove_repeated_substrings": False,
    },
    "splitter": {
        "split_by": "period",
        "split_length": 250,
        "split_overlap": 30,
    },
    "embedder": {
        "model": "sentence-transformers/all-MiniLM-L6-v2",
        "batch_size": 32,
        "normalize_embeddings": False,
        "progress_bar": False,
    },
    "document_store": {
        "embedding_similarity_function": "dot_product",
        "duplicate_policy": "overwrite",
    },
}


def test_build_pipeline():
    """Pipeline can be assembled without errors."""
    pipeline, store = build_indexing_pipeline(DEFAULT_CONFIG)
    assert pipeline is not None
    assert store is not None


@pytest.mark.skipif(
    not SAMPLE_DIR.exists() or not list(SAMPLE_DIR.glob("*.txt")),
    reason="Sample documents not found",
)
def test_index_sample_docs():
    """Pipeline indexes sample text documents into the store."""
    pipeline, store = build_indexing_pipeline(DEFAULT_CONFIG)
    source_files = sorted(f for f in SAMPLE_DIR.iterdir() if f.is_file())
    result = pipeline.run({"file_type_router": {"sources": source_files}})

    documents_written = result.get("writer", {}).get("documents_written", 0)
    assert documents_written > 0
    assert store.count_documents() > 0
