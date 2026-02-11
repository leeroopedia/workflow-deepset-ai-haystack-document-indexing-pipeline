"""
Document joiner component.

Merges documents from multiple converter outputs into a single list,
unifying the parallel conversion paths into one sequential flow.
"""

import logging

from haystack.components.joiners import DocumentJoiner

logger = logging.getLogger(__name__)


def create_document_joiner() -> DocumentJoiner:
    """Create a DocumentJoiner to merge converter outputs.

    Returns:
        Configured DocumentJoiner instance.
    """
    logger.info("Creating DocumentJoiner")
    return DocumentJoiner()
