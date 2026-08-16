"""Pydantic request and response schemas for EduAssist AI API."""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


# Health check schemas
class HealthResponse(BaseModel):
    status: str = Field(..., example="healthy")
    app_name: str = Field(..., example="EduAssist AI")
    version: str = Field(..., example="1.0.0")
    environment: str = Field(..., example="development")
    faiss_index_ready: bool = Field(..., example=True)
    total_documents: int = Field(..., example=4)
    embedding_model: str = Field(..., example="all-MiniLM-L6-v2")
    llm_provider: str = Field(..., example="gemini")
    llm_ready: bool = Field(..., example=True)


# Query schemas
class QueryRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=1000, example="What is the minimum attendance requirement?")
    top_k: Optional[int] = Field(default=4, ge=1, le=10, example=4)


class RetrievedChunkItem(BaseModel):
    chunk_id: str
    document_name: str
    page_number: Optional[int] = 1
    similarity_score: Optional[float] = 0.0
    text: str


class QueryResponse(BaseModel):
    query: str
    answer: str
    tool_used: str
    intent: str
    sources: List[str]
    retrieved_chunks: List[Dict[str, Any]]
    provider: str
    latency_ms: float


# Document catalog schemas
class DocumentItem(BaseModel):
    document_name: str
    file_type: str
    total_chunks: int
    total_words: int
    page_count: int


class DocumentListResponse(BaseModel):
    total_documents: int
    documents: List[DocumentItem]


# Document summary schemas
class SummaryRequest(BaseModel):
    document_name: str = Field(..., min_length=1, example="examination_guidelines.txt")


class SummaryResponse(BaseModel):
    document_name: str
    summary: str
    sources: List[str]
    latency_ms: float


# Ingestion response
class IngestResponse(BaseModel):
    message: str
    total_documents: int
    total_chunks: int
    status: str
