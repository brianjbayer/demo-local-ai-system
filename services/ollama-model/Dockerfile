# --- BASE IMAGE ---
ARG BASE_IMAGE=debian:trixie-slim
FROM ${BASE_IMAGE} AS debian-base

# --- Ollama Base ---
FROM debian-base AS ollama-base

ARG OLLAMA_PACKAGES='ca-certificates curl'

RUN apt-get update \
  && apt-get -y dist-upgrade \
  && apt-get install -y ${OLLAMA_PACKAGES} \
  && rm -rf /var/lib/apt/lists/*

# --- Builder Layer ---
FROM ollama-base AS builder

ARG OLLAMA_INSTALL_PACKAGES='zstd'

RUN apt-get update \
  && apt-get -y dist-upgrade \
  && apt-get install -y ${OLLAMA_INSTALL_PACKAGES} \
  && rm -rf /var/lib/apt/lists/* \
  # Install Ollama per ollama doc
  && curl -fsSL https://ollama.com/install.sh | sh

# --- Server Image ---
FROM ollama-base AS server

# Copy minimum installed ollama from builder
COPY --from=builder /usr/local/bin/ollama /usr/local/bin/ollama
COPY --from=builder /usr/local/lib/ollama /usr/local/lib/ollama

# Expose the default Ollama port
ARG OLLAMA_PORT=11434
EXPOSE ${OLLAMA_PORT}

# Set environment variables for containerized execution
ARG OLLAMA_HOST=0.0.0.0
ENV OLLAMA_HOST=${OLLAMA_HOST}

# Start the Ollama server
CMD ["/usr/local/bin/ollama", "serve"]

# --- Deploy Image ---
FROM server AS deploy

# Copy the entry point
COPY --chmod=755 entrypoint.sh /entrypoint.sh

# Install model
ENTRYPOINT ["/entrypoint.sh"]
