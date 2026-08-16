"""Fallback extractive response generator when external LLM is unavailable."""

import re
from typing import List, Dict, Any, Optional
from app.llm.provider import LLMProvider
from app.core.logging_config import logger


class FallbackProvider(LLMProvider):
    """
    Deterministic offline provider that extracts relevant sentences directly
    from retrieved context passages without calling external APIs.
    """

    def __init__(self):
        pass

    def is_available(self) -> bool:
        return True

    @property
    def provider_name(self) -> str:
        return "extractive_fallback"

    async def generate_answer(
        self,
        prompt: str,
        system_instruction: str = ""
    ) -> str:
        """
        Extract and format information from the prompt's context block.
        """
        logger.info("Executing extractive fallback answer generator.")

        # Extract passages from prompt
        match = re.search(
            r'=== VERIFIED COLLEGE CONTEXT PASSAGES ===\s*(.*?)\s*=========================================',
            prompt,
            re.DOTALL
        )

        if not match:
            # Check for document summary prompt
            summary_match = re.search(
                r'=== DOCUMENT CONTENT: (.*?) ===\s*(.*?)\s*=========================================',
                prompt,
                re.DOTALL
            )
            if summary_match:
                doc_title = summary_match.group(1).strip()
                content = summary_match.group(2).strip()
                return self._generate_summary_fallback(doc_title, content)

            return "I could not find sufficient information in the current college knowledge base to answer this question."

        context_block = match.group(1).strip()
        if not context_block or "No relevant context passages found." in context_block:
            return "I could not find sufficient information in the current college knowledge base to answer this question."

        # Parse passages
        sources = re.findall(r'\[Source \d+: (.*?)\]\s*(.*?)(?=\n\n\[Source|\Z)', context_block, re.DOTALL)
        if not sources:
            return f"**Direct Extracted Context:**\n\n{context_block}"

        output_lines = [
            "*(Note: Generated via Local Extractive Mode)*\n",
            "Based on the verified college documents, here is the relevant information:\n"
        ]

        for src_meta, text in sources:
            clean_text = text.strip()
            # Split into meaningful bullet points or sentences
            points = [p.strip() for p in clean_text.split('\n') if p.strip()]
            for point in points:
                if point.startswith(('Q:', 'A:', '-', '*', '1.', '2.', '3.', '4.', '5.')):
                    output_lines.append(f"• {point}")
                else:
                    output_lines.append(f"• {point}")

        return "\n".join(output_lines)

    def _generate_summary_fallback(self, doc_title: str, content: str) -> str:
        """Create structured summary for document."""
        lines = [line.strip() for line in content.split('\n') if line.strip()]
        key_lines = [l for l in lines if not l.startswith("===")][:12]
        formatted = "\n".join(f"- {line}" for line in key_lines)
        return (
            f"### Summary of {doc_title}\n\n"
            f"**Key Guidelines & Policies:**\n\n"
            f"{formatted}"
        )


class MockLLMProvider(LLMProvider):
    """Deterministic mock provider for unit tests and verification."""

    def __init__(self, fixed_response: str = "Mock grounded answer with verified college facts."):
        self.fixed_response = fixed_response

    def is_available(self) -> bool:
        return True

    @property
    def provider_name(self) -> str:
        return "mock_test_provider"

    async def generate_answer(
        self,
        prompt: str,
        system_instruction: str = ""
    ) -> str:
        if "No relevant context passages found." in prompt:
            return "I could not find sufficient information in the current college knowledge base to answer this question."
        return self.fixed_response


fallback_provider = FallbackProvider()
