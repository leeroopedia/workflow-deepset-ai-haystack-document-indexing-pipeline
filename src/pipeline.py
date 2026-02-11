"""
Document Indexing Pipeline assembly.

Constructs a Haystack Pipeline that chains together file routing, conversion,
cleaning, splitting, embedding, and writing into a document store.

Pipeline topology:

    FileTypeRouter
     ├── text/plain  -> TextFileToDocument ─┐
     └── application/pdf -> PyPDFToDocument ─┤
                                             ▼
                                      DocumentJoiner
                                             │
                                      DocumentCleaner
                                             │
                                     DocumentSplitter
                                             │
                              SentenceTransformersDocumentEmbedder
                                             │
                                      DocumentWriter
"""

import logging
from typing import Any

from haystack import Pipeline
from haystack.document_stores.in_memory import InMemoryDocumentStore

from src.converters import (
    create_file_type_router,
    create_text_converter,
    create_pdf_converter,
)
from src.preprocessors import (
    create_document_joiner,
    create_document_cleaner,
    create_document_splitter,
)
from src.embedders import create_document_embedder
from src.store import create_document_writer

logger = logging.getLogger(__name__)


def build_indexing_pipeline(config: dict[str, Any]) -> tuple[Pipeline, InMemoryDocumentStore]:
    """Assemble the full document indexing pipeline from a config dict.

    Args:
        config: Pipeline configuration. See config/pipeline_config.yaml for
            the expected structure.

    Returns:
        A tuple of (Pipeline, InMemoryDocumentStore). The pipeline is ready
        to run. The document store is returned for use in downstream query
        pipelines.
    """
    routing_cfg = config.get("file_routing", {})
    text_cfg = config.get("text_converter", {})
    cleaner_cfg = config.get("cleaner", {})
    splitter_cfg = config.get("splitter", {})
    embedder_cfg = config.get("embedder", {})
    store_cfg = config.get("document_store", {})

    # --- Create components ---
    file_type_router = create_file_type_router(
        mime_types=routing_cfg.get("mime_types"),
    )
    text_converter = create_text_converter(
        encoding=text_cfg.get("encoding", "utf-8"),
    )
    pdf_converter = create_pdf_converter()
    joiner = create_document_joiner()
    cleaner = create_document_cleaner(
        remove_empty_lines=cleaner_cfg.get("remove_empty_lines", True),
        remove_extra_whitespaces=cleaner_cfg.get("remove_extra_whitespaces", True),
        remove_repeated_substrings=cleaner_cfg.get("remove_repeated_substrings", False),
    )
    splitter = create_document_splitter(
        split_by=splitter_cfg.get("split_by", "period"),
        split_length=splitter_cfg.get("split_length", 250),
        split_overlap=splitter_cfg.get("split_overlap", 30),
    )
    embedder = create_document_embedder(
        model=embedder_cfg.get("model", "sentence-transformers/all-MiniLM-L6-v2"),
        batch_size=embedder_cfg.get("batch_size", 32),
        normalize_embeddings=embedder_cfg.get("normalize_embeddings", False),
        progress_bar=embedder_cfg.get("progress_bar", True),
    )
    writer, document_store = create_document_writer(
        embedding_similarity_function=store_cfg.get("embedding_similarity_function", "dot_product"),
        duplicate_policy=store_cfg.get("duplicate_policy", "overwrite"),
    )

    # --- Assemble pipeline ---
    pipeline = Pipeline()
    pipeline.add_component(instance=file_type_router, name="file_type_router")
    pipeline.add_component(instance=text_converter, name="text_file_converter")
    pipeline.add_component(instance=pdf_converter, name="pdf_file_converter")
    pipeline.add_component(instance=joiner, name="joiner")
    pipeline.add_component(instance=cleaner, name="cleaner")
    pipeline.add_component(instance=splitter, name="splitter")
    pipeline.add_component(instance=embedder, name="embedder")
    pipeline.add_component(instance=writer, name="writer")

    # --- Connect components ---
    pipeline.connect("file_type_router.text/plain", "text_file_converter.sources")
    pipeline.connect("file_type_router.application/pdf", "pdf_file_converter.sources")
    pipeline.connect("text_file_converter.documents", "joiner.documents")
    pipeline.connect("pdf_file_converter.documents", "joiner.documents")
    pipeline.connect("joiner.documents", "cleaner.documents")
    pipeline.connect("cleaner.documents", "splitter.documents")
    pipeline.connect("splitter.documents", "embedder.documents")
    pipeline.connect("embedder.documents", "writer.documents")

    logger.info("Document indexing pipeline assembled successfully")
    return pipeline, document_store
