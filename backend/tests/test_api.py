"""Core FastAPI endpoint tests (Partner B — Phase 5)."""

from __future__ import annotations

import sys
from pathlib import Path

from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.main import app  # noqa: E402

client = TestClient(app)


def test_root_and_health() -> None:
    root = client.get("/")
    assert root.status_code == 200
    assert root.json()["docs_url"] == "/docs"

    health = client.get("/health")
    assert health.status_code == 200
    body = health.json()
    assert body["status"] == "ok"
    assert body["model_loaded"] is True
    assert body["data_loaded"] is True
    assert body["faiss_loaded"] is True


def test_filters_endpoint() -> None:
    res = client.get("/api/filters")
    assert res.status_code == 200
    body = res.json()
    assert set(body["categories"]) == {"Dairy", "Grains", "Meat", "Vegetables"}
    assert len(body["days"]) == 7
    assert body["total_records"] == 867


def test_summary_unfiltered_and_filtered() -> None:
    full = client.get("/api/summary")
    assert full.status_code == 200
    s_full = full.json()
    assert s_full["record_count"] == 867
    assert abs(s_full["total_waste_kg"] - 38793.14) < 0.05
    assert s_full["label"] == "measured"

    filtered = client.get("/api/summary?category=Meat")
    assert filtered.status_code == 200
    s_meat = filtered.json()
    assert s_meat["record_count"] < s_full["record_count"]
    assert s_meat["total_waste_kg"] < s_full["total_waste_kg"]


def test_data_search_sort_pagination() -> None:
    res = client.get("/api/data?page=1&page_size=5&sort_by=food_waste_kg&sort_dir=desc")
    assert res.status_code == 200
    body = res.json()
    assert body["total_rows"] == 867
    assert len(body["rows"]) == 5
    wastes = [r["food_waste_kg"] for r in body["rows"]]
    assert wastes == sorted(wastes, reverse=True)

    search_res = client.get("/api/data?search=Dairy&page=1&page_size=10")
    assert search_res.status_code == 200
    assert search_res.json()["total_rows"] > 0


def test_eda_endpoint_structure() -> None:
    res = client.get("/api/eda")
    assert res.status_code == 200
    body = res.json()
    for key in (
        "daily_trend",
        "weekly_trend",
        "monthly_trend",
        "by_category",
        "by_day_of_week",
        "by_special_event",
        "by_staff_experience",
        "correlations",
    ):
        assert key in body
        assert len(body[key]) > 0


def test_report_download_csv_and_markdown() -> None:
    r_csv = client.get("/api/report/download?format=csv")
    assert r_csv.status_code == 200
    assert "text/csv" in r_csv.headers.get("content-type", "")
    assert len(r_csv.content) > 1000

    r_md = client.get("/api/report/download?format=md")
    assert r_md.status_code == 200
    assert "WasteLess" in r_md.text
