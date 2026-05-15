"""
Centralised settings loaded from .env via pydantic-settings.
"""

from pathlib import Path
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

# Resolve project root (qa-copilot/)
_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(_PROJECT_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # ── LLM ──────────────────────────────────────────
    groq_api_key: str = ""
    groq_model: str = "openai/gpt-oss-120b"

    # ── Qdrant ───────────────────────────────────────
    qdrant_path: str = str(_PROJECT_ROOT / "qdrant_data")
    qdrant_url: str | None = None
    qdrant_api_key: str | None = None

    # ── Embedding & Reranking ────────────────────────
    embed_model: str = "BAAI/bge-m3"
    rerank_model: str = "BAAI/bge-reranker-v2-m3"
    embed_device: str = "cpu"

    # ── Source paths ─────────────────────────────────
    selenium_repo_dir: str = str(_PROJECT_ROOT / "data" / "selenium_repo")
    playwright_repo_dir: str = str(_PROJECT_ROOT / "data" / "playwright_repo")
    testcases_csv: str = str(_PROJECT_ROOT / "data" / "csv" / "testcases_vwo_100.csv")
    pdfs_dir: str = str(_PROJECT_ROOT / "data" / "pdf")
    jira_md_dir: str = str(_PROJECT_ROOT / "data" / "md")

    # ── Retrieval knobs ──────────────────────────────
    top_k_per_collection: int = 12
    rerank_top_k: int = 4
    chunk_size: int = 1000
    chunk_overlap: int = 150
    history_turns: int = 4

    # ── Scheduler ────────────────────────────────────
    ingest_interval_hours: int = 1

    @property
    def project_root(self) -> Path:
        return _PROJECT_ROOT


@lru_cache()
def get_settings() -> Settings:
    return Settings()
