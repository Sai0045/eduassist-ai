"""Configuration management for EduAssist AI using Pydantic Settings."""

from pathlib import Path
from typing import List
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # App General Settings
    APP_NAME: str = "EduAssist AI"
    APP_ENV: str = "development"
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8000
    LOG_LEVEL: str = "INFO"

    # Base Directories
    BASE_DIR: Path = Path(__file__).resolve().parent.parent
    DATA_DIR: Path = Field(default_factory=lambda: Path("data"))
    DOCUMENTS_DIR: Path = Field(default_factory=lambda: Path("data/sample_documents"))
    INDEX_DIR: Path = Field(default_factory=lambda: Path("data/index"))
    FAISS_INDEX_FILE: Path = Field(default_factory=lambda: Path("data/index/faiss_index.bin"))
    METADATA_FILE: Path = Field(default_factory=lambda: Path("data/index/metadata.json"))

    # RAG / Embeddings
    EMBEDDING_MODEL_NAME: str = "all-MiniLM-L6-v2"
    CHUNK_SIZE: int = 500
    CHUNK_OVERLAP: int = 100
    TOP_K: int = 4
    SIMILARITY_THRESHOLD: float = 0.35

    # LLM Settings
    LLM_PROVIDER: str = "gemini"  # "gemini", "mock", "fallback"
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-1.5-flash"

    # Uploads & Security
    MAX_UPLOAD_SIZE_MB: int = 10
    ALLOWED_EXTENSIONS: List[str] = ["pdf", "docx", "txt"]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    def resolve_paths(self):
        """Ensure paths are resolved relative to BASE_DIR if relative."""
        if not self.DATA_DIR.is_absolute():
            self.DATA_DIR = self.BASE_DIR / self.DATA_DIR
        if not self.DOCUMENTS_DIR.is_absolute():
            self.DOCUMENTS_DIR = self.BASE_DIR / self.DOCUMENTS_DIR
        if not self.INDEX_DIR.is_absolute():
            self.INDEX_DIR = self.BASE_DIR / self.INDEX_DIR
        if not self.FAISS_INDEX_FILE.is_absolute():
            self.FAISS_INDEX_FILE = self.BASE_DIR / self.FAISS_INDEX_FILE
        if not self.METADATA_FILE.is_absolute():
            self.METADATA_FILE = self.BASE_DIR / self.METADATA_FILE


settings = Settings()
settings.resolve_paths()
