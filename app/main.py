"""FastAPI Application Entrypoint for EduAssist AI."""

from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from fastapi.exceptions import RequestValidationError

from app.config import settings
from app.core.logging_config import logger
from app.api.routes import router
from app.rag.retriever import retriever


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown lifecycle manager."""
    logger.info("==================================================")
    logger.info(" Starting %s (Environment: %s)", settings.APP_NAME, settings.APP_ENV)
    logger.info(" Base Directory: %s", settings.BASE_DIR)
    logger.info(" Documents Directory: %s", settings.DOCUMENTS_DIR)
    logger.info(" Index Directory: %s", settings.INDEX_DIR)
    logger.info(" Configured LLM Provider: %s", settings.LLM_PROVIDER)
    logger.info("==================================================")

    # Attempt to load existing FAISS index & warm up embeddings
    if retriever.is_indexed():
        retriever.load_index()
        logger.info("FAISS vector store loaded successfully at startup.")
    else:
        logger.warning("FAISS vector index not found. Run ingestion to build index.")

    try:
        from app.rag.embeddings import embedding_service
        _ = embedding_service.model
        logger.info("SentenceTransformer embedding model warmed up at startup.")
    except Exception as e:
        logger.warning("Embedding model warmup deferred: %s", e)

    yield

    logger.info("Shutting down %s.", settings.APP_NAME)


app = FastAPI(
    title="EduAssist AI API",
    description="Intelligent College Knowledge & Student Support Assistant with RAG and Agent Tools.",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(router)

# Custom Exception Handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.warning("Validation error on %s: %s", request.url.path, exc.errors())
    return JSONResponse(
        status_code=422,
        content={
            "detail": "Input validation failed. Please verify query parameters and body constraints.",
            "errors": exc.errors()
        }
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error("Unhandled exception on %s: %s", request.url.path, str(exc), exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "detail": "An internal server error occurred while processing your request.",
            "error_type": type(exc).__name__
        }
    )


# Mount Frontend Assets
frontend_path = settings.BASE_DIR / "frontend"
if frontend_path.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_path)), name="static")

    @app.get("/", include_in_schema=False)
    async def serve_index():
        return FileResponse(frontend_path / "index.html")
