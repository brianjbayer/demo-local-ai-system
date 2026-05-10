# --- BASE IMAGE ---
ARG BASE_IMAGE=python:3.14.4-slim
FROM ${BASE_IMAGE} AS debian-base

# Prevent Python from writing pyc files & enable unbuffered logs
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# --- BASE-VOLUMES ---
FROM debian-base AS base-volumes

# Set work directory
WORKDIR /app

# Create data directory inside container for PDFs
# RUN mkdir -p /app/data \
#   # Create chroma_db" # Directory to store ChromaDB data
#   && mkdir -p /app/chroma_db

# Declare volumes (can be mounted from host)
# VOLUME ["/app/data"]
# VOLUME ["/app/chroma_db"]

# --- BUILDER ---
FROM base-volumes AS builder

# Install system dependencies (needed for some Python packages like unstructured, chromadb, etc.)
# ARG RAG_BUILD_PACKAGES='build-essential curl git libglib2.0-0 libgl1 poppler-utils tesseract-ocr'
ARG LANGCHAIN_OLLAMA_BUILD_PACKAGES='build-essential'
ARG RAG_CHROMA_DB_PACKAGES='libglib2.0-0 libgl1'
ARG RAG_PDF_PACKAGES='poppler-utils tesseract-ocr'

# Install Python packages
COPY requirements.txt ./

RUN apt-get update && apt-get install -y \
  ${LANGCHAIN_OLLAMA_BUILD_PACKAGES} \
  ${RAG_CHROMA_DB_PACKAGES} \
  ${RAG_PDF_PACKAGES} \
  && rm -rf /var/lib/apt/lists/* \
  # Upgrade pip
  && pip install --upgrade pip \
  # Install Python dependencies
  && pip install --no-cache-dir -r requirements.txt

# Default command (override as needed)
# CMD ["python3"]
CMD ["bash"]

FROM builder AS deploy

# COPY --chown=deployer . /app/
COPY . /app/

# Entrypoint (override)
CMD ["python3", "rag_local.py"]
