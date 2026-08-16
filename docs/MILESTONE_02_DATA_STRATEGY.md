# Milestone 02: Data Strategy & Synthetic Knowledge Base

> **IMPORTANT DISCLAIMER**: All sample documents included in this repository (`academic_faq.txt`, `placement_faq.txt`, `examination_guidelines.txt`, `student_services.txt`) are **synthetic demonstration documents** created exclusively for validating and testing EduAssist AI. They are **not** official institutional policies of any actual university or college.

---

## 1. Document Inventory & Structure

| Document Name | Primary Domain | Core Topics Covered | Format |
|---|---|---|---|
| `academic_faq.txt` | Academic Policies | Course credit limits (16-26), add/drop window (10 days), 75% attendance rule, CGPA letter grades (O to F), Dean's List (9.0 SGPA), 160 credits for B.Tech | UTF-8 Text |
| `placement_faq.txt` | Career Services | CDC registration deadline (July 31), 6.5 CGPA threshold, One-Student-One-Offer rules (Tier-1, Dream, Super Dream), 8th-sem internship NOC | UTF-8 Text |
| `examination_guidelines.txt` | Examination Controller | Hall ticket requirements, 20-min reporting rule, allowed/prohibited items, malpractice penalties, re-evaluation fee (500 INR, 10-day window) | UTF-8 Text |
| `student_services.txt` | Campus Welfare | Library hours & quotas (4 books / 14 days, 5 INR fine), 24/7 Health Centre, hostel curfew (09:30 PM / 10:30 PM), merit/need scholarships | UTF-8 Text |

## 2. Ingestion & Format Requirements
EduAssist AI supports three foundational document formats:
1. **Plain Text (`.txt`)**: Standard UTF-8 encoded text files.
2. **Adobe PDF (`.pdf`)**: Extracted page-by-page via `PyMuPDF` (`fitz`), preserving structural page numbers.
3. **Microsoft Word (`.docx`)**: Parsed paragraph-by-paragraph and table-by-table via `python-docx`.

## 3. Data Quality & Preprocessing Strategy
- **Header/Footer Stripping**: Removing repetitive headers, disclaimers, or page markers that pollute vector space.
- **Whitespace & Control Character Normalization**: Replacing multiple consecutive newlines and non-printable Unicode characters.
- **Section & Heading Preservation**: Maintaining bullet hierarchy and Q&A pairings so that questions remain coupled to answers during chunking.

## 4. Privacy, Security & Student Data Protection
- **No Personally Identifiable Information (PII)**: The knowledge base strictly indexes institutional policy documents, not personal student records, grades, or transcripts.
- **Stateless Query Processing**: User queries are evaluated ephemerally; no student conversational history is persisted to unencrypted disk or third-party servers.
- **Local Embedding Vector Space**: Vector embeddings are generated locally on the server via Sentence Transformers without transmitting document content to external third-party embedding providers.

## 5. Limitations & Future Data Strategy
- **Complex Multi-Column Scans / OCR**: Scanned handwritten documents or image-only PDFs currently require an OCR pre-processing step (e.g., Tesseract or Google Cloud Vision).
- **Dynamic Policy Versioning**: When university circulars update, the incremental ingestion pipeline allows re-indexing without rebuilding the entire database.
