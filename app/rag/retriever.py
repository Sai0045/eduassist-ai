"""Vector search retriever querying FAISS and mapping metadata."""

import json
from pathlib import Path
from typing import List, Dict, Any, Optional
import numpy as np
import faiss
from app.config import settings
from app.core.logging_config import logger
from app.rag.embeddings import embedding_service


class FAISSRetriever:
    """Loads and queries FAISS dense index with cosine similarity filtering."""

    def __init__(
        self,
        index_file: Path = settings.FAISS_INDEX_FILE,
        metadata_file: Path = settings.METADATA_FILE
    ):
        self.index_file = Path(index_file)
        self.metadata_file = Path(metadata_file)
        self._index: Optional[faiss.Index] = None
        self._metadata: List[Dict[str, Any]] = []
        self._last_loaded_mtime: float = 0.0

    def is_indexed(self) -> bool:
        """Check whether valid index and metadata files exist on disk."""
        return self.index_file.exists() and self.metadata_file.exists()

    def load_index(self, force_reload: bool = False) -> bool:
        """Load or refresh FAISS index and metadata cache."""
        if not self.is_indexed():
            logger.warning("FAISS index or metadata file does not exist.")
            self._index = None
            self._metadata = []
            return False

        try:
            current_mtime = max(
                self.index_file.stat().st_mtime,
                self.metadata_file.stat().st_mtime
            )
            if not force_reload and self._index is not None and current_mtime <= self._last_loaded_mtime:
                return True

            logger.info("Loading FAISS index from %s", self.index_file)
            self._index = faiss.read_index(str(self.index_file))

            with open(self.metadata_file, "r", encoding="utf-8") as f:
                self._metadata = json.load(f)

            self._last_loaded_mtime = current_mtime
            logger.info("Loaded %d vectors from FAISS index", self._index.ntotal)
            return True
        except Exception as e:
            logger.error("Failed to load FAISS index: %s", str(e), exc_info=True)
            self._index = None
            self._metadata = []
            return False

    def search(
        self,
        query: str,
        top_k: int = settings.TOP_K,
        threshold: float = settings.SIMILARITY_THRESHOLD
    ) -> List[Dict[str, Any]]:
        """
        Perform semantic similarity search against indexed document chunks.
        Returns filtered list of matched chunks sorted by similarity descending.
        """
        if not self.load_index():
            logger.warning("Search aborted: Vector index is not available.")
            return []

        if self._index is None or self._index.ntotal == 0:
            logger.warning("Search aborted: FAISS index is empty.")
            return []

        # Embed query vector
        query_vector = embedding_service.embed_query(query)

        # Retrieve top candidates
        k = min(top_k, self._index.ntotal)
        scores, indices = self._index.search(query_vector, k)

        results: List[Dict[str, Any]] = []
        score_row = scores[0]
        index_row = indices[0]

        for score, idx in zip(score_row, index_row):
            if idx < 0 or idx >= len(self._metadata):
                continue

            similarity = float(score)
            if similarity < threshold:
                logger.debug("Filtered out chunk %d with score %.4f < threshold %.4f", idx, similarity, threshold)
                continue

            chunk_meta = dict(self._metadata[idx])
            chunk_meta["similarity_score"] = round(similarity, 4)
            results.append(chunk_meta)

        logger.info(
            "Query '%s' retrieved %d chunks above threshold %.2f",
            query[:40],
            len(results),
            threshold
        )
        return results

    def get_document_chunks(self, document_name: str) -> List[Dict[str, Any]]:
        """Return all chunks belonging to a specific document."""
        if not self.load_index():
            return []

        return [
            chunk for chunk in self._metadata
            if chunk.get("document_name", "").lower() == document_name.lower()
        ]

    def list_documents(self) -> List[Dict[str, Any]]:
        """Return aggregated summary of all indexed documents."""
        if not self.load_index():
            return []

        doc_summary: Dict[str, Dict[str, Any]] = {}
        for chunk in self._metadata:
            name = chunk.get("document_name", "unknown")
            if name not in doc_summary:
                doc_summary[name] = {
                    "document_name": name,
                    "file_type": chunk.get("file_type", "txt"),
                    "total_chunks": 0,
                    "total_words": 0,
                    "pages": set()
                }
            doc_summary[name]["total_chunks"] += 1
            doc_summary[name]["total_words"] += chunk.get("word_count", 0)
            if "page_number" in chunk:
                doc_summary[name]["pages"].add(chunk["page_number"])

        result = []
        for name, data in doc_summary.items():
            result.append({
                "document_name": data["document_name"],
                "file_type": data["file_type"],
                "total_chunks": data["total_chunks"],
                "total_words": data["total_words"],
                "page_count": len(data["pages"]) if data["pages"] else 1
            })

        return sorted(result, key=lambda x: x["document_name"])


retriever = FAISSRetriever()
