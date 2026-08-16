# EduAssist AI — Screenshots & Visual Demonstration Guide

This directory contains visual artifacts and manual screenshot instructions documenting the end-to-end functionality of **EduAssist AI**.

---

## 📸 Recommended Screenshots for Submission

When submitting or showcasing EduAssist AI, capture and include the following screenshots in this directory:

| Filename | Description | Route / View | Key Elements to Highlight |
|---|---|---|---|
| `01_main_interface.png` | Main Application Dashboard | `http://localhost:8000/` | Clean layout, Suggested question chips, System status badge (Online • 6 Docs), Knowledge base sidebar |
| `02_grounded_qa_answer.png` | Grounded Natural Language QA | `http://localhost:8000/` | Student question (*"What is the minimum attendance requirement..."*), synthesized answer, latency badge (`12ms`), provider tag (`extractive_fallback` or `gemini`) |
| `03_source_citations.png` | Traceable Source References | `http://localhost:8000/` | Verified source document tags (`📄 academic_faq.txt`), page citations |
| `04_chunk_inspector.png` | Collapsible Chunk Inspector | `http://localhost:8000/` | Expanded chunk inspector showing retrieved chunk text, chunk ID, and Cosine similarity score (`0.6842`) |
| `05_agent_document_catalog.png` | Agent Tool: Document Listing | `http://localhost:8000/` | Sidebar listing all 6 indexed documents (TXT, PDF, DOCX), chunk counts, and word counts |
| `06_agent_summarization.png` | Agent Tool: Document Summary | `http://localhost:8000/` | Click on *"⚡ Summarize Document"* for `examination_guidelines.txt` showing structured policy summary |
| `07_swagger_api_docs.png` | FastAPI Swagger OpenAPI UI | `http://localhost:8000/docs` | Interactive API documentation for `/health`, `/api/documents`, `/api/query`, `/api/summary`, `/api/ingest` |
| `08_pytest_terminal_pass.png` | Automated Test Execution | Terminal | Terminal showing all 22 tests passing (`22 passed in 28.52s`) |
| `09_docker_compose_run.png` | Docker Container Execution | Terminal | `docker-compose up` showing container startup, port mapping, and healthy status |

---

## 🚀 How to Capture These Screenshots Locally

1. **Start the EduAssist AI server**:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000
   ```
2. **Open browser** to `http://localhost:8000`.
3. **Capture UI States**:
   - Click on the suggested chip: *"Attendance Rules"* $\rightarrow$ Take screenshot (`02_grounded_qa_answer.png` & `03_source_citations.png`).
   - Click *"View Retrieved Chunks"* to expand chunk details $\rightarrow$ Take screenshot (`04_chunk_inspector.png`).
   - Click *"⚡ Summarize Document"* on `examination_guidelines.txt` in the sidebar $\rightarrow$ Take screenshot (`06_agent_summarization.png`).
4. **Open Swagger Docs**:
   - Navigate to `http://localhost:8000/docs` $\rightarrow$ Take screenshot (`07_swagger_api_docs.png`).
5. **Run Pytest**:
   - In terminal, execute `pytest -v` $\rightarrow$ Take screenshot (`08_pytest_terminal_pass.png`).
