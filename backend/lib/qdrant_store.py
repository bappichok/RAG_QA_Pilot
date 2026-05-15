"""
Qdrant collection manager — 5 collections with hybrid dense+sparse vectors.
Supports both local file-store and HTTP modes.
"""

from __future__ import annotations
from typing import Any

from qdrant_client import QdrantClient, models

from backend.lib.settings import get_settings

# ── Collection registry ──────────────────────────────
COLLECTIONS = [
    "selenium_code",
    "playwright_code",
    "vwo_testcases",
    "vwo_docs",
    "vwo_bugs",
]

DENSE_DIM = 1024  # bge-m3 output dimension

_client: QdrantClient | None = None


def get_client() -> QdrantClient:
    """Return a singleton Qdrant client."""
    global _client
    if _client is None:
        cfg = get_settings()
        if cfg.qdrant_url:
            _client = QdrantClient(
                url=cfg.qdrant_url,
                api_key=cfg.qdrant_api_key,
            )
        else:
            _client = QdrantClient(path=cfg.qdrant_path)
    return _client


def ensure_collection(name: str) -> None:
    """Create a collection if it doesn't already exist."""
    client = get_client()
    existing = [c.name for c in client.get_collections().collections]
    if name in existing:
        return

    client.create_collection(
        collection_name=name,
        vectors_config={
            "dense": models.VectorParams(
                size=DENSE_DIM,
                distance=models.Distance.COSINE,
            ),
        },
        sparse_vectors_config={
            "sparse": models.SparseVectorParams(
                index=models.SparseIndexParams(on_disk=False),
            ),
        },
    )


def ensure_all_collections() -> None:
    """Ensure all 5 collections exist."""
    for name in COLLECTIONS:
        ensure_collection(name)


def upsert_chunks(
    collection: str,
    chunks: list[dict],
    batch_size: int = 64,
) -> int:
    """
    Upsert chunks into a collection.

    Each chunk dict must have:
        - id: str | int
        - text: str
        - dense: list[float]
        - sparse: SparseVector
        - metadata: dict
    Returns number of points upserted.
    """
    client = get_client()
    ensure_collection(collection)

    total = 0
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i : i + batch_size]
        points = []
        for chunk in batch:
            point = models.PointStruct(
                id=chunk["id"] if isinstance(chunk["id"], int) else abs(hash(chunk["id"])) % (2**63),
                vector={
                    "dense": chunk["dense"],
                    "sparse": chunk["sparse"],
                },
                payload={
                    "text": chunk["text"],
                    **chunk.get("metadata", {}),
                },
            )
            points.append(point)

        client.upsert(collection_name=collection, points=points)
        total += len(points)

    return total


def hybrid_search(
    collection: str,
    dense_vec: list[float],
    sparse_vec: models.SparseVector,
    limit: int = 12,
    filters: models.Filter | None = None,
) -> list[dict]:
    """
    Hybrid search using Qdrant's query API with RRF fusion.
    Returns list of dicts with 'text', 'score', and all payload fields.
    """
    client = get_client()

    prefetch = [
        models.Prefetch(
            query=dense_vec,
            using="dense",
            limit=limit,
            filter=filters,
        ),
        models.Prefetch(
            query=sparse_vec,
            using="sparse",
            limit=limit,
            filter=filters,
        ),
    ]

    results = client.query_points(
        collection_name=collection,
        prefetch=prefetch,
        query=models.FusionQuery(fusion=models.Fusion.RRF),
        limit=limit,
        with_payload=True,
    )

    docs = []
    for point in results.points:
        doc = {
            "id": point.id,
            "score": point.score,
            "text": point.payload.get("text", ""),
            "collection": collection,
            **{k: v for k, v in point.payload.items() if k != "text"},
        }
        docs.append(doc)

    return docs


def get_collection_counts() -> dict[str, int]:
    """Return document counts for all collections."""
    client = get_client()
    counts = {}
    existing = [c.name for c in client.get_collections().collections]
    for name in COLLECTIONS:
        if name in existing:
            info = client.get_collection(name)
            counts[name] = info.points_count or 0
        else:
            counts[name] = 0
    return counts


def delete_collection(name: str) -> None:
    """Delete a collection if it exists."""
    client = get_client()
    existing = [c.name for c in client.get_collections().collections]
    if name in existing:
        client.delete_collection(name)


def delete_by_payload_match(collection: str, key: str, value: str) -> None:
    """
    Delete all points in a collection where the payload's key matches value.
    Used for incremental ingestion.
    """
    client = get_client()
    ensure_collection(collection)
    
    # Qdrant delete using Filter
    client.delete(
        collection_name=collection,
        points_selector=models.FilterSelector(
            filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key=key,
                        match=models.MatchValue(value=value)
                    )
                ]
            )
        )
    )
