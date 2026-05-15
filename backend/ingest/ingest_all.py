"""
Orchestrator: runs all 5 ingest scripts sequentially and prints summary.
Usage: python -m backend.ingest.ingest_all
"""

from __future__ import annotations
import logging
import time

from backend.lib.qdrant_store import get_collection_counts

log = logging.getLogger(__name__)


def run_all(reset: bool = True) -> dict[str, int]:
    """Run all ingest scripts and return per-collection counts."""
    results: dict[str, int] = {}
    start = time.time()

    # 1. Selenium
    log.info("=" * 60)
    log.info("INGESTING: Selenium Java code")
    log.info("=" * 60)
    from backend.ingest.ingest_selenium import ingest as ingest_selenium
    results["selenium_code"] = ingest_selenium(reset=reset)

    # 2. Playwright
    log.info("=" * 60)
    log.info("INGESTING: Playwright TS/JS code")
    log.info("=" * 60)
    from backend.ingest.ingest_playwright import ingest as ingest_playwright
    results["playwright_code"] = ingest_playwright(reset=reset)

    # 3. Test cases
    log.info("=" * 60)
    log.info("INGESTING: VWO Test Cases (CSV)")
    log.info("=" * 60)
    from backend.ingest.ingest_testcases import ingest as ingest_testcases
    results["vwo_testcases"] = ingest_testcases(reset=reset)

    # 4. PDFs
    log.info("=" * 60)
    log.info("INGESTING: VWO Product PDFs")
    log.info("=" * 60)
    from backend.ingest.ingest_pdfs import ingest as ingest_pdfs
    results["vwo_docs"] = ingest_pdfs(reset=reset)

    # 5. JIRA bugs
    log.info("=" * 60)
    log.info("INGESTING: VWO JIRA Bug Exports")
    log.info("=" * 60)
    from backend.ingest.ingest_jira import ingest as ingest_jira
    results["vwo_bugs"] = ingest_jira(reset=reset)

    elapsed = time.time() - start

    # Print summary
    log.info("")
    log.info("=" * 60)
    log.info("INGEST COMPLETE")
    log.info("=" * 60)
    counts = get_collection_counts()
    for name, count in counts.items():
        log.info(f"  {name:25s} → {count:>6d} chunks")
    log.info(f"  {'Total':25s} → {sum(counts.values()):>6d} chunks")
    log.info(f"  Elapsed: {elapsed:.1f}s")

    return results


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )
    run_all()
