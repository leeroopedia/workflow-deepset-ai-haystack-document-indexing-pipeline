"""
File type routing component.

Routes incoming files to the appropriate converter based on their MIME type.
Supported types: text/plain, application/pdf. Unrecognized files are sent
to the 'unclassified' output.
"""

import logging
from typing import Optional

from haystack.components.routers import FileTypeRouter

logger = logging.getLogger(__name__)


def create_file_type_router(
    mime_types: Optional[list[str]] = None,
) -> FileTypeRouter:
    """Create a FileTypeRouter configured for the indexing pipeline.

    Args:
        mime_types: List of MIME types to route. Defaults to text/plain and
            application/pdf.

    Returns:
        Configured FileTypeRouter instance.
    """
    if mime_types is None:
        mime_types = ["text/plain", "application/pdf"]

    logger.info("Creating FileTypeRouter for MIME types: %s", mime_types)
    return FileTypeRouter(mime_types=mime_types)
