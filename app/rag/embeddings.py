"""Embedding model wrapper using Sentence Transformers."""

import numpy as np
from typing import List
from app.config import settings
from app.core.logging_config import logger


class EmbeddingService:
    """Singleton-backed embedding service producing normalized dense vectors."""

    _instance = None
    _model = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(EmbeddingService, cls).__new__(cls)
        return cls._instance

    @property
    def model(self):
        """Lazy load SentenceTransformer model."""
        if self._model is None:
            logger.info("Loading SentenceTransformer model: %s", settings.EMBEDDING_MODEL_NAME)
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(settings.EMBEDDING_MODEL_NAME)
            logger.info("SentenceTransformer model loaded successfully.")
        return self._model

    def embed_texts(self, texts: List[str]) -> np.ndarray:
        """
        Embed a list of text strings into normalized float32 vectors.
        Output shape: (len(texts), embedding_dim)
        """
        if not texts:
            return np.empty((0, 384), dtype=np.float32)

        embeddings = self.model.encode(
            texts,
            show_progress_bar=False,
            convert_to_numpy=True,
            normalize_embeddings=True
        )
        return embeddings.astype(np.float32)

    def embed_query(self, query: str) -> np.ndarray:
        """
        Embed a single query string into normalized 2D vector of shape (1, embedding_dim).
        """
        embedding = self.model.encode(
            [query],
            show_progress_bar=False,
            convert_to_numpy=True,
            normalize_embeddings=True
        )
        return embedding.astype(np.float32)

    @property
    def dimension(self) -> int:
        """Return embedding dimension."""
        # all-MiniLM-L6-v2 is 384 dimensions
        return 384


embedding_service = EmbeddingService()
