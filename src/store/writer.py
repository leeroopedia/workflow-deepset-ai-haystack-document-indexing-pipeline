"""
Document store writer component.

Persists embedded document chunks to the document store. Supports
configurable duplicate handling policies.
"""

import logging

from haystack.components.writers import DocumentWriter
from haystack.document_stores.in_memory import InMemoryDocumentStore
from haystack.document_stores.types import DuplicatePolicy

logger = logging.getLogger(__name__)

DUPLICATE_POLICIES = {
    "overwrite": DuplicatePolicy.OVERWRITE,
    "skip": DuplicatePolicy.SKIP,
    "none": DuplicatePolicy.NONE,
}


def create_document_writer(
    embedding_similarity_function: str = "dot_product",
    duplicate_policy: str = "overwrite",
) -> tuple[DocumentWriter, InMemoryDocumentStore]:
    """Create a DocumentWriter backed by an InMemoryDocumentStore.

    Args:
        embedding_similarity_function: Similarity function for embedding
            comparison. One of: dot_product, cosine.
        duplicate_policy: How to handle duplicate documents. One of:
            overwrite, skip, none.

    Returns:
        A tuple of (DocumentWriter, InMemoryDocumentStore). The store is
        returned so it can be reused in a subsequent query pipeline.
    """
    policy = DUPLICATE_POLICIES.get(duplicate_policy, DuplicatePolicy.OVERWRITE)

    logger.info(
        "Creating InMemoryDocumentStore (similarity=%s) and DocumentWriter (policy=%s)",
        embedding_similarity_function,
        duplicate_policy,
    )
    document_store = InMemoryDocumentStore(
        embedding_similarity_function=embedding_similarity_function,
    )
    writer = DocumentWriter(document_store=document_store, policy=policy)
    return writer, document_store
