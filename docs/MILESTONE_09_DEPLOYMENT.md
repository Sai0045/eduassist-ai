# Milestone 09: Deployment, Docker & Containerization

## 1. Containerization Architecture
EduAssist AI is fully containerized using a slim Python base image (`python:3.12-slim`) with multi-stage layer caching for rapid builds and lightweight deployments.

## 2. Docker Configuration Files

### `Dockerfile`
- Base: `python:3.12-slim`
- Installs minimal system build dependencies (`gcc`, `g++`, `libgomp1` for FAISS vector operations)
- Copies `requirements.txt` and pre-installs Python packages
- Copies application source, sample data, and frontend assets
- Exposes port `8000`
- Configures default healthcheck via `curl -f http://localhost:8000/health`
- Runs `uvicorn app.main:app --host 0.0.0.0 --port 8000`

### `docker-compose.yml`
- Defines service `eduassist-ai`
- Mounts host volume for persistent vector indices (`./data/index:/app/data/index`)
- Forwards port `8000:8000`
- Reads environment variables from `.env`

## 3. Docker Build & Run Commands

```bash
# 1. Build the Docker image
docker build -t eduassist-ai .

# 2. Run container with environment configuration
docker run -d --name eduassist-service \
  --env-file .env \
  -p 8000:8000 \
  -v $(pwd)/data/index:/app/data/index \
  eduassist-ai

# Or with docker-compose:
docker-compose up -d
```

## 4. Local Non-Docker Execution

```bash
# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# or: .\.venv\Scripts\Activate.ps1  # Windows PowerShell

# Install dependencies
pip install -r requirements.txt

# Ingest sample documents & build FAISS index
python scripts/ingest_samples.py

# Start application server
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
