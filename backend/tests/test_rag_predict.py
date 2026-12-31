"""Tests for /api/model-info, /api/predict, and /api/assistant (Partner A — Phase 5)."""

from __future__ import annotations

import os
import sys
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.routers import predict, rag  # noqa: E402

_app = FastAPI()
_app.include_router(predict.router)
_app.include_router(rag.router)
client = TestClient(_app)

BASE_PAYLOAD = {
    "meals_served": 250,
    "kitchen_staff": 12,
    "temperature_C": 22.0,
    "humidity_percent": 60.0,
    "day_of_week": 2,
    "special_event": 0,
    "past_waste_kg": 25.0,
    "staff_experience": "Intermediate",
}


def test_model_info_endpoint() -> None:
    res = client.get("/api/model-info")
    assert res.status_code == 200
    body = res.json()
    assert body["model_loaded"] is True
    assert body["metadata"]["target"] == "food_waste_kg"
    assert "waste_category" not in body["metadata"]["feature_columns"]
    assert "linear_regression_clipped" in body["metrics"]


def test_predict_normal_and_null_temperature() -> None:
    res = client.post("/api/predict", json=BASE_PAYLOAD)
    assert res.status_code == 200
    body = res.json()
    assert body["label"] == "model_estimate"
    assert body["predicted_waste_kg"] >= 0.0
    assert body["was_clipped"] is False
    assert "not a live operational forecast" in body["disclaimer"].lower()

    res_null = client.post("/api/predict", json={**BASE_PAYLOAD, "temperature_C": None})
    assert res_null.status_code == 200
    assert res_null.json()["predicted_waste_kg"] >= 0.0


def test_predict_high_volume_warning() -> None:
    res = client.post("/api/predict", json={**BASE_PAYLOAD, "meals_served": 1500})
    assert res.status_code == 200
    body = res.json()
    assert body["warning"] is not None
    assert "500" in body["warning"]


def test_predict_rejects_invalid_inputs() -> None:
    assert client.post("/api/predict", json={**BASE_PAYLOAD, "humidity_percent": 150}).status_code == 422
    assert client.post("/api/predict", json={**BASE_PAYLOAD, "meals_served": 0}).status_code == 422
    assert client.post("/api/predict", json={**BASE_PAYLOAD, "day_of_week": 9}).status_code == 422


def test_assistant_routes_exact_analytics_without_api_key(monkeypatch) -> None:
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    res = client.post(
        "/api/assistant",
        json={"question": "What is the total food waste and model MAE in the dataset?"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["used_analytics_tool"] is True
    assert body["insufficient_evidence"] is False
    assert "38,793.14" in body["answer"]
    assert "4.8277" in body["answer"]
    assert "not food-safety certification" in body["disclaimer"].lower()
    assert len(body["sources"]) >= 1


def test_assistant_rejects_too_short_question() -> None:
    res = client.post("/api/assistant", json={"question": "a"})
    assert res.status_code == 422
