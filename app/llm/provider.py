"""Abstract Base Class for LLM Providers."""

from abc import ABC, abstractmethod


class LLMProvider(ABC):
    """Abstract interface for LLM text generation."""

    @abstractmethod
    async def generate_answer(
        self,
        prompt: str,
        system_instruction: str = ""
    ) -> str:
        """Generate response given prompt and system instructions."""
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """Return True if provider is configured and ready."""
        pass

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Return provider identifier name."""
        pass
