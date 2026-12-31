"""Health check endpoint (`/health`)."""

from __future__ import annotations

from fastapi import APIRouter

from app.config import get_settings
from app.services.analytics import is_data_loaded

router = APIRouter(tags=["health"])


@router.get("/health")
def health_check() -> dict:
    """Report live readiness of data, ML artifact, and FAISS vector index."""
    settings = get_settings()
    model_loaded = settings.model_path.exists() and settings.model_path.is_file()
    data_loaded = is_data_loaded()
    faiss_loaded = (
        settings.faiss_index_dir.exists()
        and (settings.faiss_index_dir / "index.faiss").exists()
        and (settings.faiss_index_dir / "index.pkl").exists()
    )
    return {
        "status": "ok",
        "model_loaded": model_loaded,
        "data_loaded": data_loaded,
        "faiss_loaded": faiss_loaded,
    }
