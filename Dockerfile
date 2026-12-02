# syntax=docker/dockerfile:1
FROM python:3.13-slim

# Prevent Python from buffering stdout/stderr and writing .pyc files.
# MODULE4_RAG_DENSE=0: the Copilot searches documents by keyword (BM25) only, which keeps the embedding
# package and model out of the image and its memory. Dense search needs the module4 extra and its model.
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    MODULE4_RAG_DENSE=0

WORKDIR /app

# Install system dependencies for C extensions (e.g. psycopg2) and networking
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies first for optimal Docker layer caching (versions locked from uv.lock)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application static assets and platform code
COPY shared/ /app/shared/
COPY modules/ /app/modules/
COPY data_platform/ /app/data_platform/
COPY examples/ /app/examples/
COPY knowledge_base/ /app/knowledge_base/
COPY integrated_app.py /app/

# Create unprivileged application user for security
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Expose default port (overridden dynamically by Render via $PORT)
EXPOSE 8000

# Start Shiny application binding to 0.0.0.0 and dynamically expanding $PORT
CMD ["sh", "-c", "shiny run --host 0.0.0.0 --port ${PORT:-8000} integrated_app.py"]
