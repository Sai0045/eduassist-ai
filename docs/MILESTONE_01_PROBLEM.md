# Milestone 01: Problem Statement & Solution Formulation

## 1. Project Title
**EduAssist AI — Intelligent College Knowledge & Student Support Assistant**

## 2. Problem Statement
In modern academic institutions and universities, critical student-facing information is fragmented across dozens of unstructured documents, including:
- Academic rules, grading policies, and credit regulations
- Placement brochures, eligibility criteria, and interview protocols
- Controller of Examination guidelines, scrutiny windows, and malpractice regulations
- Campus student welfare, library rules, counseling, hostel timings, and scholarships

Students frequently struggle to locate accurate, timely, and authoritative answers to day-to-day queries. Manual searching through PDFs, DOCX circulars, and notices is time-consuming, prone to misinterpretation, and overburdens administrative faculty and helpdesks with repetitive inquiries.

## 3. Target Users
1. **Undergraduate and Postgraduate Students**: Needing instant clarification on credits, exams, library fines, hostel curfew, or campus placement rules.
2. **Academic Advisors and Faculty Mentors**: Needing rapid references to precise institutional guidelines when advising students on probation or add/drop deadlines.
3. **Campus Placement & Welfare Coordinators**: Needing an automated frontline assistant to answer frequent student inquiries regarding drive registrations and eligibility.
4. **Prospective Students & Parents**: Seeking standard administrative guidelines and campus regulations.

## 4. Key Pain Points Addressed
- **Information Fragmentation**: Policies are distributed across disconnected PDF, DOCX, and text circulars.
- **Search Friction & Keyword Mismatch**: Traditional search fails when students ask natural conversational questions (e.g., "Can I drop a subject if my health is bad?" vs "Article 4.2: Course Condonation & Medical Withdrawal").
- **Hallucination & Misinformation**: General-purpose AI tools often hallucinate non-existent rules or dates; students need answers strictly grounded in verified institutional documents.
- **Administrative Overload**: Staff spend hundreds of hours per semester answering the same high-frequency questions.

## 5. Proposed Solution
EduAssist AI provides an intelligent, end-to-end Retrieval-Augmented Generation (RAG) knowledge assistant with a controlled agent tool workflow:
- **Multi-format Ingestion Engine**: Ingests PDF, DOCX, and TXT documents, cleans formatting noise, chunks with overlap, and extracts structural metadata.
- **Dense Vector Retrieval**: Uses local open-source Sentence Transformers (`all-MiniLM-L6-v2`) and FAISS vector indexing for high-speed semantic search.
- **Strictly Grounded LLM Response**: Uses a configurable LLM provider (Google Gemini 1.5 Flash with fallback logic) that answers strictly from retrieved context with transparent source citations.
- **Controlled Tool-Based Agent**: Provides explicit tools for semantic search, document cataloging, document summarization, and system diagnostics.
- **Production-Ready Web Application & REST API**: Built on FastAPI with asynchronous endpoints, Pydantic validation, structured logging, health checks, and a responsive web interface.

## 6. Expected Outcome
- **Sub-second Semantic Retrieval**: Instant lookup across college regulations.
- **Zero-Hallucination Policy**: LLM is instructed to explicitly report if information is absent from the knowledge base.
- **Traceable Source Attribution**: Every response provides citations (document title, chunk ID, relevant excerpt).
- **Reduced Staff Overhead**: Automates up to 80% of repetitive student inquiries.

## 7. Why AI / RAG is Required
Traditional keyword search (e.g., Ctrl+F / SQL LIKE) fails on semantic nuances, synonyms, and natural-language queries. Conversely, standard generative LLMs hallucinate specific institutional rules that they were never trained on. RAG combines the semantic precision of dense vector embeddings with the synthesis capabilities of LLMs, delivering grounded, explainable, and up-to-date answers without costly model retraining.
