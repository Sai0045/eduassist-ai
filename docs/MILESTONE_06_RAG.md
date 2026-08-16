# Milestone 06: Retrieval-Augmented Generation (RAG) Architecture

## 1. Complete RAG Flow

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant API as FastAPI /api/query
    participant Retriever as FAISS Retriever
    participant Embedder as Sentence Transformer
    participant Prompt as Prompt Builder
    participant LLM as LLM Provider (Gemini / Fallback)

    User->>API: POST /api/query (question: "What is the minimum attendance?")
    API->>Embedder: embed_query(question)
    Embedder-->>API: 384-d normalized vector
    API->>Retriever: search(vector, top_k=4, threshold=0.35)
    Retriever-->>API: List[RetrievedChunk] (text, doc, score, page)
    alt No chunks above threshold
        API-->>User: "I could not find sufficient information in the current knowledge base."
    else Chunks found
        API->>Prompt: build_grounded_prompt(question, chunks)
        Prompt-->>API: Formatted Prompt with Context & Guardrails
        API->>LLM: generate_answer(prompt)
        LLM-->>API: Grounded Answer Text
        API-->>User: JSON Response (answer, sources, retrieved_chunks, latency_ms)
    end
```

## 2. Embedding Model & Vector Space
- **Model**: `sentence-transformers/all-MiniLM-L6-v2`
- **Embedding Dimensions**: 384
- **Distance Metric**: Inner Product (`IndexFlatIP`) with unit L2 normalized vectors (equivalent to Cosine Similarity in range `[-1.0, 1.0]`).
- **Thresholding**: Similarity threshold parameter `SIMILARITY_THRESHOLD = 0.35`. Chunks scoring below this cut-off are discarded as irrelevant noise.

## 3. Metadata Preservation & Attribution
Every indexed chunk retains complete metadata:
- `document_name`: Name of the source file (e.g. `academic_faq.txt`)
- `chunk_id`: Unique chunk identifier (e.g. `academic_faq.txt_chunk_002`)
- `page_number`: Integer page index if extracted from PDF; `1` or `None` for single-page text/docx.
- `similarity_score`: Float value representing cosine similarity to the query.

## 4. Grounded Context Construction
The `PromptBuilder` structures context with clear chunk separators and document tags:
```
--- CONTEXT START ---
[Source 1: academic_faq.txt | Page: 1]
A minimum of 75% attendance is strictly mandatory across all lecture and laboratory sessions...

[Source 2: academic_faq.txt | Page: 1]
Students with attendance between 65% and 74% due to verified medical emergencies...
--- CONTEXT END ---
```
This enables the LLM to cite exact document sources accurately.
