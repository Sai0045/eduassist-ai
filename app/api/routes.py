"""FastAPI route handlers for EduAssist AI."""

from typing import Optional
from fastapi import APIRouter, File, UploadFile
from app.config import settings
from app.core.logging_config import logger
from app.api.schemas import (
    HealthResponse,
    QueryRequest,
    QueryResponse,
    DocumentListResponse,
    SummaryRequest,
    SummaryResponse,
    IngestResponse
)
from app.services.qa_service import qa_service
from app.services.document_service import document_service
from app.rag.retriever import retriever
from app.agent.agent import agent

router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check():
    """Service health inspection and component diagnostics."""
    is_ready = retriever.is_indexed()
    docs = retriever.list_documents() if is_ready else []
    llm = agent.llm

    return HealthResponse(
        status="healthy" if is_ready else "degraded (index missing)",
        app_name=settings.APP_NAME,
        version="1.0.0",
        environment=settings.APP_ENV,
        faiss_index_ready=is_ready,
        total_documents=len(docs),
        embedding_model=settings.EMBEDDING_MODEL_NAME,
        llm_provider=llm.provider_name,
        llm_ready=llm.is_available()
    )


@router.get("/api/documents", response_model=DocumentListResponse, tags=["Documents"])
async def get_documents():
    """Retrieve catalog of all active and indexed knowledge base documents."""
    docs = document_service.get_all_documents()
    return DocumentListResponse(
        total_documents=len(docs),
        documents=docs
    )


@router.post("/api/query", response_model=QueryResponse, tags=["Query"])
async def query_knowledge_base(request: QueryRequest):
    """Execute RAG / Agent query across college knowledge base."""
    result = await qa_service.answer_query(
        query=request.query,
        top_k=request.top_k or settings.TOP_K
    )
    return QueryResponse(
        query=request.query,
        answer=result["answer"],
        tool_used=result["tool_used"],
        intent=result["intent"],
        sources=result["sources"],
        retrieved_chunks=result["retrieved_chunks"],
        provider=result["provider"],
        latency_ms=result["latency_ms"]
    )


@router.post("/api/summary", response_model=SummaryResponse, tags=["Documents"])
async def summarize_document(request: SummaryRequest):
    """Generate structured summary for a specific college policy document."""
    query = f"Summarize the document {request.document_name}"
    result = await qa_service.answer_query(query=query)

    return SummaryResponse(
        document_name=request.document_name,
        summary=result["answer"],
        sources=result["sources"],
        latency_ms=result["latency_ms"]
    )


@router.post("/api/ingest", response_model=IngestResponse, tags=["Ingestion"])
async def ingest_documents(file: Optional[UploadFile] = File(None)):
    """
    Ingest a new document (PDF, DOCX, TXT) or re-index existing sample files.
    """
    if file is not None and file.filename:
        # File upload branch
        res = await document_service.save_and_ingest_file(file)
        idx_info = res["indexing_result"]
        return IngestResponse(
            message=res["message"],
            total_documents=idx_info.get("total_documents", 0),
            total_chunks=idx_info.get("total_chunks", 0),
            status=idx_info.get("status", "success")
        )
    else:
        # Batch reindex of sample directory
        idx_info = document_service.reindex_all()
        return IngestResponse(
            message="Batch re-indexing of documents directory completed successfully.",
            total_documents=idx_info.get("total_documents", 0),
            total_chunks=idx_info.get("total_chunks", 0),
            status=idx_info.get("status", "success")
        )
