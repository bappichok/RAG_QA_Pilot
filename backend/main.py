"""
FastAPI application — QA Copilot backend.
Endpoints:
  POST /api/chat      — SSE streaming chat with retrieval
  POST /api/ingest/*   — Trigger ingest for a specific source
  GET  /api/health     — Collection counts + status
"""

from __future__ import annotations
import json
import logging
import asyncio
import os
from typing import Any

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sse_starlette.sse import EventSourceResponse
from groq import Groq

from backend.lib.settings import get_settings
from backend.lib.qdrant_store import get_collection_counts, COLLECTIONS
from backend.lib.retriever import retrieve
from backend.lib.prompts import (
    ANSWER_SYSTEM,
    ANSWER_CONTEXT_TEMPLATE,
    format_context_block,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
log = logging.getLogger(__name__)

app = FastAPI(title="QA Copilot", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Request / Response Models ────────────────────────

class Message(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    query: str
    session_id: str = "default"
    history: list[Message] = []
    source_filter: list[str] | None = None


# ── Helper: build source card metadata ───────────────

def _build_source_card(doc: dict, idx: int) -> dict:
    """Build a citation source card from a retrieved doc."""
    collection = doc.get("collection", "unknown")
    card: dict[str, Any] = {
        "id": idx,
        "collection": collection,
        "score": round(doc.get("rerank_score", doc.get("score", 0)), 4),
    }

    if collection in ("selenium_code", "playwright_code"):
        card["type"] = "code"
        card["path"] = doc.get("path", "")
        card["start_line"] = doc.get("start_line", 0)
        card["end_line"] = doc.get("end_line", 0)
        card["symbol"] = doc.get("symbol", "")
        card["kind"] = doc.get("kind", "")
        card["snippet"] = doc.get("text", "")[:500]

    elif collection == "vwo_testcases":
        card["type"] = "testcase"
        card["tc_id"] = doc.get("tc_id", "")
        card["jira_id"] = doc.get("jira_id", "")
        card["summary"] = doc.get("summary", "")
        card["module"] = doc.get("module", "")
        card["priority"] = doc.get("priority", "")
        card["severity"] = doc.get("severity", "")
        card["snippet"] = doc.get("text", "")[:300]

    elif collection == "vwo_docs":
        card["type"] = "pdf"
        card["doc_title"] = doc.get("doc_title", "")
        card["page"] = doc.get("page", 0)
        card["section"] = doc.get("section", "")
        card["snippet"] = doc.get("text", "")[:300]

    elif collection == "vwo_bugs":
        card["type"] = "jira"
        card["jira_id"] = doc.get("jira_id", "")
        card["status"] = doc.get("status", "")
        card["priority"] = doc.get("priority", "")
        card["summary"] = doc.get("summary", "")
        card["snippet"] = doc.get("text", "")[:300]

    else:
        card["type"] = "unknown"
        card["snippet"] = doc.get("text", "")[:300]

    return card


def _source_label(doc: dict) -> str:
    """Create a short source label for the answer context."""
    coll = doc.get("collection", "")
    if coll in ("selenium_code", "playwright_code"):
        return f"{doc.get('path', 'unknown')}:{doc.get('start_line', '?')}-{doc.get('end_line', '?')}"
    elif coll == "vwo_testcases":
        return f"{doc.get('tc_id', '')} ({doc.get('jira_id', '')})"
    elif coll == "vwo_docs":
        return f"{doc.get('doc_title', '')} p.{doc.get('page', '?')}"
    elif coll == "vwo_bugs":
        return f"{doc.get('jira_id', '')} [{doc.get('status', '')}]"
    return "source"


# ── Chat Endpoint (SSE) ─────────────────────────────

@app.post("/api/chat")
async def chat(request: ChatRequest):
    """Stream a cited answer via SSE."""

    async def event_generator():
        cfg = get_settings()

        # 1. Retrieve relevant docs
        history_dicts = [m.model_dump() for m in request.history]
        rewritten, docs, routed_collections = retrieve(
            query=request.query,
            history=history_dicts,
            source_filter=request.source_filter,
        )

        # 2. Build context blocks
        context_blocks = []
        source_cards = []
        for i, doc in enumerate(docs, 1):
            label = _source_label(doc)
            context_blocks.append(format_context_block(i, label, doc["text"]))
            source_cards.append(_build_source_card(doc, i))

        # 3. Send sources event
        yield {
            "event": "sources",
            "data": json.dumps({
                "sources": source_cards,
                "collections": routed_collections,
                "rewritten_query": rewritten,
            }),
        }

        # 4. Stream answer from Groq
        if not docs:
            yield {"event": "token", "data": "I couldn't find relevant information in the knowledge base for your query. Please try rephrasing or selecting different source filters."}
            yield {"event": "done", "data": ""}
            return

        context_str = "\n\n".join(context_blocks)
        user_prompt = ANSWER_CONTEXT_TEMPLATE.format(
            context_blocks=context_str,
            query=rewritten,
        )

        client = Groq(api_key=cfg.groq_api_key)
        stream = client.chat.completions.create(
            model=cfg.groq_model,
            messages=[
                {"role": "system", "content": ANSWER_SYSTEM},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.3,
            max_tokens=2048,
            stream=True,
        )

        for chunk in stream:
            delta = chunk.choices[0].delta.content
            if delta:
                yield {"event": "token", "data": json.dumps(delta)}
            # Small yield to keep the event loop responsive
            await asyncio.sleep(0)

        yield {"event": "done", "data": ""}

    return EventSourceResponse(event_generator())


# ── Ingest Endpoint ──────────────────────────────────

@app.post("/api/ingest/{source}")
async def ingest_source(source: str, target_file: str | None = None):
    """Trigger ingest for a specific source or 'all'. target_file enables incremental ingestion."""
    valid_sources = ["selenium", "playwright", "testcases", "pdfs", "jira", "all"]
    if source not in valid_sources:
        return {"error": f"Invalid source. Choose from: {valid_sources}"}

    try:
        if source == "all":
            from backend.ingest.ingest_all import run_all
            results = run_all()
            return {"status": "ok", "results": results}
        elif source == "selenium":
            from backend.ingest.ingest_selenium import ingest
            count = ingest(target_file=target_file, reset=False if target_file else True)
        elif source == "playwright":
            from backend.ingest.ingest_playwright import ingest
            count = ingest(target_file=target_file, reset=False if target_file else True)
        elif source == "testcases":
            from backend.ingest.ingest_testcases import ingest
            count = ingest(reset=True)  # Always full reset for monolithic Excel
        elif source == "pdfs":
            from backend.ingest.ingest_pdfs import ingest
            count = ingest(target_file=target_file, reset=False if target_file else True)
        elif source == "jira":
            from backend.ingest.ingest_jira import ingest
            count = ingest(reset=True)  # Always full reset for Jira folder
        else:
            count = 0

        return {"status": "ok", "source": source, "chunks_ingested": count, "incremental": bool(target_file)}
    except Exception as e:
        log.error(f"Ingest failed for {source}: {e}")
        return {"error": str(e)}


# ── Upload Endpoint ──────────────────────────────────

@app.post("/api/upload/{collection}")
async def upload_document(collection: str, request: Request):
    """Upload a document and trigger ingestion. Uses raw body to avoid multipart dependencies."""
    filename = request.query_params.get("filename", "uploaded_file")
    
    valid_collections = {
        "selenium": "selenium",
        "playwright": "playwright", 
        "pdfs": "pdfs",
        "testcases": "csv",
        "jira": "md"
    }
    
    if collection not in valid_collections:
        return {"error": f"Invalid collection. Choose from: {list(valid_collections.keys())}"}
        
    target_name = valid_collections[collection]
    
    cfg = get_settings()
    
    # Determine filepath based on collection
    if collection == "selenium":
        target_dir = cfg.selenium_repo_dir
    elif collection == "playwright":
        target_dir = cfg.playwright_repo_dir
    elif collection == "pdfs":
        target_dir = cfg.pdfs_dir
    elif collection == "testcases":
        # Excel / CSV files
        target_dir = os.path.dirname(cfg.testcases_csv)
    elif collection == "jira":
        target_dir = cfg.jira_md_dir
    else:
        return {"error": "Invalid collection"}
        
    os.makedirs(target_dir, exist_ok=True)
    
    if collection in ["selenium", "playwright", "pdfs"]:
        filepath = os.path.join(target_dir, filename)
    else:
        # For CSV/MD files, overwrite the main target or save inside
        filepath = os.path.join(target_dir, filename)
        
    try:
        # Read raw body and save
        body = await request.body()
        if not body:
            return {"error": "Empty file payload"}
            
        with open(filepath, "wb") as f:
            f.write(body)
            
        # Trigger ingestion for this collection
        from backend.main import ingest_source
        result = await ingest_source(collection, target_file=filepath)
        
        return {"status": "ok", "filename": filename, "filepath": filepath, "ingest_result": result}
    except Exception as e:
        log.error(f"Upload failed: {e}")
        return {"error": str(e)}


# ── Health Endpoint ──────────────────────────────────

@app.get("/api/health")
async def health():
    """Return collection counts and status."""
    try:
        counts = get_collection_counts()
        return {
            "status": "healthy",
            "collections": counts,
            "total_chunks": sum(counts.values()),
        }
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}
