"""Document loading utilities for TXT, PDF, and DOCX formats."""

from pathlib import Path
from typing import List, Dict, Any, Union
from app.core.logging_config import logger
from app.utils.validators import validate_file_extension


class DocumentLoader:
    """Multi-format document reader preserving structure and metadata."""

    @staticmethod
    def load_txt(file_path: Union[str, Path]) -> List[Dict[str, Any]]:
        """Load standard text file."""
        path = Path(file_path)
        logger.debug("Loading TXT file: %s", path.name)
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
        except UnicodeDecodeError:
            # Fallback to latin-1
            with open(path, "r", encoding="latin-1") as f:
                content = f.read()

        return [{
            "text": content,
            "document_name": path.name,
            "page_number": 1,
            "file_type": "txt"
        }]

    @staticmethod
    def load_pdf(file_path: Union[str, Path]) -> List[Dict[str, Any]]:
        """Load PDF file page by page using PyMuPDF."""
        import pymupdf as fitz
        path = Path(file_path)
        logger.debug("Loading PDF file: %s", path.name)
        pages = []
        doc = fitz.open(path)
        for page_idx in range(len(doc)):
            page = doc[page_idx]
            text = page.get_text("text")
            if text and text.strip():
                pages.append({
                    "text": text,
                    "document_name": path.name,
                    "page_number": page_idx + 1,
                    "file_type": "pdf"
                })
        doc.close()
        return pages

    @staticmethod
    def load_docx(file_path: Union[str, Path]) -> List[Dict[str, Any]]:
        """Load DOCX file paragraphs and tables using python-docx."""
        import docx
        path = Path(file_path)
        logger.debug("Loading DOCX file: %s", path.name)
        doc = docx.Document(path)
        
        paragraphs = []
        for p in doc.paragraphs:
            if p.text.strip():
                paragraphs.append(p.text.strip())

        # Also extract table text
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_text:
                    paragraphs.append(row_text)

        full_text = "\n\n".join(paragraphs)
        return [{
            "text": full_text,
            "document_name": path.name,
            "page_number": 1,
            "file_type": "docx"
        }]

    @classmethod
    def load_file(cls, file_path: Union[str, Path]) -> List[Dict[str, Any]]:
        """Dispatch document loading based on file extension."""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"Document file not found: {path}")

        ext = validate_file_extension(path.name)
        if ext == "txt":
            return cls.load_txt(path)
        elif ext == "pdf":
            return cls.load_pdf(path)
        elif ext == "docx":
            return cls.load_docx(path)
        else:
            raise ValueError(f"Unsupported file extension: {ext}")
