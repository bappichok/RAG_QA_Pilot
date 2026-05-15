# CLAUDE.md — QA Copilot (Chapter 09)

## Run Commands

```bash
# Backend setup
pip install -r backend/requirements.txt

# Ingest all sources (must be run before serving)
python -m backend.ingest.ingest_all

# Ingest individual sources
python -m backend.ingest.ingest_selenium
python -m backend.ingest.ingest_playwright
python -m backend.ingest.ingest_testcases
python -m backend.ingest.ingest_pdfs
python -m backend.ingest.ingest_jira

# Start backend
uvicorn backend.main:app --reload --port 8000

# Frontend
cd frontend && npm install && npm run dev
```

## Architecture

5-collection Qdrant store with LLM intent router, hybrid dense+sparse retrieval (bge-m3), cross-encoder reranking (bge-reranker-v2-m3), and Groq streaming answers via FastAPI SSE → React frontend.

- **Router decisions**: `backend/lib/router.py` — Groq classifies query → 1-2 collection names
- **Retrieval pipeline**: `backend/lib/retriever.py` — rewrite → route → search → rerank → top-4
- **SSE streaming**: `backend/main.py` → `/api/chat` POST endpoint

### Adding a 6th Source (3 steps)

1. Create `backend/ingest/ingest_<name>.py` following the pattern in existing ingest scripts
2. Add collection name to `COLLECTIONS` list in `backend/lib/qdrant_store.py`
3. Add the new collection description to the router prompt taxonomy in `backend/lib/prompts.py`

## Key Data Shapes

### Chunk payload per collection

| Collection | Required fields |
|-----------|----------------|
| selenium_code | text, repo, path, start_line, end_line, symbol, kind, annotations |
| playwright_code | text, repo, path, start_line, end_line, symbol, kind, test_title |
| vwo_testcases | text, tc_id, jira_id, module, priority, severity, labels, test_type, owner, sprint, status |
| vwo_docs | text, doc_title, page, section, source_path |
| vwo_bugs | text, jira_id, status, priority, reporter, assignee, labels, created, updated, summary |

### SSE Event Protocol

```
event: sources
data: {"sources": [...], "collections": [...], "rewritten_query": "..."}

event: token
data: <partial markdown text>

event: done
data:
```

## Common Pitfalls

- **Qdrant file-store single process**: Cannot run ingest and server simultaneously in file-store mode. Stop one before starting the other, or use HTTP mode (`QDRANT_URL`).
- **bge-m3 first load**: ~2GB download on first `encode()` call. Be patient.
- **tree-sitter wheels**: Need C compiler. macOS: `xcode-select --install`.
- **Empty PDFs**: PyMuPDF skips pages with <50 chars. Check `data/_skip_report.json`.

## Reused Patterns

Ported from `Chapter_08_RAG/Advance_RAG_EXPLAIN/lib/`:
- `embeddings.py` — bge-m3 dual-vector encoding pattern
- `chunking.py` — row-aware test case assembly pattern
- `ingest.py` — Qdrant collection bootstrap and upsert pattern
- `app.py` — Groq client init and system prompt structure
