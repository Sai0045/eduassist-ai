"""Pytest test configuration and shared fixtures."""

import pytest
import os
import sys
from pathlib import Path

# Anchor project root to sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from fastapi.testclient import TestClient
from app.config import settings
from app.main import app
from app.llm.fallback import MockLLMProvider
from app.agent.agent import agent


@pytest.fixture(scope="session", autouse=True)
def setup_test_environment(tmp_path_factory):
    """Ensure test paths and mock settings."""
    # Set mock LLM provider for tests
    agent.set_llm_provider(MockLLMProvider("Verified grounded mock response for tests."))


@pytest.fixture
def client():
    """FastAPI test client fixture."""
    return TestClient(app)


@pytest.fixture
def sample_text_document(tmp_path):
    """Create a temporary valid text document."""
    file_path = tmp_path / "sample_academic.txt"
    file_path.write_text(
        "ACADEMIC REGULATIONS\n\n"
        "Students must register for minimum 16 credits and maximum 26 credits.\n"
        "A minimum of 75% attendance is strictly mandatory across all courses.\n",
        encoding="utf-8"
    )
    return file_path
