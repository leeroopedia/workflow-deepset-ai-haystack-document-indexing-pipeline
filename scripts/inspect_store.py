#!/usr/bin/env python3
"""
Inspect indexed documents by running the pipeline and querying the store.

This script builds the indexing pipeline, indexes a directory of documents,
and then lets you browse or query the resulting document store.

Usage:
    python scripts/inspect_store.py --source-dir data/sample_docs/
    python scripts/inspect_store.py --source-dir data/sample_docs/ --query "Who lives in Rome?"
    python scripts/inspect_store.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.pipeline import build_indexing_pipeline

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--source-dir",
        type=Path,
        required=True,
        help="Directory containing documents to index.",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("config/pipeline_config.yaml"),
        help="Path to pipeline configuration YAML.",
    )
    parser.add_argument(
        "--query",
        type=str,
        default=None,
        help="Optional query to run an embedding search after indexing.",
    )
    parser.add_argument(
        "--top-k",
        type=int,
        default=5,
        help="Number of results to return for a query (default: 5).",
    )
    args = parser.parse_args()

    with open(args.config, "r") as f:
        config = yaml.safe_load(f)

    source_files = sorted(
        f for f in args.source_dir.iterdir() if f.is_file()
    )
    if not source_files:
        logger.error("No files found in %s", args.source_dir)
        sys.exit(1)

    # Build and run indexing
    pipeline, document_store = build_indexing_pipeline(config)
    pipeline.run({"file_type_router": {"sources": source_files}})

    # List all documents
    all_docs = document_store.filter_documents()
    logger.info("Indexed %d document chunk(s)", len(all_docs))
    print("\n--- Indexed Documents ---")
    for i, doc in enumerate(all_docs, 1):
        content_preview = (doc.content or "")[:120].replace("\n", " ")
        has_embedding = doc.embedding is not None
        print(f"  [{i}] embedding={has_embedding} | {content_preview}...")

    # Optional: semantic search
    if args.query:
        from haystack import Pipeline as HaystackPipeline
        from haystack.components.embedders import SentenceTransformersTextEmbedder
        from haystack.components.retrievers.in_memory import InMemoryEmbeddingRetriever

        embedder_model = config.get("embedder", {}).get(
            "model", "sentence-transformers/all-MiniLM-L6-v2"
        )

        query_pipeline = HaystackPipeline()
        query_pipeline.add_component(
            instance=SentenceTransformersTextEmbedder(model=embedder_model),
            name="text_embedder",
        )
        query_pipeline.add_component(
            instance=InMemoryEmbeddingRetriever(
                document_store=document_store, top_k=args.top_k
            ),
            name="retriever",
        )
        query_pipeline.connect("text_embedder", "retriever")

        result = query_pipeline.run({"text_embedder": {"text": args.query}})
        retrieved = result.get("retriever", {}).get("documents", [])

        print(f"\n--- Search Results for: '{args.query}' ---")
        for i, doc in enumerate(retrieved, 1):
            score = doc.score if doc.score is not None else "N/A"
            content_preview = (doc.content or "")[:150].replace("\n", " ")
            print(f"  [{i}] score={score:.4f} | {content_preview}")


if __name__ == "__main__":
    main()
