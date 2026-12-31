"""Central configuration and environment-variable loader for WasteLess backend.

Resolves paths robustly whether env vars are specified relative to `backend/`
(e.g. `../data/processed/cleaned_food_waste.csv`) or relative to the repo root
(e.g. `data/processed/cleaned_food_waste.csv`).
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = BACKEND_DIR.parent

# Load root .env if present (local development); Render injects env vars directly.
load_dotenv(REPO_ROOT / ".env")


def _resolve_path(raw_value: str, default_path: Path) -> Path:
    """Resolve a path from env against repo root, backend dir, or absolute path."""
    cleaned = raw_value.strip()
    if not cleaned:
        return default_path

    candidate = Path(cleaned)
    if candidate.is_absolute():
        return candidate

    # Try relative to backend/ first (matches PLAN.md §4.1 convention).
    rel_backend = (BACKEND_DIR / candidate).resolve()
    if rel_backend.exists():
        return rel_backend

    # Fall back to relative to repo root (matches .env.example convention).
    rel_root = (REPO_ROOT / candidate).resolve()
    if rel_root.exists():
        return rel_root

    return rel_backend


@dataclass(frozen=True)
class Settings:
    app_name: str
    gemini_api_key: str
    gemini_llm_model: str
    gemini_embedding_model: str
    cors_origins: list[str]
    model_path: Path
    clean_data_path: Path
    faiss_index_dir: Path
    model_metadata_path: Path
    metrics_path: Path


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    raw_origins = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
    cors_origins = [origin.strip() for origin in raw_origins.split(",") if origin.strip()]
    if not cors_origins:
        cors_origins = ["http://localhost:5173"]

    artifacts_dir = BACKEND_DIR / "artifacts"

    return Settings(
        app_name="WasteLess — Cafeteria Food Waste Intelligence API",
        gemini_api_key=os.getenv("GEMINI_API_KEY", "").strip(),
        gemini_llm_model=os.getenv("GEMINI_LLM_MODEL", "gemini-3.5-flash-lite").strip(),
        gemini_embedding_model=os.getenv("GEMINI_EMBEDDING_MODEL", "gemini-embedding-2").strip(),
        cors_origins=cors_origins,
        model_path=_resolve_path(
            os.getenv("MODEL_PATH", "artifacts/linear_regression_pipeline.joblib"),
            artifacts_dir / "linear_regression_pipeline.joblib",
        ),
        clean_data_path=_resolve_path(
            os.getenv("CLEAN_DATA_PATH", "../data/processed/cleaned_food_waste.csv"),
            REPO_ROOT / "data" / "processed" / "cleaned_food_waste.csv",
        ),
        faiss_index_dir=_resolve_path(
            os.getenv("FAISS_INDEX_DIR", "artifacts/faiss_index"),
            artifacts_dir / "faiss_index",
        ),
        model_metadata_path=artifacts_dir / "model_metadata.json",
        metrics_path=artifacts_dir / "metrics.json",
    )
