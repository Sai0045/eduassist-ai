# Technical Defense & Architectural Interview Guide

This document prepares engineers and stakeholders to defend the architecture, implementation choices, and design tradeoffs of **EduAssist AI**.

---

## 1. Deep Concept Explanations

### 1.1 Python & Asynchronous Web Architecture
- **FastAPI / ASGI**: Built on Starlette and Uvicorn, FastAPI leverages Python's `asyncio` event loop. This enables non-blocking I/O for concurrent database/network calls (such as dispatching LLM queries and reading file streams) without spinning up costly operating system threads.
- **Pydantic v2**: High-performance data validation compiled with Rust (`pydantic-core`), ensuring type safety, strict constraint enforcement, and automatic OpenAPI schema generation.

### 1.2 Document Processing & Normalization
- **Multi-Format Extraction**: Text from PDFs is extracted page-by-page via `PyMuPDF` (`fitz`), preserving structural page numbers. DOCX files are parsed with `python-docx` across paragraphs and table grids. Plain text files are decoded with UTF-8 and latin-1 fallback.
- **Normalization**: Unicode canonical normalization (NFKC) cleans curly quotes, em-dashes, and non-breaking spaces. Decorative header/footer dividers (`====`, `----`) are stripped to prevent vector distortion.

### 1.3 Chunking Strategy & Context Preservation
- **Recursive Splitting**: Rather than naive fixed character cuts, the chunker uses a hierarchical hierarchy: Paragraphs (`\n\n`) $\rightarrow$ Sentences (`. `) $\rightarrow$ Words (` `).
- **Chunk Size (500 chars) & Overlap (100 chars)**: The 100-character sliding overlap guarantees that rules spanning across arbitrary chunk boundaries are not bisected, preserving semantic context during embedding.

### 1.4 Dense Embeddings & Vector Space
- **Dense Representation**: Unlike sparse representations (TF-IDF, BM25) which rely on exact keyword matches, dense vector embeddings map words, phrases, and semantic concepts into continuous $d$-dimensional space ($d=384$ for `all-MiniLM-L6-v2`).
- **Semantic Distance**: Synonymous concepts (e.g. "curfew" and "late night entry rules") map to proximal coordinates in the latent space.

### 1.5 FAISS Index & Cosine Similarity
- **IndexFlatIP**: We utilize FAISS `IndexFlatIP` (Inner Product). By L2-normalizing all chunk vectors ($\|v\|_2 = 1$), the inner product $\langle u, v \rangle = \sum u_i v_i$ is mathematically identical to Cosine Similarity:
  $$\text{Cosine Similarity}(u, v) = \frac{u \cdot v}{\|u\|_2 \|v\|_2} = u_{\text{norm}} \cdot v_{\text{norm}}$$
- **Thresholding**: Chunks scoring below $\tau = 0.35$ are discarded, preventing irrelevant context from polluting the LLM prompt.

### 1.6 Retrieval-Augmented Generation (RAG) & Guardrails
- **Prompt Injection & Hallucination Defense**: System prompts enforce strict grounding. The LLM is prohibited from assuming or fabricating facts outside the injected context block.
- **Source Attribution**: Transparent document and page metadata is returned alongside answers, ensuring user trust.

### 1.7 Controlled Tool-Based Agent
- **Intent Router**: Identifies user query patterns (listing documents, summarizing a file, system health, or QA) and dispatches to specialized deterministic functions, eliminating runaway agentic loops.

### 1.8 Fault Tolerance & Fallback Handling
- **Graceful Degradation**: If an external LLM API key is absent, expired, rate-limited, or network-disconnected, the application routes the retrieved passages to a deterministic `FallbackProvider` that synthesizes an extractive summary without crashing.

---

## 2. Technical Interview Questions & Model Answers

### Q1: Why did you choose RAG instead of fine-tuning an LLM on college policies?
**Answer**: Fine-tuning embeds knowledge statically into model weights, which is expensive, prone to catastrophic forgetting, cannot cite exact source pages, and requires retraining every time a policy or date changes. RAG decouples knowledge storage (vector index) from language reasoning (LLM), allowing real-time document updates in seconds with zero retraining cost and transparent citations.

### Q2: Why is FAISS preferred over a full cloud vector database like Pinecone?
**Answer**: For institutional knowledge bases with thousands of document chunks, in-process FAISS runs entirely locally in memory, executes searches in microseconds, has zero network latency, zero operational subscription costs, and requires no external network connection during offline testing or local Docker execution.

### Q3: How does Inner Product search in FAISS compute Cosine Similarity?
**Answer**: When vectors are L2-normalized to unit length ($\|x\|_2 = 1$), the cosine similarity formula simplifies directly to the dot product ($\mathbf{a} \cdot \mathbf{b}$). FAISS `IndexFlatIP` computes dot products with optimized BLAS/SIMD CPU vector instructions, providing exact cosine similarity rankings.

### Q4: What embedding model is used and why?
**Answer**: We use `all-MiniLM-L6-v2` from Sentence Transformers. It maps sentences into a 384-dimensional dense space. It achieves high semantic search benchmark scores while maintaining a tiny memory footprint (~80 MB) and running sub-10ms inferences on standard CPUs.

### Q5: How do you prevent hallucination when a student asks about a rule not in the documents?
**Answer**: We apply two layers: (1) Retrieval thresholding ($\tau = 0.35$) returns empty context if no document is relevant; (2) System prompt guardrails strictly command the model to say *"I could not find sufficient information in the current knowledge base"* whenever the context lacks the answer, forbidding assumption or extrapolation.

### Q6: What happens if the Gemini API key is missing or quota is exhausted?
**Answer**: The system uses a provider abstraction with a `FallbackProvider`. If the external API fails or is not configured, the system extracts key sentences directly from the top-scoring retrieved chunks and returns them clearly labeled as local extractive mode, ensuring uninterrupted service.

### Q7: Why is chunk overlap necessary?
**Answer**: Without overlap, a critical sentence or policy clause split right at the character boundary would lose its subject or qualifying condition in both chunks. A 100-character overlap ensures contextual continuity across boundaries.

### Q8: How is the agent controlled to avoid infinite loops?
**Answer**: Instead of unconstrained autonomous loops (like raw ReAct), we implemented a deterministic intent classifier and tool dispatcher. The query is classified into a single targeted tool execution (`list_available_documents`, `get_document_summary`, `health_check`, or `search_knowledge_base`), guaranteeing $O(1)$ tool invocation and deterministic latency.

### Q9: How are PDF page numbers preserved during ingestion?
**Answer**: We use `PyMuPDF` (`fitz`), which iterates over physical document page objects. Each page's text is extracted with its explicit index `page.number + 1` and attached to the chunk's metadata dictionary before vector indexing.

### Q10: How does FastAPI handle concurrent query requests?
**Answer**: FastAPI runs on Uvicorn using Python's `asyncio` event loop. Asynchronous route handlers (`async def`) yield execution during I/O operations (such as HTTP calls to LLM APIs or asynchronous disk reads), allowing thousands of concurrent connections to be served efficiently on a single worker process.

### Q11: What security measures prevent malicious file uploads?
**Answer**: (1) Strict file extension allowlist (`.pdf`, `.docx`, `.txt`); (2) Filename sanitization via regex removing directory traversal characters (`../`); (3) Upload payload size capping (10 MB); (4) No dynamic code evaluation (`eval` or `exec`) on file contents.

### Q12: Why is traditional classification (e.g. Logistic Regression) not suitable for this task?
**Answer**: Classifiers categorize text into fixed predefined buckets. Students ask open-ended, multi-clause natural language questions requiring detailed sentence synthesis and citations. Updating rules in a classifier requires re-labeling datasets and retraining models.

### Q13: How is student privacy protected in this architecture?
**Answer**: The vector index only stores public institutional policy manuals, not student records or grades. Queries are processed statelessly in memory and not logged with PII or stored in external analytics databases.

### Q14: How does the document summarization tool work?
**Answer**: `get_document_summary` retrieves all indexed chunks belonging to a designated document name and constructs an executive summary prompt formatted with structured bullet points for policy overviews.

### Q15: What is the purpose of the `/health` endpoint?
**Answer**: It acts as a diagnostic probe for container orchestrators (like Kubernetes or Docker) and frontend monitors, verifying vector index availability, document count, active LLM provider status, and embedding model readiness without exposing secrets.

### Q16: How do you mock external LLM calls during pytest execution?
**Answer**: In `tests/conftest.py`, we inject a `MockLLMProvider` into the agent singleton. This replaces external network calls with deterministic mock responses, allowing the entire test suite to execute offline in seconds.

### Q17: How is metadata synchronized with FAISS vectors?
**Answer**: FAISS indices map vectors to zero-based integer IDs ($0, 1, \dots, N-1$). We serialize an array of metadata dictionaries (`metadata.json`) where the list index exactly corresponds to the FAISS internal vector ID.

### Q18: What is the role of `uvicorn` in deployment?
**Answer**: Uvicorn is a lightning-fast ASGI (Asynchronous Server Gateway Interface) web server implementation for Python, based on `uvloop` and `httptools`. It translates incoming HTTP/WebSocket traffic into ASGI events for FastAPI.

### Q19: How does the application support multi-stage container deployment?
**Answer**: The `Dockerfile` installs minimal system libraries (`libgomp1`, `gcc`), installs dependencies from `requirements.txt`, copies application layers, builds the sample index, and exposes health checks for production container management.

### Q20: How would you scale this architecture to millions of documents?
**Answer**: (1) Transition from in-memory `IndexFlatIP` to an approximate nearest neighbor index like FAISS `IndexIVFFlat` or `IndexHNSW` for sub-millisecond retrieval on billions of vectors; (2) Shard the index across distributed vector nodes; (3) Implement Redis semantic caching for high-frequency student queries.
