"""
Document embedder component.

Computes vector embeddings for each document chunk using a Sentence
Transformers model. Embeddings enable semantic search in downstream
retrieval pipelines.
"""

import logging

from haystack.components.embedders import SentenceTransformersDocumentEmbedder

logger = logging.getLogger(__name__)


def create_document_embedder(
    model: str = "sentence-transformers/all-MiniLM-L6-v2",
    batch_size: int = 32,
    normalize_embeddings: bool = False,
    progress_bar: bool = True,
) -> SentenceTransformersDocumentEmbedder:
    """Create a SentenceTransformersDocumentEmbedder.

    Args:
        model: HuggingFace model name or path for embedding generation.
        batch_size: Number of documents to embed per batch.
        normalize_embeddings: Whether to L2-normalize embeddings.
        progress_bar: Show a progress bar during embedding.

    Returns:
        Configured SentenceTransformersDocumentEmbedder instance.
    """
    logger.info("Creating document embedder with model=%s, batch_size=%d", model, batch_size)
    return SentenceTransformersDocumentEmbedder(
        model=model,
        batch_size=batch_size,
        normalize_embeddings=normalize_embeddings,
        progress_bar=progress_bar,
    )
