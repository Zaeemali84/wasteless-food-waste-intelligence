"""ML prediction service for WasteLess (Partner A — Phase 3).

Loads the pre-trained Scikit-learn Linear Regression pipeline, model metadata,
and evaluation metrics from backend/artifacts/. Enforces input ordering and
clips negative predictions to >= 0 kg at inference time.
"""

from __future__ import annotations

import json
import os
from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib
import pandas as pd

BACKEND_ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS_DIR = BACKEND_ROOT / "artifacts"

DEFAULT_MODEL_PATH = ARTIFACTS_DIR / "linear_regression_pipeline.joblib"
DEFAULT_METRICS_PATH = ARTIFACTS_DIR / "metrics.json"
DEFAULT_METADATA_PATH = ARTIFACTS_DIR / "model_metadata.json"


def _resolve_path(env_var: str, default: Path) -> Path:
    raw = os.getenv(env_var, "").strip()
    if not raw:
        return default
    candidate = Path(raw)
    if candidate.is_absolute():
        return candidate
    return (BACKEND_ROOT / candidate).resolve()


@lru_cache(maxsize=1)
def load_model_metadata() -> dict[str, Any]:
    path = _resolve_path("MODEL_METADATA_PATH", DEFAULT_METADATA_PATH)
    if not path.exists():
        raise FileNotFoundError(f"Model metadata not found at {path}")
    return json.loads(path.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def load_model_metrics() -> dict[str, Any]:
    path = _resolve_path("MODEL_METRICS_PATH", DEFAULT_METRICS_PATH)
    if not path.exists():
        raise FileNotFoundError(f"Model metrics not found at {path}")
    return json.loads(path.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def load_model_pipeline() -> Any:
    path = _resolve_path("MODEL_PATH", DEFAULT_MODEL_PATH)
    if not path.exists():
        raise FileNotFoundError(f"Model pipeline not found at {path}")
    return joblib.load(path)


def is_model_loaded() -> bool:
    """Return True if the model artifact exists and loads cleanly."""
    try:
        load_model_pipeline()
        return True
    except Exception:
        return False


def get_model_info() -> dict[str, Any]:
    """Return metadata + metrics matching PLAN.md /api/model-info contract."""
    metadata = load_model_metadata()
    metrics = load_model_metrics()
    return {
        "model_loaded": is_model_loaded(),
        "metadata": metadata,
        "metrics": metrics,
    }


def predict_waste(features: dict[str, Any]) -> dict[str, Any]:
    """Predict food_waste_kg from validated pre-service input features.

    Clips negative raw predictions to 0.0 kg because negative waste is
    physically impossible, while transparently reporting raw_prediction_kg
    and was_clipped.
    """
    metadata = load_model_metadata()
    pipeline = load_model_pipeline()

    feature_columns: list[str] = metadata["feature_columns"]
    row = {col: features.get(col) for col in feature_columns}
    X = pd.DataFrame([row], columns=feature_columns)

    raw_pred = float(pipeline.predict(X)[0])
    should_clip = bool(metadata.get("clip_negative_predictions", True))
    was_clipped = should_clip and raw_pred < 0.0
    final_pred = max(0.0, raw_pred) if should_clip else raw_pred

    warning = None
    if was_clipped:
        warning = (
            f"Raw Linear Regression estimate was negative ({raw_pred:.2f} kg) "
            "and was clipped to 0.0 kg because negative food waste is impossible."
        )
    elif features.get("meals_served", 0) > 500:
        warning = (
            "Input meals_served exceeds 500 (high-volume regime). Sensitivity analysis shows "
            "larger prediction errors on high-volume outlier records (MAE ~28.8 kg)."
        )

    return {
        "predicted_waste_kg": round(final_pred, 2),
        "raw_prediction_kg": round(raw_pred, 2),
        "was_clipped": was_clipped,
        "label": "model_estimate",
        "warning": warning,
        "inputs_used": row,
        "disclaimer": metadata.get(
            "disclaimer",
            "Model estimate only — not a live operational forecast.",
        ),
    }
