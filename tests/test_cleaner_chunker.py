"""Tests for text cleaner and semantic chunker."""

import pytest
from app.ingestion.cleaner import TextCleaner
from app.ingestion.chunker import TextChunker


def test_text_cleaner_normalizes_whitespace_and_unicode():
    raw = "  This   is a \u00a0 test   with “smart quotes” and ‘single quotes’.  \n\n\n\nNext line.  "
    cleaned = TextCleaner.clean(raw)
    assert "“" not in cleaned
    assert "”" not in cleaned
    assert '"smart quotes"' in cleaned
    assert "'single quotes'" in cleaned
    assert "\n\n\n" not in cleaned


def test_text_cleaner_removes_divider_lines():
    raw = "Header Section\n====================\nContent line 1\n--------------------\nContent line 2"
    cleaned = TextCleaner.clean(raw)
    assert "====" not in cleaned
    assert "----" not in cleaned
    assert "Content line 1" in cleaned
    assert "Content line 2" in cleaned


def test_text_chunker_generates_valid_chunks():
    chunker = TextChunker(chunk_size=100, chunk_overlap=20)
    page_data = {
        "text": "Paragraph one is short. Paragraph two has more words and describes college rules. Paragraph three completes the document with final notes.",
        "document_name": "test_rules.txt",
        "page_number": 1,
        "file_type": "txt"
    }

    chunks = chunker.chunk_document_page(page_data)
    assert len(chunks) >= 1
    for chunk in chunks:
        assert chunk["document_name"] == "test_rules.txt"
        assert chunk["page_number"] == 1
        assert "text" in chunk
        assert chunk["char_count"] > 0
        assert chunk["word_count"] > 0


def test_text_chunker_invalid_overlap_raises():
    with pytest.raises(ValueError):
        TextChunker(chunk_size=100, chunk_overlap=100)
