"""Question answering and prompt orchestration service."""

import time
from typing import Dict, Any
from app.config import settings
from app.core.logging_config import logger
from app.utils.validators import validate_query_text
from app.agent.agent import agent


class QAService:
    """Coordinates query validation, latency timing, and agent dispatching."""

    async def answer_query(
        self,
        query: str,
        top_k: int = settings.TOP_K
    ) -> Dict[str, Any]:
        """Validate input query, route through agent, and benchmark latency."""
        cleaned_query = validate_query_text(query)
        start_time = time.perf_counter()

        logger.info("Processing student query: '%s' (top_k=%d)", cleaned_query, top_k)
        result = await agent.process_query(cleaned_query, top_k=top_k)

        latency_ms = round((time.perf_counter() - start_time) * 1000, 2)
        result["latency_ms"] = latency_ms
        logger.info("Query finished in %s ms via tool '%s'", latency_ms, result.get("tool_used"))

        return result


qa_service = QAService()
