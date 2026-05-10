# Demonstration of a Local AI System

This project, `demo-local-ai-system`, demonstrates a scalable
local AI architecture built around containerized AI services
and orchestration using Docker Compose.

> :bow: The project is based upon the freeCodeCamp tutorial:
 [*“How to Build Your Own Local AI: Create Free RAG and AI Agents with Qwen 3 and Ollama”*](https://www.freecodecamp.org/news/build-a-local-ai/)

Unlike the original tutorial implementation, this project focuses
on **scalable AI system design** by separating models, tooling,
and supporting systems into independently orchestrated Docker services.

This design keeps orchestration separated from experimentation and
allows developers to independently test and iterate on AI workflows.

:skull_and_crossbones: **THIS IS NOT THE WAY TO AI LOCALLY**.
Running separate model servers in containers does not utilize the GPU
and is not performant.  However, you can observe the failures and
differences in behavior and performance when Docker system resources
are changed.

---

## Overview

This demonstration environment showcases:

- Multiple local Ollama-managed **AI models** including
  Large Language Model (LLM)
- **Retrieval-Augmented Generation (RAG)** systems
- Custom **AI tools**
- **AI agents**
- Docker Compose orchestration
- Modular and scalable system separation

The architecture is intentionally structured so that models and services can be independently managed, replaced, scaled, or extended.

### Key Features

- Fully local AI execution
- Docker-based orchestration
- Separation of concerns between:
  - model runtimes
  - RAG systems
  - agents
  - supporting services
- Manual execution of RAG and agent workflows through Python scripts
- Extensible framework for experimentation and development

### Repository Structure

Example high-level structure:

```text
demo-local-ai-system/
├── scripts/
│   ├── dockercomposeagent
│   ├── dockercomposeollama
│   ├── dockercomposerag
│   └── ...
├── services/
│   ├── ollama-agent/
│   │   ├── agent_local.py
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   ├── ollama-model/
│   │   ├── Dockerfile
│   │   └── entrypoint.sh
│   └── rag-embed/
│       ├── rag_local.py
│       ├── chroma_db/
│       ├── data/
│       ├── Dockerfile
│       └── requirements.txt
├── docker-compose.ollama-agent.dev.yml
├── docker-compose.rag-embed.dev.yml
├── docker-compose.yml
└── ...
```

> :point_right: Actual structure may vary.

---

## Prerequisites

The only required prerequisites are:

- Docker with resources adjusted as needed
- Ability to run the included shell scripts

The shell scripts orchestrate the Docker Compose framework, which...

1. Builds the required container images
2. Starts the model and system services
3. Initializes the local interactive AI environment

---

### Getting Started

Clone the Repository

```bash
git clone <repository-url>
cd demo-local-ai-system
```
---

## Running the LLM, RAG, or Agent Systems

These scripts will:

- Build Docker images
- Launch Docker Compose services
- Start model runtimes and supporting systems

> :toolbox: You can run a **development environment** mode with
> the `dockercomposerag` and `dockercomposeagent` scripts by
> supplying the `-d` option.  This will volume mount the source
> code so changes are reflected instantly instead of rebuilding
> the image.

### Running the Large Language Model

To run the Large Language Model (LLM) Model, run the
`dockercomposeollama` script...

```bash
./scripts/dockercomposeollama
```

This will start the LLM service and `docker exec`
you into the ollama server in it.

Use the `OLLAMA_LLM_MODEL` environment variable to specify
a different (Ollama) LLM model.

For example...

```bash
OLLAMA_LLM_MODEL=qwen3:8b ./scripts/dockercomposeollama
```

:notebook: Running Ollama and Qwen

- Select **Chat with a model** > More > **qwen3.59b** (or overridden model)
- Enter `/bye` to exit Qwen3 chat
- Type the `esc` key to exit Ollama

### Running the Retrieval-Augmented Generation (RAG) System

The RAG system includes...

- The Embed model
- The LLM model
- The RAG container with the
  [Chroma DB](https://www.trychroma.com/) and
  the RAG pipeline Python script

To Run the RAG system, run the `dockercomposerag` script...

```bash
./scripts/dockercomposerag
```

This will start the RAG system and `docker exec`s
you into the RAG container.

Use the `OLLAMA_LLM_MODEL` environment variable
to specify a different (Ollama) LLM model.

For example...

```bash
OLLAMA_EMBED_MODEL=nomic-embed-text ./scripts/dockercomposeagent -d
```

#### Running the RAG Pipeline Script

The RAG pipeline is manually operated using Python script
once inside the RAG container.

To run the RAG pipeline, run the `rag_local.py` script...

```bash
python3 rag_local.py
```

There is an included PDF in the `services/rag-embed/data`
directory that is processed by the `rag_local.py` script,
but you can add your own to that directory and specify it
with the `PDF_FILENAME` environment variable.

### Running the Agent System

The Agent system includes...

- The LLM model
- The Agent container with the agent Python script

To Run the Agent system, run the `dockercomposeagent` script...

```bash
./scripts/dockercomposeagent
```

This will start the Agent system and `docker exec`s you into the Agent container.

#### Running the Agent Script

The agent is manually operated using Python script
once inside the Agent container.

To run the agent, run the `rag_local.py` script...

```bash
python3 agent_local.py
```

---

## Technologies Used

- Docker
- Docker Compose
- Python
- Ollama
- Qwen models
- Retrieval-Augmented Generation (RAG)

### Python Packages

| What.                   | Why                                                      |
|-------------------------|----------------------------------------------------------|
| `langchain`             | Core LangChain framework for building LLM applications   |
| `langchain-community`   | Community-supported LangChain integrations and utilities |
| `langchain-core`        | Core abstractions and runtime components for LangChain   |
| `langchain-ollama`      | Integration for using Ollama models with LangChain       |
| `chromadb`              | Local vector database for storing document embeddings    |
| `sentence-transformers` | Alternative local embedding method                       |
| `pypdf`                 | PDF document loading                                     |
| `unstructured[pdf]`     | Alternative loader for complex PDF document parsing      |
| `tiktoken`              | LangChain-compatible token counter and tokenizer         |

---

## Notes

This repository is intended as a demonstration and experimentation environment for local AI systems and scalable AI orchestration patterns.

It is particularly useful for...

- Learning local AI deployment
- Exploring RAG architectures
- Testing agent workflows
- Experimenting with containerized AI infrastructure

And is designed to demonstrate...

- Local-first AI infrastructure
- Modular AI system design
- Service isolation using containers
- Scalable orchestration patterns
- Experimentation with multiple AI components
- Flexible integration of models and tooling

---

## Acknowledgements

This project is inspired by the freeCodeCamp tutorial:

[“How to Build Your Own Local AI: Create Free RAG and AI Agents with Qwen 3 and Ollama”](https://www.freecodecamp.org/news/build-a-local-ai/)
