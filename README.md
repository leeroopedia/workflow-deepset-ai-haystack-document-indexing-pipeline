# Haystack Document Indexing Pipeline

> Ingest, convert, clean, split, embed, and store documents from multiple file formats into a searchable vector store using deepset Haystack.

## Overview

### What is this?

A ready-to-use document indexing pipeline built with [Haystack](https://haystack.deepset.ai). It takes a folder of raw documents (text files, PDFs), processes them through a series of steps, and stores them as searchable vector embeddings. This is the foundation step before you can run retrieval, search, or RAG (Retrieval-Augmented Generation) pipelines.

### Why use this?

Before any AI-powered search or question-answering system can work, documents need to be converted into a format the system understands. This means parsing different file types, cleaning up noise, splitting large documents into digestible chunks, and computing vector representations. Doing this manually is tedious and error-prone. This pipeline automates the entire process in a single, configurable run.

### When to use this?

Use this pipeline when you need to:

- Set up a new knowledge base from raw documents
- Re-index documents after changing your embedding model or chunking strategy
- Process a mix of text and PDF files into a unified document store

**Example use cases:**
- Building a company knowledge base from internal documents
- Preparing a corpus for semantic search
- Creating the indexing layer for a RAG-based chatbot

---

## Quick Start

### Prerequisites

- Python 3.10+
- ~500 MB disk space for the default embedding model (`all-MiniLM-L6-v2`)

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-deepset-ai-haystack-document-indexing-pipeline.git
cd workflow-deepset-ai-haystack-document-indexing-pipeline
pip install -r requirements.txt
```

### Basic Usage

```bash
# Index the included sample document
python scripts/run_pipeline.py --source-dir data/sample_docs/

# Index your own documents
python scripts/run_pipeline.py --source-dir /path/to/your/documents/
```

---

## Project Structure

```
workflow-deepset-ai-haystack-document-indexing-pipeline/
├── README.md
├── requirements.txt
├── .gitignore
├── config/
│   └── pipeline_config.yaml        # All pipeline parameters in one place
├── src/
│   ├── __init__.py
│   ├── pipeline.py                  # Pipeline assembly and wiring
│   ├── converters/                  # File-to-Document conversion
│   │   ├── __init__.py
│   │   ├── file_router.py          # MIME-type routing
│   │   ├── text_converter.py       # .txt -> Document
│   │   └── pdf_converter.py        # .pdf -> Document
│   ├── preprocessors/              # Document cleaning and splitting
│   │   ├── __init__.py
│   │   ├── joiner.py               # Merge converter outputs
│   │   ├── cleaner.py              # Remove noise and whitespace
│   │   └── splitter.py             # Chunk documents
│   ├── embedders/                   # Vector embedding generation
│   │   ├── __init__.py
│   │   └── document_embedder.py    # Sentence Transformers embedder
│   └── store/                       # Document store management
│       ├── __init__.py
│       └── writer.py               # Write to InMemoryDocumentStore
├── scripts/
│   ├── run_pipeline.py             # Main entry point
│   └── inspect_store.py            # Index + browse/query documents
├── data/
│   └── sample_docs/                # Example documents for testing
│       └── doc_1.txt
└── tests/
    ├── __init__.py
    └── test_pipeline.py
```

**Why this structure?** This is a data processing pipeline, so the code is organized by pipeline stage: `converters/` handles input parsing, `preprocessors/` handles cleaning and chunking, `embedders/` handles vectorization, and `store/` handles persistence. Each stage maps directly to a group of steps in the pipeline, making it easy to find and modify specific behavior.

---

## Configuration

All pipeline parameters are centralized in `config/pipeline_config.yaml`. You can override the config file path with `--config`:

```bash
python scripts/run_pipeline.py --source-dir docs/ --config config/my_custom_config.yaml
```

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `file_routing.mime_types` | MIME types to accept | `["text/plain", "application/pdf"]` |
| `splitter.split_by` | Chunking unit: word, sentence, period, page | `"period"` |
| `splitter.split_length` | Number of units per chunk | `250` |
| `splitter.split_overlap` | Overlap between chunks | `30` |
| `embedder.model` | HuggingFace embedding model | `"sentence-transformers/all-MiniLM-L6-v2"` |
| `embedder.batch_size` | Documents per embedding batch | `32` |
| `document_store.embedding_similarity_function` | Similarity metric | `"dot_product"` |
| `document_store.duplicate_policy` | Duplicate handling: overwrite, skip, none | `"overwrite"` |

---

## Detailed Usage

### Step-by-Step Guide

The pipeline executes seven steps in sequence:

1. **Route files by type** - `FileTypeRouter` classifies each input file by MIME type and sends it to the correct converter.
2. **Convert to Documents** - `TextFileToDocument` and `PyPDFToDocument` parse files into Haystack `Document` objects.
3. **Join documents** - `DocumentJoiner` merges outputs from all converters into a single stream.
4. **Clean content** - `DocumentCleaner` removes empty lines, extra whitespace, and other noise.
5. **Split into chunks** - `DocumentSplitter` breaks documents into smaller pieces with configurable overlap.
6. **Generate embeddings** - `SentenceTransformersDocumentEmbedder` computes vector representations for each chunk.
7. **Write to store** - `DocumentWriter` persists the embedded chunks into an `InMemoryDocumentStore`.

### Inspecting Results

After indexing, you can browse documents and run queries:

```bash
# Index and list all document chunks
python scripts/inspect_store.py --source-dir data/sample_docs/

# Index and run a semantic search query
python scripts/inspect_store.py --source-dir data/sample_docs/ --query "Who lives in Rome?" --top-k 3
```

### Using a Different Embedding Model

Edit `config/pipeline_config.yaml` or create a new config:

```yaml
embedder:
  model: "sentence-transformers/all-mpnet-base-v2"
  batch_size: 16
```

Make sure to use the same model for both indexing and querying.

---

## Development

### Running Tests

```bash
pytest tests/ -v
```

### Syntax Check

```bash
python -m py_compile src/pipeline.py
python -m py_compile scripts/run_pipeline.py
```

---

## Pipeline Diagram

```
FileTypeRouter
 ├── text/plain  ──> TextFileToDocument ──┐
 └── application/pdf ──> PyPDFToDocument ─┤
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
                                          │
                              InMemoryDocumentStore
```

---

## References

- [Haystack Documentation](https://docs.haystack.deepset.ai)
- [Haystack GitHub Repository](https://github.com/deepset-ai/haystack)
- [Sentence Transformers](https://www.sbert.net/)
- [Haystack Tutorial: Indexing Pipelines](https://haystack.deepset.ai/tutorials)

---

## License

Apache-2.0
