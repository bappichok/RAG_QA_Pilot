"""
Row-aware text chunking for CSV test cases.
Each CSV row becomes one document with all fields assembled into a searchable text block.
"""

from __future__ import annotations
import csv
from pathlib import Path


def chunk_testcases_csv(filepath: str | Path) -> list[dict]:
    """
    Read a CSV of test cases and produce one chunk per row.

    Returns list of dicts:
        {text, metadata: {tc_id, jira_id, module, priority, severity, ...}}
    """
    filepath = Path(filepath)
    chunks = []

    with open(filepath, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Assemble a human-readable text block from all fields
            text_parts = [
                f"Test Case: {row.get('id', '')}",
                f"JIRA: {row.get('jira_id', '')}",
                f"Summary: {row.get('summary', '')}",
                f"Module: {row.get('module', '')}",
                f"Priority: {row.get('priority', '')} | Severity: {row.get('severity', '')}",
                f"Type: {row.get('test_type', '')}",
                f"Labels: {row.get('labels', '')}",
                f"Owner: {row.get('owner', '')} | Sprint: {row.get('sprint', '')}",
                f"Status: {row.get('status', '')}",
                f"Preconditions: {row.get('preconditions', '')}",
                f"Steps:\n{row.get('steps', '')}",
                f"Expected Result: {row.get('expected_result', '')}",
            ]
            text = "\n".join(text_parts)

            metadata = {
                "tc_id": row.get("id", ""),
                "jira_id": row.get("jira_id", ""),
                "summary": row.get("summary", ""),
                "module": row.get("module", ""),
                "priority": row.get("priority", ""),
                "severity": row.get("severity", ""),
                "labels": row.get("labels", ""),
                "test_type": row.get("test_type", ""),
                "owner": row.get("owner", ""),
                "sprint": row.get("sprint", ""),
                "status": row.get("status", ""),
                "source_path": str(filepath),
            }

            chunks.append({"text": text, "metadata": metadata})

    return chunks
