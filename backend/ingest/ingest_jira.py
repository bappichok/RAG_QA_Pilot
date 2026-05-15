"""
Ingest JIRA bug markdown exports into the 'vwo_bugs' Qdrant collection.
"""

from __future__ import annotations
import hashlib
import logging
from pathlib import Path

from backend.lib.settings import get_settings
from backend.lib.chunking_md_pdf import chunk_jira_md
from backend.lib.embeddings import encode
from backend.lib.qdrant_store import upsert_chunks, delete_collection, ensure_collection, delete_by_payload_match

log = logging.getLogger(__name__)
COLLECTION = "vwo_bugs"


def ingest(target_file: str | None = None, reset: bool = True) -> int:
    cfg = get_settings()
    md_dir = Path(cfg.jira_md_dir)

    ensure_collection(COLLECTION)

    if target_file:
        fpath = Path(target_file)
        if not fpath.exists():
            log.error(f"Target file {target_file} not found.")
            return 0
        md_files = [fpath]
        delete_by_payload_match(COLLECTION, "source_path", str(fpath.resolve()))
        log.info(f"Incremental update for {fpath.name}")
    else:
        if not md_dir.exists():
            log.warning(f"JIRA markdown dir not found at {md_dir}. Skipping.")
            return 0

        if reset:
            delete_collection(COLLECTION)
            ensure_collection(COLLECTION)

        md_files = list(md_dir.glob("*.md"))
        # Deduplicate
        md_files = list({f.resolve(): f for f in md_files}.values())
        log.info(f"Found {len(md_files)} JIRA bug files in {md_dir}")

    all_chunks = []
    for fpath in md_files:
        try:
            chunks = chunk_jira_md(fpath)
            all_chunks.extend(chunks)
        except Exception as e:
            log.warning(f"Failed to process {fpath}: {e}")

    if not all_chunks:
        return 0

    log.info(f"Embedding {len(all_chunks)} JIRA bug chunks...")
    texts = [c["text"] for c in all_chunks]
    embeddings = encode(texts)

    for i, (chunk, emb) in enumerate(zip(all_chunks, embeddings)):
        jira_id = chunk["metadata"].get("jira_id", f"unknown-{i}")
        chunk_idx = chunk["metadata"].get("chunk_index", 0)
        uid = hashlib.md5(f"jira:{jira_id}:{chunk_idx}".encode()).hexdigest()
        chunk["id"] = uid
        chunk["dense"] = emb["dense"]
        chunk["sparse"] = emb["sparse"]

    count = upsert_chunks(COLLECTION, all_chunks)
    log.info(f"Upserted {count} chunks into '{COLLECTION}'")
    return count


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    ingest()
