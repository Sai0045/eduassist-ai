"""Tests for LLM providers and fallback mechanism."""

import pytest
from app.llm.gemini_provider import GeminiProvider
from app.llm.fallback import FallbackProvider, MockLLMProvider


def test_gemini_provider_availability_without_key():
    provider = GeminiProvider(api_key="")
    assert provider.is_available() is False


@pytest.mark.asyncio
async def test_fallback_provider_returns_grounded_excerpts():
    provider = FallbackProvider()
    assert provider.is_available() is True

    prompt = (
        "=== VERIFIED COLLEGE CONTEXT PASSAGES ===\n"
        "[Source 1: academic_faq.txt (Page 1)]\n"
        "A minimum of 75% attendance is strictly mandatory.\n"
        "=========================================\n\n"
        "STUDENT QUESTION: What is the attendance rule?"
    )

    answer = await provider.generate_answer(prompt)
    assert "75% attendance" in answer
    assert "Local Extractive Mode" in answer


@pytest.mark.asyncio
async def test_fallback_provider_handles_empty_context():
    provider = FallbackProvider()
    prompt = (
        "=== VERIFIED COLLEGE CONTEXT PASSAGES ===\n"
        "No relevant context passages found.\n"
        "=========================================\n\n"
        "STUDENT QUESTION: What is the fee?"
    )
    answer = await provider.generate_answer(prompt)
    assert "could not find sufficient information" in answer.lower()
