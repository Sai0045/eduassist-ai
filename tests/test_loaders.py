"""Tests for multi-format document loaders."""

import pytest
from pathlib import Path
from app.ingestion.loaders import DocumentLoader


def test_load_txt_file(tmp_path):
    txt_file = tmp_path / "test.txt"
    txt_file.write_text("Test content for plain text.", encoding="utf-8")

    pages = DocumentLoader.load_txt(txt_file)
    assert len(pages) == 1
    assert "Test content" in pages[0]["text"]
    assert pages[0]["document_name"] == "test.txt"
    assert pages[0]["page_number"] == 1


def test_load_non_existent_file_raises():
    with pytest.raises(FileNotFoundError):
        DocumentLoader.load_file("non_existent_path.pdf")


def test_load_unsupported_extension_raises(tmp_path):
    invalid_file = tmp_path / "test.exe"
    invalid_file.write_bytes(b"MZ\x90\x00")
    with pytest.raises(Exception):
        DocumentLoader.load_file(invalid_file)
