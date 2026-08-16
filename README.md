# EduAssist AI — Intelligent College Knowledge & Student Support Assistant

[![Python 3.12](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-green.svg)](https://fastapi.tiangolo.com/)
[![FAISS](https://img.shields.io/badge/FAISS-CPU-orange.svg)](https://github.com/facebookresearch/faiss)
[![Sentence Transformers](https://img.shields.io/badge/Embeddings-all--MiniLM--L6--v2-purple.svg)](https://www.sbert.net/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

EduAssist AI is an end-to-end, production-grade Retrieval-Augmented Generation (RAG) assistant designed for academic institutions. It enables students and faculty to query complex college policies, academic grading rules, placement guidelines, examination protocols, and campus welfare manuals using natural language — receiving strictly grounded answers backed by traceable source citations.

---

> **IMPORTANT DISCLAIMER**  
> All sample documents located in `data/sample_documents/` (`academic_faq.txt`, `placement_faq.txt`, `examination_guidelines.txt`, `student_services.txt`, `campus_code_of_conduct.docx`, `hostel_regulations_handbook.pdf`) are **synthetic demonstration documents** created solely for developing and evaluating EduAssist AI. They do **not** represent official policies of any university.

---

## Table of Contents

1. [Problem Statement & Target Users](#1-problem-statement--target-users)
2. [Proposed Solution](#2-proposed-solution)
3. [Key Features](#3-key-features)
4. [System Architecture](#4-system-architecture)
5. [Technology Stack](#5-technology-stack)
6. [Data Strategy](#6-data-strategy)
7. [AI / ML & Vector Retrieval Approach](#7-ai--ml--vector-retrieval-approach)
8. [Retrieval-Augmented Generation (RAG) Flow](#8-retrieval-augmented-generation-rag-flow)
9. [Controlled Agent & Tool System](#9-controlled-agent--tool-system)
10. [REST API Endpoints](#10-rest-api-endpoints)
11. [Project Directory Structure](#11-project-directory-structure)
12. [Installation & Local Setup](#12-installation--local-setup)
13. [Environment Variables](#13-environment-variables)
14. [Local Execution](#14-local-execution)
15. [Docker Container Execution](#15-docker-container-execution)
16. [Automated Testing](#16-automated-testing)
17. [Screenshots & Demo Guide](#17-screenshots--demo-guide)
18. [Known Limitations](#18-known-limitations)
19. [Future Improvements](#19-future-improvements)
20. [Security & Privacy Notes](#20-security--privacy-notes)
21. [Milestone Documentation Index](#21-milestone-documentation-index)

---

## 1. Problem Statement & Target Users

### Problem Statement
In higher education institutions, vital information regarding academic progression, grading systems, attendance requirements, placement policies, examination rules, hostel regulations, and student health services is fragmented across disparate PDFs, circulars, handbooks, and intranet portals. Students often struggle to find authoritative answers, leading to misinformation, missed deadlines, administrative bottlenecks, and unnecessary stress.

### Target Users
- **Undergraduate & Postgraduate Students**: Seeking instant clarity on attendance rules, exam hall tickets, re-evaluation timelines, placement eligibility, and hostel curfews.
- **Faculty & Academic Advisors**: Requiring rapid verification of course registration credit limits, grading scales, and disciplinary protocols.
- **Administrative & Placement Officers**: Reducing repetitive student inquiries through an automated, authoritative institutional knowledge assistant.

---

## 2. Proposed Solution

EduAssist AI provides a single unified conversational knowledge interface that:
1. Ingests institutional documents across TXT, Adobe PDF, and Microsoft Word DOCX formats.
2. Embeds cleaned semantic passages into dense vector space using a local SentenceTransformer model.
3. Retrieves relevant context chunks via FAISS cosine similarity search.
4. Synthesizes grounded natural language responses with strict anti-hallucination guardrails and explicit document/page source citations.
5. Provides a deterministic fallback mode that operates 100% offline without external LLM API dependencies.

---

## 3. Key Features

- **Dense Semantic Retrieval**: Employs `all-MiniLM-L6-v2` dense embeddings with normalized Cosine Similarity inside a local in-memory FAISS index.
- **Strict Grounding & Zero Hallucination**: Guardrails instruct the LLM to only answer from verified context passages and explicitly decline when information is absent.
- **Multi-Format Ingestion Engine**: Native parsers for Adobe PDF (with physical page tracking via `PyMuPDF`), Word documents (`python-docx`), and UTF-8 text files (`.txt`).
- **Controlled Tool-Based Agent**: Deterministic intent dispatcher supporting knowledge search, file listing, document summarization, and system diagnostics.
- **Resilient Fallback Mode**: Gracefully handles missing API keys or external rate limits by switching to local extractive synthesis without crashing.
- **Modern Responsive Web UI**: Clean interface featuring suggested question chips, citation cards, collapsible chunk inspectors, and live status diagnostics.
- **Production-Ready Engineering**: Asynchronous FastAPI endpoints, Pydantic v2 schemas, structured logging, offline test fixtures, and Docker containerization.

---

## 4. System Architecture

```mermaid
flowchart TD
    subgraph Client Layer
        UI[Responsive Web Frontend: HTML5 / CSS3 / JS]
        REST[REST API Clients / Swagger UI / OpenAPI]
    end

    subgraph FastAPI Application
        Router[API & Intent Router: app/api/routes.py]
        Agent[Controlled Tool Agent: app/agent/agent.py]
        
        subgraph Tool Registry
            T1[search_knowledge_base]
            T2[list_available_documents]
            T3[get_document_summary]
            T4[health_check]
        end

        RAG[RAG Orchestration: app/services/qa_service.py]
        Prompt[Prompt Builder + Anti-Hallucination Guardrails]
    end

    subgraph AI / ML & Storage
        Embedder[SentenceTransformer: all-MiniLM-L6-v2]
        FAISS[(FAISS Vector Index: IndexFlatIP)]
        Metadata[(Metadata Store: metadata.json)]
        LLM[LLM Provider: Google Gemini / Extractive Fallback]
    end

    UI & REST --> Router
    Router --> Agent
    Agent --> T1 & T2 & T3 & T4
    T1 --> RAG
    RAG --> Embedder
    Embedder --> FAISS
    FAISS --> Metadata
    Metadata --> Prompt
    Prompt --> LLM
    LLM --> Router
```

---

## 5. Technology Stack

| Layer | Technologies Used | Rationale |
|---|---|---|
| **Core Framework** | Python 3.12, FastAPI, Uvicorn, Pydantic v2 | High-concurrency async ASGI performance with strict schema validation |
| **Document Processing** | PyMuPDF (`fitz`), `python-docx`, ReportLab | Robust multi-format parsing with accurate page-level metadata tracking |
| **Embeddings & Vector Index** | Sentence Transformers (`all-MiniLM-L6-v2`), FAISS-CPU (`IndexFlatIP`), NumPy | 384-dimensional dense vectors, zero cloud embedding cost, sub-5ms similarity search |
| **LLM & Intelligence** | Google Gemini API (`google-genai` / REST) + Local Extractive Fallback | High-quality reasoning with guaranteed offline continuity and zero vendor lock-in |
| **Testing & Quality** | Pytest, Pytest-Asyncio, Pytest-Mock | 100% deterministic offline test execution with mock provider fixtures |
| **Frontend** | Semantic HTML5, CSS3 Custom Properties, Vanilla JavaScript | Zero-build lightweight client with accessible UI, suggested prompts, and XSS sanitization |
| **Deployment** | Docker (`python:3.12-slim`), Docker Compose, Vercel config | Portable containerized deployment with health checks and volume persistence |

---

## 6. Data Strategy

EduAssist AI implements a structured data processing pipeline designed for high-precision retrieval:

1. **Document Loading (`app/ingestion/loaders.py`)**:
   - `.txt`: Standard UTF-8 reading with `latin-1` fallback.
   - `.pdf`: Page-by-page extraction via `PyMuPDF` preserving page numbers.
   - `.docx`: Paragraph and table text extraction via `python-docx`.
2. **Text Cleaning & Normalization (`app/ingestion/cleaner.py`)**:
   - NFKC Unicode normalization, non-breaking space replacement, quote standardization, divider removal, and whitespace reduction.
3. **Hierarchical Semantic Chunking (`app/ingestion/chunker.py`)**:
   - Recursive splitting with default chunk size of **500 characters** and **100 characters overlap**, splitting sequentially on paragraph boundaries (`\n\n`), newlines (`\n`), sentences (`. `, `? `, `! `), and words.
4. **Metadata Enrichment**:
   - Each chunk retains `chunk_id`, `document_name`, `page_number`, `file_type`, `chunk_index`, `char_count`, and `word_count`.

---

## 7. AI / ML & Vector Retrieval Approach

- **Bi-Encoder Dense Vectors**: We use `all-MiniLM-L6-v2` from Sentence Transformers, producing 384-dimensional dense embeddings.
- **Mathematical Cosine Equivalence**: By applying L2 normalization ($\|v\|_2 = 1$) during embedding generation, the inner product computed by FAISS `IndexFlatIP` mathematically equals exact Cosine Similarity:
  $$\text{Cosine Similarity}(\mathbf{u}, \mathbf{v}) = \frac{\mathbf{u} \cdot \mathbf{v}}{\|\mathbf{u}\| \|\mathbf{v}\|} = \mathbf{u}_{\text{norm}} \cdot \mathbf{v}_{\text{norm}}$$
- **Similarity Threshold Filtering**: Chunks with cosine similarity score below $\tau = 0.35$ are pruned to eliminate irrelevant noise from LLM context windows.

---

## 8. Retrieval-Augmented Generation (RAG) Flow

1. **Query Validation**: Validates user query string (non-empty, maximum 1000 characters).
2. **Query Embedding**: The query is projected into the 384-dimensional vector space using the shared embedding model.
3. **FAISS Dense Search**: Retrieves the Top-$K$ candidate chunks ($K=4$) above the similarity threshold.
4. **Context Construction**: Formats retrieved passages into structured blocks with document and page annotations:
   ```
   [Source 1: academic_faq.txt (Page 1)]
   A minimum of 75% attendance is strictly mandatory...
   ```
5. **Grounded Prompt Synthesis**: Passes context and question into the LLM with strict grounding rules.
6. **Negative Answer Guarantee**: If context is insufficient, the system returns:  
   *"I could not find sufficient information in the current college knowledge base to answer this question."*

---

## 9. Controlled Agent & Tool System

Rather than relying on unconstrained autonomous loops that risk infinite recursion and high latency, EduAssist AI implements a **deterministic, controlled tool-dispatching agent**:

| Tool Name | Intent Trigger | Description |
|---|---|---|
| `search_knowledge_base` | Default / QA | Executes dense semantic vector search and RAG synthesis |
| `list_available_documents` | `list_documents` | Returns all active documents, chunk counts, and word counts |
| `get_document_summary` | `summarize_document` | Retrieves all chunks for a target document and generates an executive summary |
| `health_check` | `health_check` | Runs diagnostic health checks on FAISS index, embeddings, and document store |

---

## 10. REST API Endpoints

| Method | Endpoint | Request Schema | Response Schema | Description |
|---|---|---|---|---|
| `GET` | `/health` | — | `HealthResponse` | Diagnostic status of service, FAISS index, and LLM configuration |
| `GET` | `/api/documents` | — | `DocumentListResponse` | Catalog of indexed documents with chunk and word counts |
| `POST` | `/api/query` | `QueryRequest` (`query`, `top_k`) | `QueryResponse` | RAG and Agent query processing with answer, citations, and latency |
| `POST` | `/api/summary` | `SummaryRequest` (`document_name`) | `SummaryResponse` | Structured summarization for a specific document |
| `POST` | `/api/ingest` | `multipart/form-data` (`file`) | `IngestResponse` | Upload new PDF/DOCX/TXT file or trigger batch re-index |
| `GET` | `/docs` | — | HTML / OpenAPI | Interactive Swagger API documentation |

---

## 11. Project Directory Structure

```
EduAssist-AI/
├── .env.example               # Template environment configuration
├── .gitignore                 # Git ignore rules
├── .dockerignore              # Docker build exclusions
├── Dockerfile                 # Multi-stage container build configuration
├── docker-compose.yml         # Container compose deployment
├── vercel.json                # Optional Vercel static frontend configuration
├── requirements.txt           # Python package dependencies
├── pytest.ini                 # Pytest runner configuration
├── README.md                  # Comprehensive project documentation
├── AI_USAGE.md                # AI coding assistant disclosure
├── DECISION_LOG.md            # Architecture decision records (ADRs)
├── DEBUGGING_REPORT.md        # Real debugging log & error resolutions
├── FINAL_CHECKLIST.md         # Milestone completion checklist
│
├── app/
│   ├── __init__.py            # Package root (__version__ = "1.0.0")
│   ├── main.py                # FastAPI entrypoint, lifespan & static mounting
│   ├── config.py              # Pydantic Settings v2 configuration
│   ├── core/                  # Core logging configuration
│   │   ├── __init__.py
│   │   └── logging_config.py
│   ├── utils/                 # Security validators and sanitizers
│   │   ├── __init__.py
│   │   └── validators.py
│   ├── ingestion/             # Document loading, cleaning, chunking & indexing
│   │   ├── __init__.py
│   │   ├── loaders.py
│   │   ├── cleaner.py
│   │   ├── chunker.py
│   │   └── indexer.py
│   ├── rag/                   # Embeddings, vector retrieval & prompt builder
│   │   ├── __init__.py
│   │   ├── embeddings.py
│   │   ├── retriever.py
│   │   └── prompt_builder.py
│   ├── llm/                   # LLM provider abstractions & fallbacks
│   │   ├── __init__.py
│   │   ├── provider.py
│   │   ├── gemini_provider.py
│   │   └── fallback.py
│   ├── agent/                 # Controlled agent & tool registry
│   │   ├── __init__.py
│   │   ├── tools.py
│   │   └── agent.py
│   ├── services/              # High-level application services
│   │   ├── __init__.py
│   │   ├── document_service.py
│   │   └── qa_service.py
│   └── api/                   # REST API routes and Pydantic schemas
│       ├── __init__.py
│       ├── schemas.py
│       └── routes.py
│
├── data/
│   ├── sample_documents/      # Synthetic college policy manuals (TXT, PDF, DOCX)
│   │   ├── academic_faq.txt
│   │   ├── campus_code_of_conduct.docx
│   │   ├── examination_guidelines.txt
│   │   ├── hostel_regulations_handbook.pdf
│   │   ├── placement_faq.txt
│   │   └── student_services.txt
│   ├── index/                 # Serialized FAISS index & metadata JSON
│   └── uploads/               # User-uploaded document storage
│
├── frontend/                  # Responsive web interface
│   ├── index.html
│   ├── style.css
│   └── app.js
│
├── screenshots/               # Demonstration screenshots & visual guide
│   └── README.md
│
├── scripts/                   # Utility & verification scripts
│   ├── ingest_samples.py      # Document ingestion & index generation
│   ├── analyze_data.py        # Corpus text profiling & statistics
│   └── test_live_server.py    # Live ASGI server validation suite
│
├── tests/                     # Automated unit and integration test suite
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_api.py
│   ├── test_cleaner_chunker.py
│   ├── test_loaders.py
│   ├── test_retriever.py
│   ├── test_agent.py
│   └── test_llm_fallback.py
│
└── docs/                      # Codenixia milestone documentation & defense
    ├── MILESTONE_01_PROBLEM.md
    ├── MILESTONE_02_DATA_STRATEGY.md
    ├── MILESTONE_03_DATA_PIPELINE.md
    ├── MILESTONE_04_AI_ML_ANALYSIS.md
    ├── MILESTONE_05_INTELLIGENCE.md
    ├── MILESTONE_06_RAG.md
    ├── MILESTONE_07_AGENT.md
    ├── MILESTONE_08_APPLICATION_API.md
    ├── MILESTONE_09_DEPLOYMENT.md
    ├── MILESTONE_10_TESTING.md
    └── TECHNICAL_DEFENSE.md
```

---

## 12. Installation & Local Setup

### Prerequisites
- **Python 3.10+** (Recommended: Python 3.12)
- **Git**

### Step-by-Step Setup
```bash
# 1. Clone the repository
git clone <repository-url>
cd "Codenixia Internship"

# 2. Create virtual environment
python -m venv .venv

# 3. Activate virtual environment
# On Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# On Linux/macOS:
source .venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt
```

---

## 13. Environment Variables

Create a `.env` file from the provided `.env.example`:
```bash
cp .env.example .env
```

| Variable | Default Value | Description |
|---|---|---|
| `APP_ENV` | `development` | Runtime environment (`development` / `production`) |
| `APP_HOST` | `0.0.0.0` | Host address to bind the ASGI server |
| `APP_PORT` | `8000` | Port for the FastAPI server |
| `LOG_LEVEL` | `INFO` | Logging verbosity (`DEBUG`, `INFO`, `WARNING`, `ERROR`) |
| `EMBEDDING_MODEL_NAME` | `all-MiniLM-L6-v2` | HuggingFace SentenceTransformer model identifier |
| `DATA_DIR` | `data` | Base data directory path |
| `DOCUMENTS_DIR` | `data/sample_documents` | Directory containing institutional policy files |
| `INDEX_DIR` | `data/index` | Directory storing FAISS index and metadata |
| `CHUNK_SIZE` | `500` | Target character size per text chunk |
| `CHUNK_OVERLAP` | `100` | Overlap character size between consecutive chunks |
| `TOP_K` | `4` | Number of candidate context chunks retrieved |
| `SIMILARITY_THRESHOLD` | `0.35` | Minimum cosine similarity score for relevance |
| `LLM_PROVIDER` | `gemini` | LLM provider (`gemini`, `mock`, `fallback`) |
| `GEMINI_API_KEY` | *(empty)* | Optional Google Gemini API key (fallback used if empty) |
| `GEMINI_MODEL` | `gemini-1.5-flash` | Gemini model name |
| `MAX_UPLOAD_SIZE_MB` | `10` | Maximum file upload size in megabytes |
| `ALLOWED_EXTENSIONS` | `pdf,docx,txt` | Permitted document extensions for ingestion |

---

## 14. Local Execution

### 1. Ingest Sample Documents
```bash
python scripts/ingest_samples.py
```

### 2. Run Corpus Profile & Statistics
```bash
python scripts/analyze_data.py
```

### 3. Launch Application Server
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Open your browser:
- **Web UI**: `http://localhost:8000/`
- **Interactive Swagger Docs**: `http://localhost:8000/docs`
- **Health Check Endpoint**: `http://localhost:8000/health`

---

## 15. Docker Container Execution

### Option A: Docker Compose (Recommended)
```bash
# Build and start the containerized service
docker-compose up --build -d

# View container logs
docker-compose logs -f

# Stop the container
docker-compose down
```

### Option B: Docker CLI
```bash
# 1. Build Docker image
docker build -t eduassist-ai .

# 2. Run container with mounted index volume
docker run -d --name eduassist-service \
  --env-file .env \
  -p 8000:8000 \
  -v $(pwd)/data/index:/app/data/index \
  eduassist-ai
```

---

## 16. Automated Testing

All unit and integration tests run **100% offline** with zero external network dependencies:

```bash
# Run pytest test suite
pytest -v

# Run live ASGI server validation script
python scripts/test_live_server.py
```

### Test Suite Overview (22 Tests Passing)
- `tests/test_api.py`: Endpoint diagnostics, document catalog, query validation, and Swagger docs.
- `tests/test_agent.py`: Intent detection accuracy and tool dispatching.
- `tests/test_cleaner_chunker.py`: Unicode normalization, divider removal, sliding-window chunk bounds.
- `tests/test_loaders.py`: Multi-format parsing for TXT, PDF, and DOCX files.
- `tests/test_retriever.py`: FAISS dense index queries, similarity thresholds, and document listing.
- `tests/test_llm_fallback.py`: Offline extractive synthesis and empty context handling.

---

## 17. Screenshots & Demo Guide

Refer to [`screenshots/README.md`](screenshots/README.md) for complete visual capture guidelines and route references:

1. **Main Dashboard**: Clean query input, suggested prompt chips, online system status badge.
2. **Grounded QA Output**: Natural language answers with latency indicators and provider badges.
3. **Source Citations**: Traceable document tags (`📄 academic_faq.txt`) with page numbers.
4. **Collapsible Chunk Inspector**: Direct inspection of retrieved text and Cosine similarity scores.
5. **Document Catalog Sidebar**: Live inventory of indexed documents, chunks, and word counts.
6. **Document Summarization**: One-click policy executive summaries.
7. **Swagger OpenAPI UI**: Interactive REST endpoint tester.
8. **Automated Test Results**: Clean terminal output showing all 22 tests passing.

---

## 18. Known Limitations

- **In-Memory FAISS Vector Index**: Optimized for single-node institutional knowledge bases up to 100,000 chunks. For multi-node horizontal scaling with billions of vectors, a distributed vector database (e.g., Qdrant or Milvus) is recommended.
- **Scanned Image PDFs**: PyMuPDF extracts programmatic text; scanned image-only PDFs without OCR text layers require an OCR pre-processing step (e.g., Tesseract).
- **Synchronous Ingestion for Large Uploads**: File ingestion re-indexes synchronously; multi-gigabyte uploads should use an asynchronous Celery/Redis task queue in enterprise production.

---

## 19. Future Improvements

- **Hybrid Search**: Combining dense semantic vectors (FAISS) with sparse lexical BM25 search for exact acronym and code queries.
- **Role-Based Access Control (RBAC)**: Differentiating document visibility between public student manuals and restricted faculty policy circulars.
- **Multi-Modal Document Processing**: Integrating vision-language models for complex academic charts, organizational tables, and diagrams.
- **Automated Feedback Loop**: Thumbs up/down response ratings with query telemetry for continuous retrieval refinement.

---

## 20. Security & Privacy Notes

- **Zero Secret Leakage**: No hardcoded API keys exist in source code. Gemini keys are loaded strictly via environment variables.
- **Path Traversal Prevention**: Filename sanitization (`sanitize_filename`) strips illegal directory separators (`../`) and enforces alphanumeric characters.
- **File Upload Protection**: Enforces strict extension allowlists (`.pdf`, `.docx`, `.txt`) and 10MB maximum file size limits.
- **XSS Protection**: Frontend escapes user-controlled data and API responses before DOM insertion.
- **No Student PII Storage**: EduAssist AI operates statelessly on institutional manuals and does not store or process student personal identification data.

---

## 21. Milestone Documentation Index

- [Milestone 01: Problem Statement & Solution](docs/MILESTONE_01_PROBLEM.md)
- [Milestone 02: Data Strategy & Synthetic Corpus](docs/MILESTONE_02_DATA_STRATEGY.md)
- [Milestone 03: Document Ingestion Pipeline](docs/MILESTONE_03_DATA_PIPELINE.md)
- [Milestone 04: Corpus Analysis & ML Justification](docs/MILESTONE_04_AI_ML_ANALYSIS.md)
- [Milestone 05: LLM Intelligence & Guardrails](docs/MILESTONE_05_INTELLIGENCE.md)
- [Milestone 06: Vector Retrieval & RAG](docs/MILESTONE_06_RAG.md)
- [Milestone 07: Controlled Agent & Tools](docs/MILESTONE_07_AGENT.md)
- [Milestone 08: REST API & Frontend Application](docs/MILESTONE_08_APPLICATION_API.md)
- [Milestone 09: Deployment & Docker](docs/MILESTONE_09_DEPLOYMENT.md)
- [Milestone 10: Testing & Verification](docs/MILESTONE_10_TESTING.md)
- [Technical Defense & 20+ Interview Q&A](docs/TECHNICAL_DEFENSE.md)
- [Architecture Decision Log](DECISION_LOG.md)
- [Debugging Report](DEBUGGING_REPORT.md)
- [AI Usage Disclosure](AI_USAGE.md)
- [Final Completion Checklist](FINAL_CHECKLIST.md)
