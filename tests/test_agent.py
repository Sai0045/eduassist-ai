"""Tests for EduAssist AI agent intent routing and tool execution."""

import pytest
from app.agent.agent import agent


def test_agent_intent_detection():
    # Health check
    intent = agent.detect_intent("Check system status please")
    assert intent["intent"] == "health_check"
    assert intent["tool"] == "health_check"

    # List documents
    intent = agent.detect_intent("What documents are available?")
    assert intent["intent"] == "list_documents"
    assert intent["tool"] == "list_available_documents"

    # Summarize document
    intent = agent.detect_intent("Summarize the document examination_guidelines.txt")
    assert intent["intent"] == "summarize_document"
    assert intent["tool"] == "get_document_summary"

    # Standard QA
    intent = agent.detect_intent("What is the minimum attendance requirement?")
    assert intent["intent"] == "search_and_answer"
    assert intent["tool"] == "search_knowledge_base"


@pytest.mark.asyncio
async def test_agent_health_check_execution():
    res = await agent.process_query("Is the system healthy?")
    assert "System & Vector Index Status" in res["answer"]
    assert res["tool_used"] == "health_check"


@pytest.mark.asyncio
async def test_agent_list_documents_execution():
    res = await agent.process_query("List all documents")
    assert res["tool_used"] == "list_available_documents"
    assert isinstance(res["sources"], list)
