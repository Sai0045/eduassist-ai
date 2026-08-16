# Milestone 05: LLM Intelligence, Provider Abstraction & Guardrails

## 1. Provider Abstraction Architecture

EduAssist AI defines an abstract base interface `LLMProvider` that isolates the application business logic from specific cloud or local model vendors:

```python
class LLMProvider(ABC):
    @abstractmethod
    async def generate_answer(self, prompt: str, system_instruction: str = "") -> str:
        """Generate text completion from prompt and system instruction."""
        pass
```

### Supported Providers:
1. **GeminiProvider (`app/llm/gemini_provider.py`)**: Connects to Google Gemini models (e.g., `gemini-1.5-flash` or `gemini-1.5-pro`) using the `google-genai` / REST API when `GEMINI_API_KEY` is configured in `.env`.
2. **FallbackProvider / Local Fallback (`app/llm/fallback.py`)**: Extractive summarizer that directly synthesizes retrieved passages when no LLM API key is present or when external API calls fail or timeout.
3. **MockProvider**: Used for deterministic, offline unit and integration testing without network calls.

## 2. Grounded System Instruction & Anti-Hallucination Guardrail

The LLM prompt is engineered to enforce strict groundedness:

```
You are EduAssist AI — an intelligent, authoritative college knowledge and student support assistant.
Answer the user's question STRICTLY and ONLY using the provided context passages.

Strict Rules:
1. If the provided context does not contain sufficient information to answer the question accurately, explicitly state:
   "I could not find sufficient information in the college knowledge base to answer this question."
2. NEVER invent, extrapolate, or hallucinate policies, dates, fees, rules, course codes, or requirements.
3. Cite the relevant document titles mentioned in the context.
4. Keep the tone professional, supportive, concise, and clear.
```

## 3. Resilient Error Handling & Fallback Flow
If the external LLM call encounters rate limits (HTTP 429), quota exhaustion, network disconnection, or missing API keys:
- The system **never crashes**.
- It gracefully falls back to structured extractive retrieval (`FallbackProvider`), returning the exact retrieved passages, similarity scores, and source documents with an explanatory notice:
  *"Direct LLM synthesis is currently operating in offline extractive mode. Here are the most relevant verified excerpts from the knowledge base:"*
