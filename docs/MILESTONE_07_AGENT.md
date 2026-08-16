# Milestone 07: Controlled Tool-Based Agent Architecture

## 1. Why a Controlled Agent / Tool Workflow?
Direct QA systems only answer isolated questions. However, students and administrators frequently require multi-step capabilities:
1. Knowing *which* policy manuals and guides are currently loaded in the system.
2. Generating a structured *summary* or overview of a specific policy file.
3. Conducting a targeted *semantic search* across knowledge base chunks.
4. Verifying overall system and vector index *health*.

EduAssist AI provides a **controlled, deterministic agent router** that analyzes user intent and invokes the optimal specialized tool without unpredictable looping or unbounded recursive agent behavior.

## 2. Implemented Tools

| Tool Name | Parameters | Purpose | Example Query Trigger |
|---|---|---|---|
| `search_knowledge_base` | `query: str, top_k: int = 4` | Performs dense semantic search against FAISS and returns matching passages with similarity scores. | "What are the rules regarding mobile phones in exam halls?" |
| `list_available_documents` | `None` | Lists all ingested documents, their chunk counts, format, and last modified timestamps. | "What documents are available?", "List all policies" |
| `get_document_summary` | `document_name: str` | Retrieves all chunks for a specific document and generates an executive overview. | "Summarize examination_guidelines.txt", "Give me an overview of placement rules" |
| `health_check` | `None` | Inspects FAISS index status, embedding dimension, document count, and LLM readiness. | "Check system status", "Is the knowledge base online?" |

## 3. Agent Tool Dispatcher Workflow

```mermaid
flowchart TD
    Q[User Prompt] --> R{Agent Intent Classifier}
    R -->|List Documents Intent| T1[Tool: list_available_documents]
    R -->|Summarize Document Intent| T2[Tool: get_document_summary]
    R -->|System Health Intent| T3[Tool: health_check]
    R -->|Specific Question Intent| T4[Tool: search_knowledge_base + RAG]
    T1 & T2 & T3 & T4 --> F[Structured Tool Output + Explanation]
```

## 4. Controlled Agent Execution vs Unbounded Complexity
By restricting the agent to a deterministic tool registry with strict input validation:
- Eliminates endless agentic loops and high token costs.
- Guarantees predictable response latency (< 500ms for tool operations, < 1.5s for LLM synthesis).
- Ensures full transparency and auditability in logs.
