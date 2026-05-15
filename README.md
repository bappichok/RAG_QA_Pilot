# Chapter 09 — QA Copilot (Capstone Project)

> AI-powered QA assistant grounded in **5 heterogeneous QA artifacts** — test code, test cases, product docs, and JIRA bugs. Ask natural-language questions, get cited answers.

## Architecture

```mermaid
graph LR
    subgraph Frontend
        UI["React + Vite + Tailwind"]
    end
    subgraph Backend
        API["FastAPI SSE"]
        QR["Query Rewriter"]
        RT["Intent Router"]
        RET["Hybrid Retriever"]
        RR["Cross-Encoder Reranker"]
    end
    subgraph Qdrant
        C1["selenium_code"]
        C2["playwright_code"]
        C3["vwo_testcases"]
        C4["vwo_docs"]
        C5["vwo_bugs"]
    end
    UI -->|SSE| API --> QR --> RT --> RET --> RR
    RET --> C1 & C2 & C3 & C4 & C5
```

### Query Flow

```
User query + chat history
  → Query Rewriter (Groq) — condenses follow-ups to standalone query
  → Intent Router (Groq) — picks 1–2 collections
  → Hybrid Search (dense + sparse via bge-m3, RRF fusion)
  → Cross-Encoder Rerank (bge-reranker-v2-m3) → top-4
  → Answer Generator (Groq stream) with inline [n] citations
  → SSE → React frontend with expandable source cards
```

## Key Features

- **UI Document Upload**: Upload PDFs, Excel test cases, JIRA bugs, or source code directly from the React UI sidebar.
- **Incremental Vector Ingestion**: Uploading a single file surgical updates *only* that file's chunks in the Qdrant database instead of wiping the whole collection. This makes updates instantaneous.
- **Clear Chat**: Clear chat history instantly using the trash bin icon to reset the session context.
- **Automated Scheduler**: A background python scheduler script (`scheduler_job.py`) syncs the vector DB with disk files automatically on a regular interval.
- **Hybrid RRF Search**: Combines Dense (Semantic) and Sparse (Keyword) matching using BGE-M3 for state-of-the-art retrieval.

## Tech Stack

| Component | Technology |
|-----------|-----------|
| LLM | Groq `openai/gpt-oss-120b` (131K context) |
| Embeddings | BAAI/bge-m3 (dense 1024d + sparse) |
| Reranker | BAAI/bge-reranker-v2-m3 |
| Vector DB | Qdrant (local file-store, 5 collections) |
| Backend | FastAPI + SSE |
| Frontend | React 18 + Vite + TypeScript + Tailwind |
| Code Parsing | tree-sitter (Java + TypeScript) |

## Quick Start

### 1. Clone source repos
```bash
cd qa-copilot
git clone https://github.com/PramodDutta/ATB8xSeleniumAdvanceFramework data/selenium_repo
git clone https://github.com/PramodDutta/Advance-Playwright-Framework data/playwright_repo
```

### 2. Backend setup
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r backend/requirements.txt
cp .env.example .env   # ← fill in GROQ_API_KEY
```

### 3. Ingest all sources
```bash
python -m backend.ingest.ingest_all
```

### 4. Start backend
```bash
uvicorn backend.main:app --reload --port 8000
```

### 5. Start frontend
```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173** 🚀

## Collections

| Collection | Source | Chunk Strategy | Key Metadata |
|-----------|--------|---------------|-------------|
| `selenium_code` | `data/selenium_repo/**/*.java` | tree-sitter Java (method/class) | repo, path, lines, symbol, kind, annotations |
| `playwright_code` | `data/playwright_repo/**/*.{ts,js}` | tree-sitter TypeScript (function/test) | repo, path, lines, symbol, kind, test_title |
| `vwo_testcases` | `data/csv/testcases_vwo_100.csv` | Row-aware (1 chunk per TC) | tc_id, jira_id, module, priority, severity, labels |
| `vwo_docs` | `data/pdf/*.pdf` | PyMuPDF + header-aware splitter | doc_title, page, section |
| `vwo_bugs` | `data/md/Bug_VWO_*.md` | Frontmatter → metadata, body → chunk | jira_id, status, priority, reporter, assignee |

## API Endpoints

| Method | Endpoint | Description |
|--------|---------|-------------|
| POST | `/api/chat` | SSE streaming chat (query + history → cited answer) |
| POST | `/api/ingest/{source}` | Trigger ingest: selenium, playwright, testcases, pdfs, jira, all. (Accepts optional `?target_file=` query param for incremental ingest) |
| POST | `/api/upload/{collection}` | Accepts raw binary file uploads from the UI and immediately triggers incremental ingestion |
| GET | `/api/health` | Collection counts + system status |

## Smoke Test Questions

1. **Selenium**: *"Show the BasePage waitForElement implementation"*
2. **Playwright**: *"How is the login fixture set up?"*
3. **Test Cases**: *"List all P0 Blocker test cases for Admin"*
4. **Docs**: *"What does the PRD say about login auth flow?"*
5. **JIRA Bugs**: *"Show open bugs related to login failures"*

## Troubleshooting

- **Qdrant file-store can't run two processes**: Stop ingest before starting the server, or switch to HTTP mode (`QDRANT_URL=http://localhost:6333`)
- **bge-m3 first load**: Downloads ~2GB model weights on first run
- **tree-sitter wheel errors**: Ensure you have a C compiler; on macOS run `xcode-select --install`
- **GROQ_API_KEY**: Get one at https://console.groq.com
