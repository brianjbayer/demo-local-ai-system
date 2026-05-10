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

# --- BUILDER ---
FROM base-volumes AS builder

# Install system dependencies
ARG LANGCHAIN_OLLAMA_BUILD_PACKAGES='build-essential'

# Install Python packages
COPY requirements.txt ./

RUN apt-get update \
  && apt-get install -y ${LANGCHAIN_OLLAMA_BUILD_PACKAGES} \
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
CMD ["python3", "agent_local.py"]
