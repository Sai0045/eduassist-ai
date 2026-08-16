# AI Usage & Collaboration Disclosure

This document provides transparent attribution of how AI coding assistants were leveraged in the design, implementation, and testing of **EduAssist AI**.

---

## 1. Scope of AI Involvement
AI coding tools (Google Gemini / Antigravity pair programmer) were utilized in the following areas:

1. **Architecture Scaffolding**: Formulating the modular folder hierarchy, abstract provider interfaces, and pipeline contracts.
2. **Boilerplate Generation**: Generating standard Pydantic schemas, FastAPI router configurations, and CSS design tokens.
3. **Synthetic Knowledge Base Authoring**: Creating realistic academic policy documents (`academic_faq.txt`, `placement_faq.txt`, `examination_guidelines.txt`, `student_services.txt`) with explicit synthetic demonstration notices.
4. **Test Suite Composition**: Writing comprehensive unit and integration test fixtures (`pytest`, `pytest-asyncio`) mocking external network dependencies.
5. **Documentation & Defense Preparation**: Drafting markdown milestone deliverables, technical explanations, and interview Q&A defenses.

## 2. Human Engineering Oversight & Validation
- Every generated file, algorithm, and configuration parameter was inspected and verified.
- The chunking algorithm, similarity metric calculations, FAISS index configurations, and fallback resilience patterns were explicitly audited for logical correctness and memory safety.
- All tests were executed in an isolated local Python environment, with genuine runtime failures debugged and resolved.

## 3. Transparency & Academic Integrity Statement
The architectural choices, data flow pipelines, anti-hallucination guardrails, and deterministic tool dispatching logic represent deliberate software engineering design decisions. No real-world proprietary or private student records were collected or indexed.
