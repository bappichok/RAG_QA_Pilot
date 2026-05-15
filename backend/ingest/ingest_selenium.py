"""
Ingest Selenium Java source code into the 'selenium_code' Qdrant collection.
Walks data/selenium_repo/**/*.java, AST-chunks each file, embeds, and upserts.
"""

from __future__ import annotations
import hashlib
import logging
from pathlib import Path

from backend.lib.settings import get_settings
from backend.lib.chunking_code import chunk_java_file
from backend.lib.embeddings import encode
from backend.lib.qdrant_store import upsert_chunks, delete_collection, ensure_collection, delete_by_payload_match

log = logging.getLogger(__name__)
COLLECTION = "selenium_code"


def ingest(target_file: str | None = None, reset: bool = True) -> int:
    cfg = get_settings()
    repo_dir = Path(cfg.selenium_repo_dir)

    if not repo_dir.exists():
        log.warning(f"Selenium repo not found at {repo_dir}. Skipping.")
        return 0

    ensure_collection(COLLECTION)

    if target_file:
        fpath = Path(target_file)
        if not fpath.exists():
            log.error(f"Target file {target_file} not found.")
            return 0
        java_files = [fpath]
        rel_path = str(fpath.relative_to(repo_dir))
        delete_by_payload_match(COLLECTION, "path", rel_path)
        log.info(f"Incremental update for {rel_path}")
    else:
        if reset:
            delete_collection(COLLECTION)
            ensure_collection(COLLECTION)
        java_files = list(repo_dir.rglob("*.java"))
        log.info(f"Found {len(java_files)} Java files in {repo_dir}")

    all_chunks = []
    for fpath in java_files:
        try:
            file_chunks = chunk_java_file(fpath)
            rel_path = str(fpath.relative_to(repo_dir))
            for chunk in file_chunks:
                chunk["metadata"] = {
                    "repo": "selenium",
                    "path": rel_path,
                    "start_line": chunk.pop("start_line"),
                    "end_line": chunk.pop("end_line"),
                    "symbol": chunk.pop("symbol"),
                    "kind": chunk.pop("kind"),
                    "annotations": ",".join(chunk.pop("annotations", [])),
                }
                chunk.pop("path", None)
                all_chunks.append(chunk)
        except Exception as e:
            log.warning(f"Failed to chunk {fpath}: {e}")

    if not all_chunks:
        log.warning("No chunks extracted from Selenium repo.")
        return 0

    log.info(f"Embedding {len(all_chunks)} Selenium code chunks...")
    texts = [c["text"] for c in all_chunks]
    embeddings = encode(texts)

    for i, (chunk, emb) in enumerate(zip(all_chunks, embeddings)):
        uid = hashlib.md5(f"selenium:{chunk['metadata']['path']}:{chunk['metadata']['start_line']}".encode()).hexdigest()
        chunk["id"] = uid
        chunk["dense"] = emb["dense"]
        chunk["sparse"] = emb["sparse"]

    count = upsert_chunks(COLLECTION, all_chunks)
    log.info(f"Upserted {count} chunks into '{COLLECTION}'")
    return count


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    ingest()
