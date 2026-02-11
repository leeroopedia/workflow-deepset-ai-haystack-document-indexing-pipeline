"""
Document cleaner component.

Applies text cleaning operations to remove noise, extra whitespace,
repeated substrings, and other artifacts from extracted text.
"""

import logging

from haystack.components.preprocessors import DocumentCleaner

logger = logging.getLogger(__name__)


def create_document_cleaner(
    remove_empty_lines: bool = True,
    remove_extra_whitespaces: bool = True,
    remove_repeated_substrings: bool = False,
) -> DocumentCleaner:
    """Create a DocumentCleaner with configurable cleaning rules.

    Args:
        remove_empty_lines: Strip empty lines from content.
        remove_extra_whitespaces: Collapse multiple whitespace characters.
        remove_repeated_substrings: Remove headers/footers that repeat
            across pages.

    Returns:
        Configured DocumentCleaner instance.
    """
    logger.info(
        "Creating DocumentCleaner (empty_lines=%s, extra_ws=%s, repeated=%s)",
        remove_empty_lines,
        remove_extra_whitespaces,
        remove_repeated_substrings,
    )
    return DocumentCleaner(
        remove_empty_lines=remove_empty_lines,
        remove_extra_whitespaces=remove_extra_whitespaces,
        remove_repeated_substrings=remove_repeated_substrings,
    )
