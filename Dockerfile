# Multi-stage Dockerfile for EduAssist AI
FROM python:3.12-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_ENV=production \
    APP_HOST=0.0.0.0 \
    APP_PORT=8000

WORKDIR /app

# Install minimal OS dependencies for compilation and FAISS support
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libgomp1 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code, synthetic sample data, docs, and frontend
COPY app/ app/
COPY data/ data/
COPY docs/ docs/
COPY frontend/ frontend/
COPY scripts/ scripts/
COPY README.md .

# Pre-ingest sample documents to build FAISS index during build (optional/fallback)
RUN python scripts/ingest_samples.py || true

# Expose application port
EXPOSE 8000

# Health check configuration
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD curl -f http://localhost:8000/health || exit 1

# Start Uvicorn ASGI server
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
