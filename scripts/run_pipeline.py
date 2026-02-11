#!/usr/bin/env python3
"""
Run the Document Indexing Pipeline.

Indexes documents from a source directory into an in-memory document store.
Supports text (.txt) and PDF (.pdf) files.

Usage:
    python scripts/run_pipeline.py --source-dir data/sample_docs/
    python scripts/run_pipeline.py --source-dir /path/to/docs --config config/pipeline_config.yaml
    python scripts/run_pipeline.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

import yaml

# Allow running from the repository root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.pipeline import build_indexing_pipeline

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def load_config(config_path: Path) -> dict:
    """Load pipeline configuration from a YAML file.

    Args:
        config_path: Path to the YAML config file.

    Returns:
        Configuration dictionary.
    """
    with open(config_path, "r") as f:
        return yaml.safe_load(f)


def collect_source_files(source_dir: Path) -> list[Path]:
    """Collect all supported files from a directory.

    Args:
        source_dir: Directory to scan for documents.

    Returns:
        List of file paths found in the directory.

    Raises:
        FileNotFoundError: If the source directory does not exist.
        ValueError: If no files are found in the directory.
    """
    if not source_dir.exists():
        raise FileNotFoundError(f"Source directory not found: {source_dir}")

    files = sorted(source_dir.iterdir())
    files = [f for f in files if f.is_file()]

    if not files:
        raise ValueError(f"No files found in: {source_dir}")

    logger.info("Found %d file(s) in %s", len(files), source_dir)
    for f in files:
        logger.info("  - %s", f.name)

    return files


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--source-dir",
        type=Path,
        required=True,
        help="Directory containing documents to index (.txt, .pdf files).",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("config/pipeline_config.yaml"),
        help="Path to pipeline configuration YAML (default: config/pipeline_config.yaml).",
    )
    args = parser.parse_args()

    # Load config
    logger.info("Loading configuration from %s", args.config)
    config = load_config(args.config)

    # Collect files
    source_files = collect_source_files(args.source_dir)

    # Build pipeline
    logger.info("Building indexing pipeline...")
    pipeline, document_store = build_indexing_pipeline(config)

    # Run pipeline
    logger.info("Running indexing pipeline on %d file(s)...", len(source_files))
    result = pipeline.run({"file_type_router": {"sources": source_files}})

    # Report results
    documents_written = result.get("writer", {}).get("documents_written", 0)
    total_in_store = document_store.count_documents()

    logger.info("Indexing complete!")
    logger.info("  Documents written: %d", documents_written)
    logger.info("  Total documents in store: %d", total_in_store)


if __name__ == "__main__":
    main()
