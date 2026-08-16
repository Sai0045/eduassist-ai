# Milestone 03: Document Ingestion, Processing & Indexing Pipeline

## 1. End-to-End Pipeline Overview

```mermaid
flowchart TD
    A[Raw Documents: PDF, DOCX, TXT] --> B[File Validator & Format Detector]
    B --> C[Format-Specific Extractors]
    C -->|PyMuPDF| D1[PDF Text & Page Metadata]
    C -->|python-docx| D2[DOCX Paragraphs & Tables]
    C -->|Standard I/O| D3[Plain Text Content]
    D1 & D2 & D3 --> E[Text Cleaner & Normalizer]
    E --> F[Recursive Semantic Chunker with Overlap]
    F --> G[Metadata Enricher: doc_id, chunk_id, page_no]
    G --> H[Sentence Transformer: all-MiniLM-L6-v2]
    H --> I[FAISS Index: IndexFlatIP with L2 Normalization]
    I --> J[Disk Persistence: faiss_index.bin & metadata.json]
```

## 2. Ingestion Stages Explained

### Stage 1: Validation & Extraction (`app/ingestion/loaders.py`)
- **File Validation**: Enforces MIME type and file extension verification (`.pdf`, `.docx`, `.txt`) and restricts maximum file size (default 10 MB).
- **PDF Loader**: Uses `pymupdf` (`fitz`) to iterate across pages, preserving actual physical page numbers (`page_number: 1, 2...`).
- **DOCX Loader**: Iterates across document paragraphs and structured table cells via `python-docx`.
- **TXT Loader**: Decodes UTF-8 text with fallback to latin-1 encoding if non-standard characters exist.

### Stage 2: Cleaning & Normalization (`app/ingestion/cleaner.py`)
- Strips synthetic disclaimers and decorative separators (`====`, `----`).
- Standardizes Unicode quotes, em-dashes, and special symbols.
- Normalizes excess whitespace, linebreaks, and blank lines while preserving paragraph boundaries.

### Stage 3: Semantic Chunking (`app/ingestion/chunker.py`)
- **Chunk Size**: 500 characters (configurable via `.env`).
- **Overlap**: 100 characters to prevent splitting crucial context across chunk boundaries.
- **Hierarchy Splitting**: Splits by paragraphs (`\n\n`), then sentences (`. `), then words (` `) to preserve grammatical and conceptual integrity.

### Stage 4: Dense Embeddings & Vector Indexing (`app/rag/embeddings.py` & `app/ingestion/indexer.py`)
- **Embedding Model**: `all-MiniLM-L6-v2` produces dense 384-dimensional vectors.
- **Vector Metric**: Inner Product (Cosine Similarity after L2 normalization).
- **FAISS Indexing**: Uses `faiss.IndexFlatIP(384)` for exact nearest-neighbor search.
- **Metadata Serialization**: Saves JSON index of all chunk texts, source filenames, chunk indices, and page numbers synchronized with FAISS vector IDs.
