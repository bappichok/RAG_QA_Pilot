"""
Chunking for PDFs (via PyMuPDF) and Markdown JIRA bug exports.
- PDF: page text → header-aware splitter (~800 chars, 120 overlap)
- Markdown: parse YAML-like header block → metadata; body → chunk(s)
"""

from __future__ import annotations
import json
import logging
import re
from pathlib import Path

log = logging.getLogger(__name__)


# ── PDF chunking ───────────────────────────────────────

def chunk_pdf(filepath: str | Path, chunk_size: int = 800, overlap: int = 120, min_chars: int = 50) -> tuple[list[dict], list[dict]]:
    """
    Extract text from PDF pages and split into overlapping chunks.

    Returns:
        (chunks, skipped_pages)
    """
    import fitz  # PyMuPDF

    filepath = Path(filepath)
    doc = fitz.open(str(filepath))
    doc_title = filepath.stem.replace("_", " ")

    chunks = []
    skipped = []

    for page_num in range(len(doc)):
        page = doc[page_num]
        text = page.get_text("text").strip()

        if len(text) < min_chars:
            skipped.append({
                "file": str(filepath),
                "page": page_num + 1,
                "chars": len(text),
                "reason": "below_min_chars",
            })
            continue

        # Split by sections (headers) if present
        sections = _split_by_headers(text)

        for section_title, section_text in sections:
            # Further split long sections into overlapping chunks
            for chunk_text in _split_overlap(section_text, chunk_size, overlap):
                chunks.append({
                    "text": chunk_text,
                    "metadata": {
                        "doc_title": doc_title,
                        "page": page_num + 1,
                        "section": section_title,
                        "source_path": str(filepath),
                    },
                })

    doc.close()
    return chunks, skipped


def _split_by_headers(text: str) -> list[tuple[str, str]]:
    """Split text into (header, body) sections based on numbered headings or markdown-style headers."""
    # Match lines like "1. Overview", "3.2 Login Flow", "## Section"
    pattern = r"^(?:\d+\.[\d.]*\s+.+|#{1,4}\s+.+)$"
    lines = text.split("\n")
    sections = []
    current_header = "General"
    current_lines = []

    for line in lines:
        if re.match(pattern, line.strip()):
            if current_lines:
                sections.append((current_header, "\n".join(current_lines)))
            current_header = line.strip()
            current_lines = []
        else:
            current_lines.append(line)

    if current_lines:
        sections.append((current_header, "\n".join(current_lines)))

    return sections if sections else [("General", text)]


def _split_overlap(text: str, chunk_size: int, overlap: int) -> list[str]:
    """Split text into overlapping chunks."""
    if len(text) <= chunk_size:
        return [text]

    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]

        # Try to break at paragraph or sentence boundary
        if end < len(text):
            last_para = chunk.rfind("\n\n")
            if last_para > chunk_size * 0.5:
                end = start + last_para
                chunk = text[start:end]
            else:
                last_period = chunk.rfind(". ")
                if last_period > chunk_size * 0.3:
                    end = start + last_period + 1
                    chunk = text[start:end]

        chunks.append(chunk.strip())
        start = end - overlap

    return [c for c in chunks if c]


# ── Markdown JIRA bug chunking ─────────────────────────

def chunk_jira_md(filepath: str | Path, max_body: int = 1500) -> list[dict]:
    """
    Parse a JIRA bug markdown file with YAML-like frontmatter.

    Returns list of chunks (usually 1, split if body > max_body).
    """
    filepath = Path(filepath)
    content = filepath.read_text(encoding="utf-8")

    metadata, body = _parse_frontmatter(content)
    metadata["source_path"] = str(filepath)

    if not body.strip():
        body = metadata.get("summary", filepath.stem)

    chunks = []
    if len(body) <= max_body:
        chunks.append({"text": body.strip(), "metadata": metadata})
    else:
        # Split at paragraph boundaries
        parts = _split_overlap(body, max_body, 200)
        for i, part in enumerate(parts):
            meta_copy = {**metadata, "chunk_index": i}
            chunks.append({"text": part.strip(), "metadata": meta_copy})

    return chunks


def _parse_frontmatter(content: str) -> tuple[dict, str]:
    """Parse YAML-like --- frontmatter from markdown content."""
    metadata = {}
    body = content

    # Check for --- delimited frontmatter
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            frontmatter = parts[1].strip()
            body = parts[2].strip()

            for line in frontmatter.split("\n"):
                line = line.strip()
                if ":" in line:
                    key, _, value = line.partition(":")
                    metadata[key.strip()] = value.strip()

    return metadata, body


def write_skip_report(skipped: list[dict], output_path: str | Path) -> None:
    """Write a JSON skip report for empty/skipped PDF pages."""
    output_path = Path(output_path)
    with open(output_path, "w") as f:
        json.dump({"skipped_pages": skipped, "total": len(skipped)}, f, indent=2)
    log.info(f"Skip report written to {output_path} ({len(skipped)} pages)")
