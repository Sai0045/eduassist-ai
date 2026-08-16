"""Google Gemini LLM Provider implementation with error resilience."""

import os
from typing import Optional
from app.config import settings
from app.core.logging_config import logger
from app.llm.provider import LLMProvider


class GeminiProvider(LLMProvider):
    """Integrates Google Gemini APIs using the official SDK or REST."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model_name: str = settings.GEMINI_MODEL
    ):
        self.api_key = api_key or settings.GEMINI_API_KEY or os.environ.get("GEMINI_API_KEY", "")
        self.model_name = model_name
        self._client = None

    def is_available(self) -> bool:
        """Check if a non-empty API key is present."""
        return bool(self.api_key and self.api_key.strip())

    @property
    def provider_name(self) -> str:
        return f"gemini ({self.model_name})"

    def _get_client(self):
        """Initialize Google GenAI client."""
        if self._client is None and self.is_available():
            try:
                from google import genai
                self._client = genai.Client(api_key=self.api_key)
            except Exception as e:
                logger.error("Failed to initialize google-genai client: %s", str(e))
                self._client = None
        return self._client

    async def generate_answer(
        self,
        prompt: str,
        system_instruction: str = ""
    ) -> str:
        """Generate response via Gemini SDK or async REST fallback."""
        if not self.is_available():
            raise RuntimeError("Gemini API key is not configured.")

        # Try Google GenAI Client
        client = self._get_client()
        if client:
            try:
                # Synchronous call wrapped for async execution
                import asyncio
                from google.genai import types

                config = types.GenerateContentConfig(
                    system_instruction=system_instruction if system_instruction else None,
                    temperature=0.2,
                )

                loop = asyncio.get_running_loop()
                response = await loop.run_in_executor(
                    None,
                    lambda: client.models.generate_content(
                        model=self.model_name,
                        contents=prompt,
                        config=config
                    )
                )

                if response and response.text:
                    return response.text.strip()
                raise ValueError("Empty response from Gemini API.")
            except Exception as e:
                logger.error("Gemini SDK call failed: %s", str(e), exc_info=True)
                raise e

        # Fallback to direct REST API via httpx
        return await self._generate_via_rest(prompt, system_instruction)

    async def _generate_via_rest(self, prompt: str, system_instruction: str) -> str:
        """Direct REST invocation of Gemini API via httpx."""
        import httpx
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model_name}:generateContent?key={self.api_key}"

        payload = {
            "contents": [{
                "parts": [{"text": prompt}]
            }],
            "generationConfig": {
                "temperature": 0.2
            }
        }
        if system_instruction:
            payload["systemInstruction"] = {
                "parts": [{"text": system_instruction}]
            }

        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()
            candidates = data.get("candidates", [])
            if candidates and "content" in candidates[0]:
                parts = candidates[0]["content"].get("parts", [])
                if parts and "text" in parts[0]:
                    return parts[0]["text"].strip()
            raise ValueError(f"Unexpected response format from Gemini REST: {data}")
