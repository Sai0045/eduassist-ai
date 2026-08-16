"""FAISS vector indexer and metadata management."""

import json
from pathlib import Path
from typing import List, Dict, Any
import numpy as np
import faiss
from app.config import settings
from app.core.logging_config import logger
from app.ingestion.loaders import DocumentLoader
from app.ingestion.cleaner import TextCleaner
from app.ingestion.chunker import TextChunker
from app.rag.embeddings import embedding_service


class DocumentIndexer:
    """Manages creation, serialization, and updating of the FAISS vector index."""

    def __init__(
        self,
        index_file: Path = settings.FAISS_INDEX_FILE,
        metadata_file: Path = settings.METADATA_FILE
    ):
        self.index_file = Path(index_file)
        self.metadata_file = Path(metadata_file)
        self.chunker = TextChunker()

    def build_index_from_directory(
        self,
        documents_dir: Path = settings.DOCUMENTS_DIR
    ) -> Dict[str, Any]:
        """Ingest and index all supported documents from directory."""
        doc_dir = Path(documents_dir)
        if not doc_dir.exists():
            raise FileNotFoundError(f"Documents directory not found: {doc_dir}")

        all_files = []
        for ext in settings.ALLOWED_EXTENSIONS:
            all_files.extend(list(doc_dir.glob(f"*.{ext}")))

        logger.info("Found %d documents in %s for indexing", len(all_files), doc_dir)
        return self.index_files(all_files)

    def index_files(self, file_paths: List[Path]) -> Dict[str, Any]:
        """Process, chunk, embed, and index a list of file paths."""
        all_chunks: List[Dict[str, Any]] = []

        for file_path in file_paths:
            try:
                pages = DocumentLoader.load_file(file_path)
                for page in pages:
                    cleaned_text = TextCleaner.clean(page["text"])
                    page["text"] = cleaned_text

                chunks = self.chunker.chunk_all_pages(pages)
                all_chunks.extend(chunks)
                logger.info("Processed %s -> %d chunks", file_path.name, len(chunks))
            except Exception as e:
                logger.error("Failed to process %s: %s", file_path.name, str(e), exc_info=True)

        if not all_chunks:
            logger.warning("No chunks generated from documents.")
            return {"status": "empty", "total_documents": len(file_paths), "total_chunks": 0}

        # Generate dense embeddings
        texts = [chunk["text"] for chunk in all_chunks]
        embeddings = embedding_service.embed_texts(texts)

        # Create FAISS Index with Inner Product metric (cosine similarity on normalized vectors)
        dimension = embeddings.shape[1]
        index = faiss.IndexFlatIP(dimension)
        index.add(embeddings)

        # Ensure index directory exists
        self.index_file.parent.mkdir(parents=True, exist_ok=True)
        self.metadata_file.parent.mkdir(parents=True, exist_ok=True)

        # Save FAISS index
        faiss.write_index(index, str(self.index_file))

        # Save metadata synchronized with vector IDs
        with open(self.metadata_file, "w", encoding="utf-8") as f:
            json.dump(all_chunks, f, indent=2)

        logger.info(
            "Successfully indexed %d chunks across %d documents. Index saved to %s",
            len(all_chunks),
            len(file_paths),
            self.index_file
        )

        return {
            "status": "success",
            "total_documents": len(file_paths),
            "total_chunks": len(all_chunks),
            "embedding_dimension": dimension,
            "index_path": str(self.index_file),
            "metadata_path": str(self.metadata_file)
        }


indexer = DocumentIndexer()
