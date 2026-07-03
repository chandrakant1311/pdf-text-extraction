# pdf-text-extraction 🚀

![Output Dashboard](docs/output.png)

## Introduction

**pdf-text-extraction** is a fully local, AI-powered financial data extraction pipeline. It is designed to ingest massive company Annual Reports (PDFs), utilize local Large Language Models (LLMs) to precisely extract key financial metadata (such as Company Name, BSE/NSE links, Official Websites, and 'About Us' descriptions), and present them in a premium visual dashboard.

**Key Features:**
- **100% Local Processing:** No external API keys or cloud services required (No AWS credentials needed).
- **RAG Architecture:** Employs a Retrieval-Augmented Generation (RAG) approach using Chroma for vector storage.
- **FastAPI Backend:** Serves the extracted data through a high-performance REST API.
- **Modern Tooling:** Uses `uv` for lightning-fast Python dependency management and execution.

---

## Developer Guidelines

This section outlines the standards, setup procedures, and workflow for developers contributing to the project.

### 1. Prerequisites

Before setting up the project, ensure you have the following system dependencies installed.

#### **1. uv**
The project strictly uses `uv` for lightning-fast dependency management. Traditional tools like `pip` and `venv` are intentionally omitted.
- Please refer to the **[Official uv Installation Guide](https://docs.astral.sh/uv/getting-started/installation/)** for the most up-to-date instructions on macOS and Ubuntu.

#### **2. Docker**
Required for running the PostgreSQL database service locally.
- **macOS:** Install Docker Desktop via the **[Official Docker Desktop for Mac Guide](https://docs.docker.com/desktop/install/mac-install/)**. *(Remember to launch the Docker app once to start the background daemon!)*
- **Ubuntu:** Install Docker Engine via the **[Official Docker Engine for Ubuntu Guide](https://docs.docker.com/engine/install/ubuntu/)**.

#### **3. Ollama**
⚠️ **CRITICAL DEPENDENCY** ⚠️ You must install Ollama and have it running in the background for the local AI models (`nomic-embed-text` and `llama3`) to function.
- Please refer to the **[Official Ollama Download Page](https://ollama.com/download)** for the most up-to-date instructions on macOS and Linux. *(macOS users: Remember to launch the Ollama app once so it runs in your menu bar!)*

- **Hardware Requirements**: Llama 3 (8B) and vector processing require significant memory. We strongly recommend an Apple Silicon Mac (M1/M2/M3) or a machine with **at least 16GB of unified memory/RAM**. Running this on older 8GB machines may lead to severe slowdowns or crashes.

### 2. Local Environment Setup
1. **Clone the repository** and navigate to the root directory.
2. **Sync Dependencies**:
   ```bash
   uv sync
   ```
   *Note: Do not use `pip install`. The `uv.lock` file is the single source of truth for dependencies.*
3. **Start the Database**:
   ```bash
   docker compose up -d
   ```
4. **Pull Required AI Models**:
   ```bash
   ollama pull nomic-embed-text
   ollama pull llama3
   ```

### 3. Project Structure
- `src/main.py`: The entry point for the extraction pipeline.
- `src/extractor.py`: Contains the strict LLM prompts used to query `llama3`.
- `src/vector_store.py`: Manages document batching and embeddings via Chroma.
- `src/api.py`: The FastAPI backend serving the database results to the frontend.
- `public/`: The premium UI dashboard (Vanilla CSS, HTML, JS).
- `pyproject.toml` & `uv.lock`: Dependency and environment configuration.

### 4. Running the Application

**Data Extraction Pipeline:**
Place your PDF files in the `data/` directory (the script will automatically create this directory if it doesn't exist yet), and run the pipeline:
```bash
uv run python -m src.main
```
*(Note: If a PDF was already successfully processed, the script will intelligently skip it. To re-process PDFs, delete the database or the rows in the `processed_files` table).*

> [!TIP]
> **Processing Time:** Extracting data from massive Annual Reports (300+ pages) can take several minutes per file depending on your hardware. If you think the script is "frozen", it's likely just processing a huge document! We recommend testing the pipeline with a small 2-3 page PDF first to verify your Ollama setup.

**Web Dashboard:**
Start the FastAPI server:
```bash
uv run uvicorn src.api:app --reload --port 8000
```
Open your browser and navigate to 👉 **http://localhost:8000** to view your extracted data.

### 5. Docker Deployment
The project includes a Dockerfile that natively uses `uv`. To build and run the containerized application:
```bash
docker build -t pdf-text-extraction .
```
If you are running the app inside Docker on a Mac, you must override `localhost` to `host.docker.internal` so the container can reach your host's PostgreSQL and Ollama instances:
```bash
docker run --rm \
  -e DATABASE_URL="postgresql+psycopg2://demo:demo_secret@host.docker.internal:5433/demo" \
  -e OLLAMA_BASE_URL="http://host.docker.internal:11434" \
  pdf-text-extraction
```
*Note: The Docker container is completely self-contained and avoids system-wide pip installations by utilizing `uv run`.*

### 6. Code Guidelines
- **Formatting**: Maintain clean and readable code. Use modern Python typing features.
- **Dependencies**: To add new dependencies, use `uv add <package_name>`. Do not manually edit `pyproject.toml` dependencies or create `requirements.txt`.
- **Commits**: Ensure `uv.lock` is committed alongside `pyproject.toml` whenever dependencies change.
