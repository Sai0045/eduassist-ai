"""Controlled Tool-Based Agent and Intent Router."""

import re
from typing import Dict, Any, List, Optional
from app.config import settings
from app.core.logging_config import logger
from app.agent.tools import agent_tools
from app.rag.prompt_builder import prompt_builder, SYSTEM_INSTRUCTION
from app.llm.provider import LLMProvider
from app.llm.gemini_provider import GeminiProvider
from app.llm.fallback import FallbackProvider


class EduAssistAgent:
    """
    Controlled agent that routes queries to specialized tools
    and generates grounded answers with transparent tool tracking.
    """

    def __init__(self, llm_provider: Optional[LLMProvider] = None):
        self._llm = llm_provider

    @property
    def llm(self) -> LLMProvider:
        """Resolve LLM provider based on configuration."""
        if self._llm is not None:
            return self._llm

        if settings.LLM_PROVIDER.lower() == "gemini":
            gemini = GeminiProvider()
            if gemini.is_available():
                return gemini

        return FallbackProvider()

    def set_llm_provider(self, provider: LLMProvider):
        """Override LLM provider (useful for testing)."""
        self._llm = provider

    def detect_intent(self, query: str) -> Dict[str, Any]:
        """Classify user intent to select the appropriate tool."""
        q_lower = query.lower().strip()

        # 1. Health check intent
        if re.search(r'\b(system\s+status|health\s*check|is\s+(the\s+)?(system|index|knowledge\s*base)\s+(healthy|online|up))\b', q_lower):
            return {"intent": "health_check", "tool": "health_check", "args": {}}

        # 2. List documents intent
        if re.search(r'\b(list(\s+all)?\s+(the\s+)?documents|available\s+documents|what\s+documents|show\s+(all\s+)?files|what\s+policies|what\s+do\s+you\s+know)\b', q_lower):
            return {"intent": "list_documents", "tool": "list_available_documents", "args": {}}

        # 3. Document summary intent
        summary_patterns = [
            r'summarize\s+(?:the\s+)?(?:document\s+)?([a-zA-Z0-9_\-\.]+)',
            r'summary\s+of\s+(?:the\s+)?(?:document\s+)?([a-zA-Z0-9_\-\.]+)',
            r'overview\s+of\s+(?:the\s+)?(?:document\s+)?([a-zA-Z0-9_\-\.]+)',
            r'give\s+me\s+a\s+summary\s+of\s+([a-zA-Z0-9_\-\.]+)'
        ]
        for pat in summary_patterns:
            m = re.search(pat, q_lower)
            if m:
                target_doc = m.group(1).strip()
                return {"intent": "summarize_document", "tool": "get_document_summary", "args": {"document_name": target_doc}}

        # 4. Default: Semantic search & RAG QA
        return {"intent": "search_and_answer", "tool": "search_knowledge_base", "args": {"query": query}}

    async def process_query(self, query: str, top_k: int = settings.TOP_K) -> Dict[str, Any]:
        """
        Main entrypoint: Classifies intent, dispatches tool, and synthesizes output.
        """
        routing = self.detect_intent(query)
        tool_name = routing["tool"]
        logger.info("Agent routed query to tool '%s' (Intent: %s)", tool_name, routing["intent"])

        # Tool 1: list_available_documents
        if tool_name == "list_available_documents":
            tool_res = agent_tools.list_available_documents()
            docs = tool_res.get("documents", [])
            if not docs:
                answer = "No documents are currently indexed in the knowledge base. Please ingest documents first."
            else:
                lines = [f"### Available Institutional Documents ({len(docs)} total):\n"]
                for d in docs:
                    lines.append(f"- **{d['document_name']}** ({d['file_type'].upper()}) — {d['total_chunks']} chunks, ~{d['total_words']} words")
                answer = "\n".join(lines)

            return {
                "answer": answer,
                "tool_used": "list_available_documents",
                "intent": routing["intent"],
                "sources": [d["document_name"] for d in docs],
                "retrieved_chunks": [],
                "provider": "agent_direct"
            }

        # Tool 2: get_document_summary
        elif tool_name == "get_document_summary":
            doc_name = routing["args"]["document_name"]
            tool_res = agent_tools.get_document_summary(doc_name)
            if not tool_res["found"]:
                available = [d["document_name"] for d in agent_tools.list_available_documents().get("documents", [])]
                avail_str = ", ".join(available) if available else "none"
                return {
                    "answer": f"Could not find document matching '{doc_name}'. Available documents: {avail_str}",
                    "tool_used": "get_document_summary",
                    "intent": routing["intent"],
                    "sources": [],
                    "retrieved_chunks": [],
                    "provider": "agent_direct"
                }

            chunks = tool_res["chunks"]
            prompt = prompt_builder.build_summary_prompt(tool_res["document_name"], chunks)
            
            answer = await self._generate_with_resilience(prompt)
            return {
                "answer": answer,
                "tool_used": "get_document_summary",
                "intent": routing["intent"],
                "sources": [tool_res["document_name"]],
                "retrieved_chunks": chunks[:3],
                "provider": self.llm.provider_name
            }

        # Tool 3: health_check
        elif tool_name == "health_check":
            tool_res = agent_tools.health_check()
            status = tool_res["status"]
            answer = (
                f"### System & Vector Index Status: **{status.upper()}**\n\n"
                f"- **FAISS Index Loaded**: {tool_res['index_loaded']}\n"
                f"- **Total Documents Indexed**: {tool_res['total_documents']}\n"
                f"- **Total Chunks in Index**: {tool_res['total_chunks']}\n"
                f"- **Embedding Model**: `{tool_res['embedding_model']}`\n"
                f"- **Active LLM Provider**: `{self.llm.provider_name}`"
            )
            return {
                "answer": answer,
                "tool_used": "health_check",
                "intent": routing["intent"],
                "sources": [],
                "retrieved_chunks": [],
                "provider": "agent_direct"
            }

        # Tool 4: search_knowledge_base + RAG synthesis
        else:
            tool_res = agent_tools.search_knowledge_base(query, top_k=top_k)
            chunks = tool_res["chunks"]

            if not chunks:
                return {
                    "answer": "I could not find sufficient information in the current college knowledge base to answer this question.",
                    "tool_used": "search_knowledge_base",
                    "intent": routing["intent"],
                    "sources": [],
                    "retrieved_chunks": [],
                    "provider": "none"
                }

            prompt = prompt_builder.build_rag_prompt(query, chunks)
            answer = await self._generate_with_resilience(prompt)

            # Unique source list
            unique_sources = list(dict.fromkeys(c.get("document_name", "Unknown") for c in chunks))

            return {
                "answer": answer,
                "tool_used": "search_knowledge_base",
                "intent": routing["intent"],
                "sources": unique_sources,
                "retrieved_chunks": chunks,
                "provider": self.llm.provider_name
            }

    async def _generate_with_resilience(self, prompt: str) -> str:
        """Call LLM provider with automatic fallback if error occurs."""
        try:
            return await self.llm.generate_answer(prompt, SYSTEM_INSTRUCTION)
        except Exception as e:
            logger.warning("Primary LLM generation failed: %s. Falling back to extractive mode.", str(e))
            fallback = FallbackProvider()
            return await fallback.generate_answer(prompt, SYSTEM_INSTRUCTION)


agent = EduAssistAgent()
