# Milestone 04: Data Analysis & ML Architecture Rationale

## 1. Knowledge Base Data Analysis
EduAssist AI includes a dedicated analysis script (`scripts/analyze_data.py`) to profile the ingested knowledge corpus.

### Typical Corpus Metrics:
- **Total Documents**: 4 synthetic policy manuals (`academic_faq.txt`, `placement_faq.txt`, `examination_guidelines.txt`, `student_services.txt`)
- **Total Chunks**: ~18–25 chunks (with 500-char chunk size and 100-char overlap)
- **Mean Chunk Length**: ~340 characters
- **Vocabulary Diversity**: Comprehensive academic domain terminology covering grading, credits, attendance, probation, placement tiers, curfew, malpractice, and financial aid.

## 2. Why Traditional Classification / Regression is Not Applicable
A critical engineering decision in this system is why classical supervised Machine Learning (e.g., Logistic Regression, Random Forest, XGBoost) is **not** appropriate for this problem:

1. **Unbounded Question Distribution**: Student inquiries are open-ended natural language questions with an infinite variety of phrasing, syntax, and synonyms. Classification algorithms require a fixed, predefined set of target classes.
2. **Dynamic Knowledge Updates**: In a college environment, policies, dates, and fees change frequently. Retraining supervised classifiers for every policy update is inefficient, expensive, and fragile.
3. **Synthesis vs Categorization**: Students do not merely want their question categorized into "Placement" or "Academics"; they need a precise, synthesised natural-language explanation drawn from multiple specific lines in a guideline.
4. **Retrieval-Augmented Generation (RAG) Superiority**: RAG decouples knowledge storage (vector index) from language comprehension (LLM). Updating policies simply requires re-indexing the document without modifying model weights.

## 3. Data Quality Observations
- **Chunk Boundaries**: Semantic boundary preservation prevents splitting key clauses (e.g., separating a rule from its exception).
- **Metadata Association**: Maintaining source document names and page numbers enables accurate citation attribution, building user trust.
