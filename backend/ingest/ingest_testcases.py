"""
Ingest VWO test cases from CSV into the 'vwo_testcases' Qdrant collection.
"""

from __future__ import annotations
import hashlib
import logging

from backend.lib.settings import get_settings
from backend.lib.chunking_text import chunk_testcases_csv
from backend.lib.embeddings import encode
from backend.lib.qdrant_store import upsert_chunks, delete_collection, ensure_collection, delete_by_payload_match

log = logging.getLogger(__name__)
COLLECTION = "vwo_testcases"


def ingest(target_file: str | None = None, reset: bool = True) -> int:
    cfg = get_settings()

    ensure_collection(COLLECTION)

    if target_file:
        fpath = Path(target_file)
        if not fpath.exists():
            log.error(f"Target file {target_file} not found.")
            return 0
        csv_files = [fpath]
        delete_by_payload_match(COLLECTION, "source_path", str(fpath.resolve()))
        log.info(f"Incremental update for {fpath.name}")
    else:
        if reset:
            delete_collection(COLLECTION)
            ensure_collection(COLLECTION)

        csv_dir = Path(cfg.csv_dir)
        csv_files = list(csv_dir.glob("*.csv"))
    
    chunks = []
    for fpath in csv_files:
        try:
            file_chunks = chunk_testcases_csv(fpath)
            chunks.extend(file_chunks)
            log.info(f"Parsed {len(file_chunks)} test cases from {fpath.name}")
        except Exception as e:
            log.warning(f"Failed to process {fpath}: {e}")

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
