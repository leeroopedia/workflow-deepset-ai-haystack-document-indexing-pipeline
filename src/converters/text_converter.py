"""
Text file converter component.

Converts plain text files into Haystack Document objects, preserving file
metadata such as the source path.
"""

import logging

from haystack.components.converters import TextFileToDocument

logger = logging.getLogger(__name__)


def create_text_converter(encoding: str = "utf-8") -> TextFileToDocument:
    """Create a TextFileToDocument converter.

    Args:
        encoding: Character encoding for reading text files.

    Returns:
        Configured TextFileToDocument instance.
    """
    logger.info("Creating TextFileToDocument converter (encoding=%s)", encoding)
    return TextFileToDocument(encoding=encoding)
