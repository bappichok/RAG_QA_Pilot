"""
LLM intent router — uses Groq to classify user query → list of collection names.
"""

from __future__ import annotations
import json
import logging
import re

from groq import Groq

from backend.lib.settings import get_settings
from backend.lib.prompts import ROUTER_SYSTEM
from backend.lib.qdrant_store import COLLECTIONS

log = logging.getLogger(__name__)


def route_query(query: str) -> list[str]:
    """
    Classify *query* into 1-2 Qdrant collection names.
    Falls back to ["vwo_testcases", "vwo_docs"] on error.
    """
    cfg = get_settings()
    client = Groq(api_key=cfg.groq_api_key)

    try:
        resp = client.chat.completions.create(
            model=cfg.groq_model,
            messages=[
                {"role": "system", "content": ROUTER_SYSTEM},
                {"role": "user", "content": query},
            ],
            temperature=0,
            max_tokens=100,
        )
        raw = resp.choices[0].message.content.strip()
        log.info(f"Router raw response: {raw}")

        # Parse JSON array from response
        # Handle cases where LLM wraps in markdown code block
        match = re.search(r"\[.*?\]", raw, re.DOTALL)
        if match:
            collections = json.loads(match.group())
        else:
            collections = json.loads(raw)

        # Validate
        valid = [c for c in collections if c in COLLECTIONS]
        if not valid:
            log.warning(f"Router returned no valid collections: {collections}")
            return ["vwo_testcases", "vwo_docs"]

        return valid

    except Exception as e:
        log.warning(f"Router failed: {e}. Using default collections.")
        return ["vwo_testcases", "vwo_docs"]
