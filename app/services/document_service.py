"""Document management, upload, and indexing service."""

from pathlib import Path
from typing import List, Dict, Any
from fastapi import UploadFile, HTTPException
from app.config import settings
from app.core.logging_config import logger
from app.utils.validators import sanitize_filename, validate_file_extension
from app.ingestion.indexer import indexer
from app.rag.retriever import retriever


class DocumentService:
    """Coordinates document storage, validation, and vector indexing operations."""

    def __init__(self):
        self.doc_dir = settings.DOCUMENTS_DIR
        self.doc_dir.mkdir(parents=True, exist_ok=True)

    def get_all_documents(self) -> List[Dict[str, Any]]:
        """List all indexed documents with statistics."""
        return retriever.list_documents()

    def get_document_summary(self, document_name: str) -> Dict[str, Any]:
        """Retrieve chunks for a document to construct a summary."""
        chunks = retriever.get_document_chunks(document_name)
        if not chunks:
            raise HTTPException(
                status_code=404,
                detail=f"Document '{document_name}' not found in knowledge base."
            )
        return {
            "document_name": document_name,
            "chunk_count": len(chunks),
            "chunks": chunks
        }

    async def save_and_ingest_file(self, file: UploadFile) -> Dict[str, Any]:
        """Save uploaded file securely and update the vector index."""
        if not file.filename:
            raise HTTPException(status_code=400, detail="Empty filename provided.")

        clean_name = sanitize_filename(file.filename)
        validate_file_extension(clean_name)

        target_path = self.doc_dir / clean_name

        # Read file contents and check size
        contents = await file.read()
        max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
        if len(contents) > max_bytes:
            raise HTTPException(
                status_code=400,
                detail=f"File exceeds maximum allowed size of {settings.MAX_UPLOAD_SIZE_MB}MB."
            )

        # Write file to disk
        with open(target_path, "wb") as f:
            f.write(contents)

        logger.info("Saved uploaded file to %s (%d bytes)", target_path, len(contents))

        # Re-index all documents
        index_result = indexer.build_index_from_directory(self.doc_dir)
        retriever.load_index(force_reload=True)

        return {
            "message": f"Successfully uploaded and indexed '{clean_name}'.",
            "file_name": clean_name,
            "file_size_bytes": len(contents),
            "indexing_result": index_result
        }

    def reindex_all(self) -> Dict[str, Any]:
        """Trigger re-indexing of all files in sample documents directory."""
        logger.info("Triggering full re-indexing of directory: %s", self.doc_dir)
        res = indexer.build_index_from_directory(self.doc_dir)
        retriever.load_index(force_reload=True)
        return res


document_service = DocumentService()
