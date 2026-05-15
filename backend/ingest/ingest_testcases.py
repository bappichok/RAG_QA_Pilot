"""
Ingest VWO test cases from CSV into the 'vwo_testcases' Qdrant collection.
"""

from __future__ import annotations
import hashlib
import logging

from backend.lib.settings import get_settings
from backend.lib.chunking_text import chunk_testcases_csv
from backend.lib.embeddings import encode
from backend.lib.qdrant_store import upsert_chunks, delete_collection, ensure_collection

log = logging.getLogger(__name__)
COLLECTION = "vwo_testcases"


def ingest(reset: bool = True) -> int:
    cfg = get_settings()

    if reset:
        delete_collection(COLLECTION)
    ensure_collection(COLLECTION)

    chunks = chunk_testcases_csv(cfg.testcases_csv)
    log.info(f"Parsed {len(chunks)} test cases from {cfg.testcases_csv}")

    if not chunks:
        return 0

    log.info(f"Embedding {len(chunks)} test case chunks...")
    texts = [c["text"] for c in chunks]
    embeddings = encode(texts)

    for chunk, emb in zip(chunks, embeddings):
        tc_id = chunk["metadata"].get("tc_id", "")
        uid = hashlib.md5(f"tc:{tc_id}".encode()).hexdigest()
        chunk["id"] = uid
        chunk["dense"] = emb["dense"]
        chunk["sparse"] = emb["sparse"]

    count = upsert_chunks(COLLECTION, chunks)
    log.info(f"Upserted {count} chunks into '{COLLECTION}'")
    return count


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    ingest()
