"""
Document splitter component.

Breaks documents into smaller, semantically coherent chunks. Overlap
between chunks helps maintain context across boundaries.
"""

import logging

from haystack.components.preprocessors import DocumentSplitter

logger = logging.getLogger(__name__)


def create_document_splitter(
    split_by: str = "period",
    split_length: int = 250,
    split_overlap: int = 30,
) -> DocumentSplitter:
    """Create a DocumentSplitter for chunking documents.

    Args:
        split_by: Unit for splitting. One of: word, sentence, period, page,
            passage, line, function.
        split_length: Number of units per chunk.
        split_overlap: Number of overlapping units between consecutive chunks.

    Returns:
        Configured DocumentSplitter instance.
    """
    logger.info(
        "Creating DocumentSplitter (by=%s, length=%d, overlap=%d)",
        split_by,
        split_length,
        split_overlap,
    )
    return DocumentSplitter(
        split_by=split_by,
        split_length=split_length,
        split_overlap=split_overlap,
    )
