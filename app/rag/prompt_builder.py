"""Context formatting and prompt generation for grounded LLM answers."""

from typing import List, Dict, Any


SYSTEM_INSTRUCTION = (
    "You are EduAssist AI — an intelligent, authoritative college knowledge and student support assistant. "
    "Your mission is to provide accurate, helpful, and concise answers to student and faculty inquiries. "
    "STRICT GROUNDING RULES:\n"
    "1. Answer ONLY using the facts directly stated in the provided Context Passages.\n"
    "2. If the Context Passages do not contain sufficient information to answer the question with certainty, "
    "you MUST state: 'I could not find sufficient information in the current college knowledge base to answer this question.'\n"
    "3. NEVER invent, assume, extrapolate, or hallucinate policies, dates, marks, percentages, deadlines, fees, rules, or contact details.\n"
    "4. Cite the source document name(s) and page number(s) where applicable.\n"
    "5. Maintain a polite, supportive, and professional tone."
)


class PromptBuilder:
    """Builds grounded context payloads and queries for the LLM."""

    @staticmethod
    def build_context_block(chunks: List[Dict[str, Any]]) -> str:
        """Format retrieved chunks into a clear structured context block."""
        if not chunks:
            return "No relevant context passages found."

        passages = []
        for i, chunk in enumerate(chunks, 1):
            doc = chunk.get("document_name", "Unknown")
            page = chunk.get("page_number", 1)
            text = chunk.get("text", "").strip()
            passages.append(f"[Source {i}: {doc} (Page {page})]\n{text}")

        return "\n\n".join(passages)

    @classmethod
    def build_rag_prompt(cls, query: str, chunks: List[Dict[str, Any]]) -> str:
        """Create the complete user prompt combining context and question."""
        context_str = cls.build_context_block(chunks)
        return (
            f"=== VERIFIED COLLEGE CONTEXT PASSAGES ===\n"
            f"{context_str}\n"
            f"=========================================\n\n"
            f"STUDENT QUESTION: {query}\n\n"
            f"Please provide a grounded, clear, and structured answer following your strict instructions:"
        )

    @classmethod
    def build_summary_prompt(cls, document_name: str, chunks: List[Dict[str, Any]]) -> str:
        """Create a prompt for structured document summarization."""
        combined_text = "\n\n".join(chunk.get("text", "") for chunk in chunks)
        return (
            f"=== DOCUMENT CONTENT: {document_name} ===\n"
            f"{combined_text}\n"
            f"=========================================\n\n"
            f"Please provide an executive summary of the document '{document_name}'. "
            f"Highlight key rules, eligibility criteria, deadlines, and procedural steps using clear bullet points."
        )


prompt_builder = PromptBuilder()
