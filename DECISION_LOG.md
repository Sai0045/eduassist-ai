# Architecture Decision Log (ADR)

This log documents the key engineering decisions, rationale, alternatives evaluated, and rejection justifications for **EduAssist AI**.

---

### Decision 1: FastAPI for Backend Framework
- **Decision**: Use FastAPI as the primary REST API and web application server.
- **Reason**: Native async/await support, automatic OpenAPI/Swagger documentation generation, tight integration with Pydantic v2 data validation, and high throughput.
- **Alternative Evaluated**: Flask or Django.
- **Why Rejected**: Flask lacks built-in async and automatic type validation without heavy third-party extensions; Django is overly heavy for a microservice RAG API and introduces unwanted database ORM boilerplate.

---

### Decision 2: FAISS (Facebook AI Similarity Search) with IndexFlatIP
- **Decision**: Use `faiss-cpu` with `IndexFlatIP` (Inner Product) on normalized vectors.
- **Reason**: Blazing fast exact $k$-NN search in memory with zero external database service dependency; inner product on L2-normalized embeddings is mathematically identical to cosine similarity in range $[-1.0, 1.0]$.
- **Alternative Evaluated**: Pinecone, Weaviate, Qdrant, ChromaDB.
- **Why Rejected**: Cloud vector DBs (Pinecone) introduce vendor lock-in, API costs, network latency, and require internet access for tests; heavy vector DBs add multi-container overhead. FAISS runs locally in-process.

---

### Decision 3: Sentence Transformers (`all-MiniLM-L6-v2`) for Dense Embeddings
- **Decision**: Use `sentence-transformers/all-MiniLM-L6-v2` locally.
- **Reason**: 384-dimensional dense vectors provide an ideal balance of retrieval accuracy, low memory footprint (~80 MB RAM), and fast sub-10ms CPU inference.
- **Alternative Evaluated**: OpenAI `text-embedding-3-small` or Google Gemini Embeddings.
- **Why Rejected**: Cloud embedding APIs introduce per-token costs, rate limits, and network latency on every document ingestion and user search. Local embeddings guarantee 100% offline retrieval capability.

---

### Decision 4: Retrieval-Augmented Generation (RAG) Architecture
- **Decision**: Decouple domain knowledge into a vector index and feed retrieved context to the LLM at inference time.
- **Reason**: Eliminates hallucinations on institutional policies, enables real-time updates by re-indexing documents without model fine-tuning, and provides clear source citations.
- **Alternative Evaluated**: Supervised fine-tuning (SFT) or hardcoded classification.
- **Why Rejected**: Fine-tuning is static, expensive, prone to factual hallucinations, and cannot cite specific source pages dynamically.

---

### Decision 5: Controlled Deterministic Agent & Tool Workflow
- **Decision**: Implement a deterministic intent router dispatching to explicit tools (`search_knowledge_base`, `list_available_documents`, `get_document_summary`, `health_check`).
- **Reason**: Prevents non-deterministic runaway multi-agent loops, controls token expenditure, guarantees sub-second tool execution, and provides transparent auditability.
- **Alternative Evaluated**: Unconstrained ReAct / LangChain Agent loops.
- **Why Rejected**: Unconstrained agents often enter recursive hallucination loops, suffer from unpredictable tool calls, and degrade user experience with high latency.

---

### Decision 6: Configurable LLM Provider with Extractive Fallback
- **Decision**: Create an abstract `LLMProvider` interface supporting Google Gemini, deterministic mocks for testing, and an automatic `FallbackProvider`.
- **Reason**: Guarantees zero downtime. If no API key is provided or external APIs fail, the application gracefully returns verified extractive excerpts rather than crashing.
- **Alternative Evaluated**: Hardcoding a single external vendor API.
- **Why Rejected**: Breaks portability and causes immediate failure in offline or quota-exceeded environments.

---

### Decision 7: Multi-Format Ingestion via PyMuPDF and python-docx
- **Decision**: Native extraction using `pymupdf` (`fitz`) for PDF and `python-docx` for Word documents.
- **Reason**: Fast C-based text extraction with accurate page number tracking in PDFs, and clean paragraph/table parsing in DOCX files.
- **Alternative Evaluated**: `pypdf`, `pdfminer.six`, `unstructured`.
- **Why Rejected**: `pypdf` frequently fails on complex layouts; `unstructured` has massive dependency bloat (> 2GB).

---

### Decision 8: Docker Containerization with Multi-Stage Caching
- **Decision**: Package the service using `python:3.12-slim` and standard `Dockerfile` / `docker-compose.yml`.
- **Reason**: Ensures cross-platform consistency across development, testing, and production environments with simple volume mounting for persistent indexes.
- **Alternative Evaluated**: Bare-metal virtual machine deployment.
- **Why Rejected**: Lacks reproducibility across developer machines and cloud providers.
