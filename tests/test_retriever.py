"""Tests for FAISS retriever and vector search."""

import pytest
from app.rag.retriever import retriever


def test_retriever_empty_or_uninitialized():
    # If uninitialized or query misses, should not crash
    results = retriever.search(query="non_existent_topic_12345", top_k=2, threshold=0.99)
    assert isinstance(results, list)


def test_retriever_list_documents():
    docs = retriever.list_documents()
    assert isinstance(docs, list)
