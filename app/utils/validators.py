"""Input validation and security sanitization utilities."""

import re
from pathlib import Path
from fastapi import HTTPException
from app.config import settings


def sanitize_filename(filename: str) -> str:
    """
    Sanitize uploaded filenames to prevent directory traversal and injection.
    Only allows alphanumeric characters, dashes, underscores, and dots.
    """
    cleaned = Path(filename).name
    # Remove any dangerous characters
    cleaned = re.sub(r'[^a-zA-Z0-9_.-]', '_', cleaned)
    if not cleaned or cleaned.startswith('.'):
        cleaned = f"doc_{cleaned.lstrip('.')}"
    return cleaned


def validate_file_extension(filename: str) -> str:
    """Validate that the file has an allowed extension."""
    ext = Path(filename).suffix.lower().lstrip('.')
    if ext not in settings.ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"File extension '.{ext}' is not supported. Allowed formats: {', '.join(settings.ALLOWED_EXTENSIONS)}"
        )
    return ext


def validate_query_text(query: str) -> str:
    """Validate user natural language queries."""
    if not query or not query.strip():
        raise HTTPException(
            status_code=422,
            detail="Question query cannot be empty or solely whitespace."
        )
    cleaned = query.strip()
    if len(cleaned) > 1000:
        raise HTTPException(
            status_code=422,
            detail="Question is too long (maximum 1000 characters)."
        )
    return cleaned
