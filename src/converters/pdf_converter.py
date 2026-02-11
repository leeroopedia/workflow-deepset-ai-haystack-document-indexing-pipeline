"""
PDF file converter component.

Converts PDF files into Haystack Document objects using PyPDF. Each PDF
is converted into a single Document with concatenated page text.
"""

import logging

from haystack.components.converters import PyPDFToDocument

logger = logging.getLogger(__name__)


def create_pdf_converter() -> PyPDFToDocument:
    """Create a PyPDFToDocument converter.

    Returns:
        Configured PyPDFToDocument instance.
    """
    logger.info("Creating PyPDFToDocument converter")
    return PyPDFToDocument()
