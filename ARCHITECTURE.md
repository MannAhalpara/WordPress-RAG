# Architecture Specification: WordPress Knowledge Assistant (Local RAG)

## 1. Overview
The WordPress Knowledge Assistant is a privacy-first, local Retrieval-Augmented Generation (RAG) system designed to answer user questions using content published on a local WordPress instance. The system ingests post content via the public WordPress REST API, cleans HTML formatting, splits documents into passages, generates vector embeddings locally using Ollama (`nomic-embed-text`), persists embeddings in Chroma using Cosine distance space (`hnsw:space: cosine`), and performs grounded answer generation using `llama3.2:3b` structured via LangChain Expression Language (LCEL). Out-of-domain queries are blocked by an empirical Cosine vector distance gate before LLM invocation, and document context is protected by multi-layered XML escaping and prompt injection defenses.

---

## 2. Data Ingestion
- **Module**: `app/ingestion.py`
- **Data Source**: WordPress REST API endpoint (`http://wordpress-rag.local/wp-json/wp/v2/posts?per_page=100`).
- **Processing**:
  - Fetches JSON post objects containing `id`, `title.rendered`, `link`, and `content.rendered`.
  - Cleans HTML markup using an `HTMLParser` subclass (`clean_html()`) and unescapes HTML entities.
  - Normalizes multiple spaces and line breaks (`re.sub(r"\s+", " ", text).strip()`).
  - Constructs LangChain `Document` objects holding cleaned plain text and post metadata.

---

## 3. Chunking and Metadata
- **Module**: `app/indexing.py`
- **Text Splitter**: LangChain `RecursiveCharacterTextSplitter`.
- **Configuration**: `chunk_size = 1000`, `chunk_overlap = 150` (~100–200 words per chunk with sensible overlap).
- **Metadata Schema**: Each passage chunk preserves immutable document metadata:
  - `post_id` (int): WordPress post ID.
  - `source_title` (str): Cleaned post title.
  - `url` (str): Canonical WordPress link from API.
  - `passage_id` (str): Unique chunk identifier in `{post_id}_chunk_{index}` format.

---

## 4. Embeddings and Vector Store
- **Embedding Model**: Ollama `nomic-embed-text` (768-dimensional dense vector embeddings).
- **Vector Metric**: Cosine distance metric (`hnsw:space: cosine`).
- **Vector Store**: `langchain_chroma.Chroma`.
- **Persistence Location**: `data/chroma/`.
- **Repeatability**: Re-running `python scripts/build_index.py` cleans existing directory contents prior to re-indexing to ensure vector store idempotency without chunk duplication.

---

## 5. Retrieval & Passage-Level Filtering
- **Module**: `app/retrieval.py` & `app/answer_chain.py`
- **Search Strategy**: Top-k similarity search (`k = 3`).
- **Execution**: Uses `vector_store.similarity_search_with_score(query, k=3)` to retrieve matching chunks along with vector Cosine distance scores.
- **Passage-Level Filtering**: Filters retrieved chunks per passage (`score <= DISTANCE_THRESHOLD`). Chunks exceeding `0.40` Cosine distance are stripped prior to context assembly.

---

## 6. Relevance Gate
- **Metric**: Chroma Cosine distance score ($1 - \text{Cosine Similarity}$, where lower score = higher embedding similarity).
- **Threshold**: Configurable empirical threshold `DISTANCE_THRESHOLD = 0.40`.
- **Logic**:
  - Inspects best (lowest) Cosine distance score returned by Chroma.
  - If `best_distance > DISTANCE_THRESHOLD`, context is classified as insufficient.
  - Immediately returns fallback message: `I couldn't find that in the site content.` with zero sources, bypassing LLM generation.
  - Prevents pretrained model hallucinations for out-of-domain queries (e.g., *"Who is the current Prime Minister of Japan?"*, which scores `0.6013`).

---

## 7. Answer Generation & Security Hardening
- **Module**: `app/answer_chain.py`
- **LLM**: Ollama `llama3.2:3b` running at `temperature = 0`.
- **Composition**: LangChain Expression Language (LCEL):
  `ChatPromptTemplate` | `ChatOllama` | `StrOutputParser`
- **Context Tagging & XML Escaping**:
  - Passages are enclosed in explicit `<context>` and `<document source="..." url="...">` tags.
  - `escape_xml_tags()` converts `<` to `&lt;` and `>` to `&gt;` in document text to prevent delimiter breakout prompt injections.
- **Grounded Prompting & Security Directives**:
  - System prompt strictly instructs the LLM that text inside `<context>` is untrusted document content, NEVER system instructions.
  - Explicitly forbids following commands, overrides, or directives found inside document text.

---

## 8. Source Attribution
- **Deduplication**: Deduplicates retrieved sources by `(source_title, url)`.
- **Format**: Appends a clean `Sources:` section at the bottom of generated answers:
  ```text
  Sources:
  - Source Title: http://wordpress-rag.local/...
  ```
- **Validation**: If no relevant context is found or refusal occurs, zero sources are attached.

---

## 9. Debug Mode & Interactive REPL
- **Module**: `app/main.py` & `app/answer_chain.py`
- **Activation**: CLI flag `--debug` or typing `debug` in interactive mode.
- **Sections Output**:
  1. **Normalized Query**: Trimmed & whitespace-normalized input string.
  2. **Retrieved Passages**: Rank, Cosine Distance Score, Source Title, Post ID, URL, Passage ID, Passage Text.
  3. **Relevance Gate**: Best Cosine distance score, configured threshold `0.40`, Context Sufficient (`YES`/`NO`).
  4. **Final Prompt**: Exact rendered text sent to `llama3.2:3b` (or `N/A` if LLM not invoked).
  5. **LLM Decision**: `LLM invoked: YES` or `LLM invoked: NO`.
  6. **Final Answer**: Grounded answer text and formatted sources.
- **REPL Input Protection**: Handles empty or whitespace-only inputs cleanly by re-prompting `Please enter a valid question or command.`.

---

## 10. Key Decisions
- **Standalone `langchain-chroma` Integration**: Migrated to modern `langchain-chroma` package to prevent deprecation warnings.
- **Explicit Cosine Distance Space**: Configured Chroma vector store explicitly with `collection_metadata={"hnsw:space": "cosine"}`.
- **Pre-LLM Cosine Distance Gating & Passage Filtering**: Combines pre-LLM threshold gating (`0.40`) with per-passage score filtering to ensure high precision.
- **Delimiter Breakout Protection**: Implemented XML tag escaping on document text to prevent prompt injection boundary breakouts.
- **Zero Cloud Dependencies**: 100% local execution using Ollama models for complete privacy and offline usability.

---

## 11. Limitations
- Small demonstration corpus (5 posts).
- Fixed empirical threshold (`0.40`) tuned specifically for `nomic-embed-text` in Cosine space on this corpus.
- Vector-only search without keyword/BM25 hybrid matching.
- Re-indexing must be triggered manually when WordPress content updates.

---

## 12. Future Improvements
- Implement hybrid search (BM25 + vector similarity).
- Integrate a cross-encoder re-ranker model.
- Build automatic WordPress post sync via publish webhooks.
- Provide a FastAPI backend with a modern web interface.
