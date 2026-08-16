"""Tests for FastAPI endpoints."""

import pytest
from fastapi.testclient import TestClient


def test_health_endpoint(client: TestClient):
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert data["app_name"] == "EduAssist AI"
    assert "embedding_model" in data


def test_documents_endpoint(client: TestClient):
    response = client.get("/api/documents")
    assert response.status_code == 200
    data = response.json()
    assert "total_documents" in data
    assert isinstance(data["documents"], list)


def test_query_endpoint_empty_query_rejected(client: TestClient):
    response = client.post("/api/query", json={"query": "   "})
    assert response.status_code == 422


def test_query_endpoint_too_long_query_rejected(client: TestClient):
    long_query = "x" * 1050
    response = client.post("/api/query", json={"query": long_query})
    assert response.status_code == 422


def test_query_endpoint_valid_request(client: TestClient):
    response = client.post("/api/query", json={"query": "What documents are available?"})
    assert response.status_code == 200
    data = response.json()
    assert "answer" in data
    assert "tool_used" in data
    assert "latency_ms" in data


def test_summary_endpoint_valid_request(client: TestClient):
    response = client.post("/api/summary", json={"document_name": "academic_faq.txt"})
    assert response.status_code == 200
    data = response.json()
    assert "summary" in data
    assert data["document_name"] == "academic_faq.txt"


def test_openapi_docs_endpoint(client: TestClient):
    response = client.get("/docs")
    assert response.status_code == 200
