# Milestone 08: Application Architecture, REST API & Frontend

## 1. REST API Specification (FastAPI)

EduAssist AI exposes standard, asynchronous REST API endpoints with Pydantic v2 schemas, automatic input validation, and interactive Swagger UI documentation at `/docs`.

### Key Endpoints:

| Method | Endpoint | Description | Request Body | Response Format |
|---|---|---|---|---|
| `GET` | `/health` | Diagnostic status of service, vector index, and LLM configuration | None | `HealthResponse` |
| `GET` | `/api/documents` | Catalog of ingested documents and metadata | None | `DocumentListResponse` |
| `POST` | `/api/ingest` | Ingests new PDF, DOCX, or TXT document or triggers sample re-indexing | `UploadFile` (multipart) or empty for sample sync | `IngestResponse` |
| `POST` | `/api/query` | RAG and Agent query processing endpoint | `{"query": str, "top_k": int}` | `QueryResponse` |
| `POST` | `/api/summary` | Summarizes a designated document | `{"document_name": str}` | `SummaryResponse` |
| `GET` | `/docs` | Interactive OpenAPI / Swagger documentation | None | HTML / UI |

## 2. Input Validation & Error Handling
- **Empty / Whitespace Queries**: Returns HTTP 422 with a descriptive validation error.
- **Excessive Length Queries**: Capped at 1,000 characters to prevent prompt injection or buffer abuse.
- **Unrecognized File Formats**: Ingestion endpoint validates file magic headers and extensions against `.pdf`, `.docx`, `.txt`.
- **File Upload Limits**: Enforces 10 MB payload ceiling.
- **Empty / Unindexed Knowledge Base**: Returns helpful 200 payload or 400 bad request with clear prompt to run ingestion.

## 3. Web Interface (Frontend)
The frontend is built using standard responsive HTML, CSS, and Vanilla JavaScript with a clean, modern aesthetic:
- **Status Indicator**: Live badge showing backend connection & knowledge base state.
- **Interactive Query Area**: Auto-expanding textarea, submit button with loading spinner, and keyboard shortcut (`Ctrl+Enter` / `Cmd+Enter`).
- **Quick Query Suggestions**: One-click pills for frequent student questions (attendance, placement, exams, library).
- **Answer Presentation Card**: Markdown-rendered responses with highlighted key terms.
- **Expandable Source Cards**: Shows source document, page number, similarity score, and exact excerpt.
- **Document Management Sidebar**: Lists active documents with chunk counts and provides instant document summarization triggers.
