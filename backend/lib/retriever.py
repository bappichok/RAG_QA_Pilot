"""
Full retrieval pipeline:
  query rewrite → route → multi-collection hybrid search → rerank → top-k
"""

from __future__ import annotations
import logging
from typing import Any

from groq import Groq

from backend.lib.settings import get_settings
from backend.lib.prompts import QUERY_REWRITE_SYSTEM
from backend.lib.router import route_query
from backend.lib.embeddings import encode_query
from backend.lib.qdrant_store import hybrid_search
from backend.lib.reranker import rerank

log = logging.getLogger(__name__)


def rewrite_query(query: str, history: list[dict]) -> str:
    """Condense multi-turn history into a standalone search query."""
    cfg = get_settings()

    if not history:
        return query

    # Build condensed history (last N turns)
    turns = history[-(cfg.history_turns * 2):]
    history_text = "\n".join(
        f"{'User' if m['role'] == 'user' else 'Assistant'}: {m['content'][:200]}"
        for m in turns
    )

    client = Groq(api_key=cfg.groq_api_key)
    try:
        resp = client.chat.completions.create(
            model=cfg.groq_model,
            messages=[
                {"role": "system", "content": QUERY_REWRITE_SYSTEM},
                {"role": "user", "content": f"History:\n{history_text}\n\nLatest message: {query}"},
            ],
            temperature=0,
            max_tokens=150,
        )
        rewritten = resp.choices[0].message.content.strip()
        log.info(f"Query rewritten: '{query}' → '{rewritten}'")
        return rewritten
    except Exception as e:
        log.warning(f"Query rewrite failed: {e}. Using original query.")
        return query


def retrieve(
    query: str,
    history: list[dict] | None = None,
    source_filter: list[str] | None = None,
) -> tuple[str, list[dict], list[str]]:
    """
    Full retrieval pipeline.

    Returns:
        (rewritten_query, top_k_docs, routed_collections)

    Each doc in top_k_docs has: text, score, rerank_score, collection, + source metadata.
    """
    cfg = get_settings()
    history = history or []

    # Step 1: Rewrite query for multi-turn context
    rewritten = rewrite_query(query, history)

    # Step 2: Route to collections (or use user override)
    if source_filter:
        collections = source_filter
        log.info(f"Using user-specified collections: {collections}")
    else:
        collections = route_query(rewritten)
        log.info(f"Router selected collections: {collections}")

    # Step 3: Embed the query
    query_emb = encode_query(rewritten)

    # Step 4: Parallel hybrid search across selected collections
    all_docs: list[dict] = []
    for coll_name in collections:
        try:
            docs = hybrid_search(
                collection=coll_name,
                dense_vec=query_emb["dense"],
                sparse_vec=query_emb["sparse"],
                limit=cfg.top_k_per_collection,
            )
            all_docs.extend(docs)
            log.info(f"  {coll_name}: {len(docs)} results")
        except Exception as e:
            log.warning(f"  {coll_name}: search failed: {e}")

    if not all_docs:
        return rewritten, [], collections

    # Step 5: Rerank merged results → top-k
    top_docs = rerank(rewritten, all_docs, top_k=cfg.rerank_top_k)
    log.info(f"Reranked {len(all_docs)} docs → top {len(top_docs)}")

    return rewritten, top_docs, collections
