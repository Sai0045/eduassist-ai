# Milestone 10: Testing & Verification Strategy

## 1. Testing Framework
EduAssist AI employs `pytest` with `pytest-asyncio` for comprehensive unit and integration testing. All external network boundaries (such as Gemini LLM API calls) are isolated using mock providers or unit test fixtures to guarantee 100% offline, deterministic execution.

## 2. Test Suite Breakdown

| Test Module | Coverage & Verification Area |
|---|---|
| `tests/test_api.py` | Health endpoint (`/health`), document listing (`/api/documents`), query API (`/api/query`), empty and invalid inputs (HTTP 422), summary API (`/api/summary`), ingestion API. |
| `tests/test_cleaner_chunker.py` | Whitespace normalization, disclaimer removal, recursive chunk splitting, overlap consistency, chunk boundary checks. |
| `tests/test_loaders.py` | Multi-format loading (TXT, PDF, DOCX), error handling on non-existent or corrupted files, page number preservation. |
| `tests/test_retriever.py` | FAISS vector store indexing, similarity search, top-k retrieval, threshold filtering, empty index handling. |
| `tests/test_agent.py` | Tool dispatching, intent routing (`list_documents`, `summary`, `search`, `health`), parameter extraction, agent fallback. |
| `tests/test_llm_fallback.py` | LLM abstraction interface, Gemini provider mock synthesis, fallback provider behavior when API key is absent or when remote API fails. |

## 3. Running Test Suite

```bash
# Run full test suite with verbose output
pytest -v

# Run with coverage report
pytest --cov=app tests/
```
