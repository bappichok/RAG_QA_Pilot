"""
Ingest VWO product PDFs into the 'vwo_docs' Qdrant collection.
Skips empty pages and writes a skip report.
"""

from __future__ import annotations
import hashlib
import logging
from pathlib import Path

from backend.lib.settings import get_settings
from backend.lib.chunking_md_pdf import chunk_pdf, write_skip_report
from backend.lib.embeddings import encode
from backend.lib.qdrant_store import upsert_chunks, delete_collection, ensure_collection, delete_by_payload_match

log = logging.getLogger(__name__)
COLLECTION = "vwo_docs"


def ingest(target_file: str | None = None, reset: bool = True) -> int:
    cfg = get_settings()
    pdf_dir = Path(cfg.pdfs_dir)

    if not pdf_dir.exists():
        log.warning(f"PDF directory not found at {pdf_dir}. Skipping.")
        return 0

    ensure_collection(COLLECTION)

    if target_file:
        # Incremental update for a specific file
        fpath = Path(target_file)
        if not fpath.exists():
            log.error(f"Target file {target_file} not found.")
            return 0
        pdf_files = [fpath]
        delete_by_payload_match(COLLECTION, "source_path", str(fpath.resolve()))
        log.info(f"Incremental update for {fpath.name}")
    else:
        if reset:
            delete_collection(COLLECTION)
            ensure_collection(COLLECTION)
        pdf_files = list(pdf_dir.glob("*.pdf"))
        log.info(f"Found {len(pdf_files)} PDF files in {pdf_dir}")

    all_chunks = []
    all_skipped = []

    for fpath in pdf_files:
        try:
            chunks, skipped = chunk_pdf(fpath, chunk_size=cfg.chunk_size, overlap=cfg.chunk_overlap)
            all_chunks.extend(chunks)
            all_skipped.extend(skipped)
            log.info(f"  {fpath.name}: {len(chunks)} chunks, {len(skipped)} skipped pages")
        except Exception as e:
            log.warning(f"Failed to process {fpath}: {e}")

    # Write skip report
    skip_path = Path(cfg.pdfs_dir).parent / "_skip_report.json"
    write_skip_report(all_skipped, skip_path)

    if not all_chunks:
        return 0

    log.info(f"Embedding {len(all_chunks)} PDF chunks...")
    texts = [c["text"] for c in all_chunks]
    embeddings = encode(texts)

    for i, (chunk, emb) in enumerate(zip(all_chunks, embeddings)):
        uid = hashlib.md5(f"pdf:{chunk['metadata']['source_path']}:{chunk['metadata']['page']}:{i}".encode()).hexdigest()
        chunk["id"] = uid
        chunk["dense"] = emb["dense"]
        chunk["sparse"] = emb["sparse"]

    count = upsert_chunks(COLLECTION, all_chunks)
    log.info(f"Upserted {count} chunks into '{COLLECTION}'")
    return count


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    ingest()
