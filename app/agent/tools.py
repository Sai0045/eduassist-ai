"""Tool definitions for EduAssist AI Agent workflow."""

from typing import Dict, Any
from app.rag.retriever import retriever
from app.config import settings
from app.core.logging_config import logger


class AgentTools:
    """Core tool registry for the EduAssist AI controlled agent."""

    @staticmethod
    def search_knowledge_base(
        query: str,
        top_k: int = settings.TOP_K,
        threshold: float = settings.SIMILARITY_THRESHOLD
    ) -> Dict[str, Any]:
        """
        Tool 1: Dense semantic vector search across all indexed college documents.
        Returns matching chunks, similarity scores, and document metadata.
        """
        logger.info("Agent executing Tool: search_knowledge_base for '%s'", query[:40])
        chunks = retriever.search(query=query, top_k=top_k, threshold=threshold)
        return {
            "tool": "search_knowledge_base",
            "query": query,
            "match_count": len(chunks),
            "chunks": chunks
        }

    @staticmethod
    def list_available_documents() -> Dict[str, Any]:
        """
        Tool 2: List all indexed documents, chunk counts, and file types.
        """
        logger.info("Agent executing Tool: list_available_documents")
        docs = retriever.list_documents()
        return {
            "tool": "list_available_documents",
            "total_documents": len(docs),
            "documents": docs
        }

    @staticmethod
    def get_document_summary(document_name: str) -> Dict[str, Any]:
        """
        Tool 3: Retrieve all chunks for a specific document and return for summarization.
        """
        logger.info("Agent executing Tool: get_document_summary for '%s'", document_name)
        chunks = retriever.get_document_chunks(document_name)
        if not chunks:
            # Try fuzzy match against available docs
            all_docs = retriever.list_documents()
            for doc in all_docs:
                if document_name.lower() in doc["document_name"].lower():
                    chunks = retriever.get_document_chunks(doc["document_name"])
                    document_name = doc["document_name"]
                    break

        return {
            "tool": "get_document_summary",
            "document_name": document_name,
            "found": bool(chunks),
            "chunk_count": len(chunks),
            "chunks": chunks
        }

    @staticmethod
    def health_check() -> Dict[str, Any]:
        """
        Tool 4: Diagnostic check of vector index, embedding model, and documents.
        """
        logger.info("Agent executing Tool: health_check")
        is_indexed = retriever.is_indexed()
        docs = retriever.list_documents() if is_indexed else []
        total_chunks = sum(d["total_chunks"] for d in docs) if docs else 0

        return {
            "tool": "health_check",
            "status": "healthy" if is_indexed and total_chunks > 0 else "degraded",
            "index_loaded": is_indexed,
            "total_documents": len(docs),
            "total_chunks": total_chunks,
            "embedding_model": settings.EMBEDDING_MODEL_NAME
        }


agent_tools = AgentTools()
