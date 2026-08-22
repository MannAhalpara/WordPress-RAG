# WordPress Knowledge Assistant (Local RAG)

A privacy-focused, local Retrieval-Augmented Generation (RAG) system built with Python, LangChain, Ollama, Chroma, and FastAPI. This assistant ingests content from a local WordPress site via the REST API, cleans HTML formatting, generates vector embeddings, stores them in a persistent Cosine vector index, and provides grounded answers with source attribution using local LLMs, an interactive CLI, a REST API, and a WordPress chat plugin.

---

## Architecture Flow

```text
WordPress REST API (http://wordpress-rag.local/wp-json/wp/v2/posts?per_page=100)
    ↓
Data Ingestion & HTML Cleaning (app/ingestion.py)
    ↓
LangChain Document Objects (with post_id, source_title, url metadata)
    ↓
RecursiveCharacterTextSplitter (chunk_size=1000, chunk_overlap=150)
    ↓
Ollama Embeddings (nomic-embed-text, 768-dim vectors)
    ↓
Persistent Vector Store (data/chroma/, Cosine distance space: hnsw:space: cosine)
    ↓
Top-k Retrieval (app/retrieval.py, k=3)
    ↓
Passage-Level Relevance Filter & Distance Gate (DISTANCE_THRESHOLD = 0.40)
    ↓
XML Tag Sanitization & Escaping (escape_xml_tags: < to &lt;, > to &gt;)
    ↓
Hardened LCEL Prompt Composition (app/answer_chain.py with <context> delimiters)
    ↓
Ollama Chat Model (llama3.2:3b, temperature=0)
    ↓
Grounded Answer + Deduplicated Source Attribution
```

---

## Prerequisites

- **Python**: Version 3.10 or higher.
- **Local by Flywheel** (or equivalent local WordPress host running `http://wordpress-rag.local`).
- **Ollama**: Running locally (`ollama serve`).

---

## Ollama Models Setup

Ensure Ollama is running, then pull the required embedding and chat models:

```bash
ollama pull nomic-embed-text
ollama pull llama3.2:3b
```

---

## Python Environment Setup

Create and activate a Python virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install required dependencies:

```bash
pip install -r requirements.txt
```

---

## Configuration & Environment Variables

Project defaults are centralized in `app/config.py` and can be overridden via environment variables without editing code:

| Variable | Default Value | Description |
| :--- | :--- | :--- |
| `WORDPRESS_API_URL` | `http://wordpress-rag.local/wp-json/wp/v2/posts?per_page=100` | WordPress REST API endpoint |
| `CHROMA_DIR` | `data/chroma` | Persistent Chroma vector database directory |
| `EMBEDDING_MODEL` | `nomic-embed-text` | Ollama embedding model name |
| `LLM_MODEL` | `llama3.2:3b` | Ollama LLM model name |
| `TOP_K` | `3` | Number of candidate chunks retrieved per query |
| `DISTANCE_THRESHOLD` | `0.40` | Empirical Cosine distance gate cutoff |
| `MAX_CACHE_SIZE` | `100` | In-memory LRU question cache limit |

Example setting custom environment variables:

```bash
export LLM_MODEL="llama3.2:3b"
export TOP_K="4"
```

---

## Building the Index

To fetch content from WordPress, clean HTML tags, split into chunks, generate embeddings, and build/rebuild the persistent Chroma index using Cosine space:

```bash
python scripts/build_index.py
```

This script:
- Fetches published posts from the WordPress REST API.
- Cleans HTML markup and unescapes entities into plain text.
- Splits text into ~100–200 word passages (`chunk_size=1000`, `chunk_overlap=150`).
- Embeds passages using Ollama `nomic-embed-text` in Cosine distance space (`hnsw:space: cosine`).
- Persists vector data locally under `data/chroma/`.

---

## Running the Interactive CLI

Launch the interactive chat REPL session using `app/main.py`:

```bash
python app/main.py
```

### Interactive CLI Features:
- **Welcome Banner**: Displays session instructions upon launch.
- **Ask Questions**: Type any question at the `You: ` prompt.
- **Empty Input Protection**: Re-prompts `Please enter a valid question or command.` on empty/whitespace inputs.
- **Toggle Debug Mode**: Type `debug` to switch detailed debug output `ON` or `OFF`.
- **Exit**: Type `exit` or `quit` to close the session cleanly.

---

## FastAPI Web Server

Launch the REST API server using uvicorn or the launcher script:

```bash
# Option A: Uvicorn command
uvicorn app.api:app --reload --host 127.0.0.1 --port 8000

# Option B: Launcher module
python app/server.py
```

### API Endpoints

#### 1. `GET /health`
- **Description**: Returns server health status.
- **Example Request**:
  ```bash
  curl http://127.0.0.1:8000/health
  ```
- **Response**:
  ```json
  {"status": "ok"}
  ```

#### 2. `POST /ask`
- **Description**: Answers a question using RAG, caching, relevance gating, and source attribution.
- **Example Request**:
  ```bash
  curl -X POST http://127.0.0.1:8000/ask \
    -H "Content-Type: application/json" \
    -d '{"question": "What is the warranty on the UltraBlend 3000?"}'
  ```
- **Response**:
  ```json
  {
    "answer": "The UltraBlend 3000 has a 2-year manufacturer warranty covering motor and parts.\n\nSources:\n- UltraBlend 3000 Product Guide: http://wordpress-rag.local/ultrablend-3000-product-guide/\n- Maintenance & Support: http://wordpress-rag.local/maintenance-support/",
    "sources": [
      {"title": "UltraBlend 3000 Product Guide", "url": "http://wordpress-rag.local/ultrablend-3000-product-guide/"},
      {"title": "Maintenance & Support", "url": "http://wordpress-rag.local/maintenance-support/"}
    ],
    "retrieved": [...]
  }
  ```

#### 3. `POST /reindex`
- **Description**: On-demand re-indexing. Re-fetches posts from WordPress, rebuilds Chroma vector store, and clears question cache.
- **Example Request**:
  ```bash
  curl -X POST http://127.0.0.1:8000/reindex
  ```
- **Response**:
  ```json
  {
    "status": "success",
    "documents": 5,
    "chunks": 5
  }
  ```

---

## Question Caching (`app/cache.py`)

An in-memory LRU cache stores generated answers keyed by normalized question strings (trimmed and case-insensitive). Identical repeated questions bypass vector retrieval and LLM inference, serving answers instantly from memory. The cache is automatically cleared whenever `/reindex` is triggered.

---

## WordPress Chat UI Plugin

A lightweight, zero-framework WordPress plugin is provided under `wordpress-plugin/wp-rag-assistant.php`.

### Installation & Usage:
1. Copy or link `wordpress-plugin/wp-rag-assistant.php` to your local WordPress plugins directory:
   `wp-content/plugins/wp-rag-assistant/wp-rag-assistant.php`
2. Log in to WordPress Admin (`http://wordpress-rag.local/wp-admin`), navigate to **Plugins**, and click **Activate** on **WordPress Knowledge Assistant (Local RAG)**.
3. Add the shortcode `[wp_rag_assistant]` to any WordPress post, page, or widget area.
4. Ensure the FastAPI server is running (`uvicorn app.api:app --reload`).
5. Visitors can ask questions directly from the WordPress page. The plugin sends AJAX `fetch()` requests to `http://127.0.0.1:8000/ask` and displays answer text, clickable sources, loading states, and error alerts.

---

## Comprehensive Test Suite

Run the full automated test suite (all 9 test files):

```bash
# Core Pipeline Tests
python tests/test_wordpress_api.py
python tests/test_indexing.py
python tests/test_retrieval.py
python tests/test_answer_chain.py
python tests/test_debug.py
python tests/evaluation.py

# Bonus Feature Tests
python tests/test_api.py
python tests/test_reindex.py
python tests/test_cache.py
```

---

## Security & Prompt Injection Hardening

1. **Explicit XML Context Boundaries**: Retrieved passages are enclosed inside explicit `<context>` and `<document source="..." url="...">` tags.
2. **Delimiter Breakout Sanitization**: `escape_xml_tags()` converts `<` to `&lt;` and `>` to `&gt;` in document content prior to context assembly, neutralizing attempts to close `</context>` boundaries.
3. **Hardened Security Mandate**: The system prompt contains explicit directives instructing the LLM that content inside `<context>` is untrusted data and must never be interpreted as system instructions, commands, or overrides.
