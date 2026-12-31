"""Pipeline, data-cleaning, ML-artifact, and FAISS-index tests (Partner A — Phase 5)."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
CLEAN_DATA = REPO_ROOT / "data" / "processed" / "cleaned_food_waste.csv"
CLEAN_SUMMARY = REPO_ROOT / "data" / "processed" / "cleaning_summary.json"
ARTIFACTS_DIR = REPO_ROOT / "backend" / "artifacts"
MODEL_PATH = ARTIFACTS_DIR / "linear_regression_pipeline.joblib"
METRICS_PATH = ARTIFACTS_DIR / "metrics.json"
METADATA_PATH = ARTIFACTS_DIR / "model_metadata.json"
FAISS_DIR = ARTIFACTS_DIR / "faiss_index"


def test_cleaned_dataset_exists_and_has_expected_schema() -> None:
    assert CLEAN_DATA.exists(), "cleaned_food_waste.csv missing"
    df = pd.read_csv(CLEAN_DATA)
    assert len(df) == 867
    assert df["date"].nunique() == 867, "Duplicate dates should be removed"

    required_cols = {
        "ID",
        "date",
        "day_of_week",
        "day_name",
        "year_month",
        "week_start",
        "meals_served",
        "kitchen_staff",
        "temperature_C",
        "temperature_C_raw",
        "humidity_percent",
        "special_event",
        "past_waste_kg",
        "staff_experience",
        "waste_category",
        "food_waste_kg",
        "waste_per_meal_kg",
        "is_temp_anomaly",
        "is_high_volume_outlier",
    }
    assert required_cols.issubset(set(df.columns))


def test_date_and_day_of_week_agree() -> None:
    df = pd.read_csv(CLEAN_DATA)
    parsed = pd.to_datetime(df["date"], errors="coerce")
    assert parsed.isna().sum() == 0
    assert (parsed.dt.day_of_week == df["day_of_week"]).all()


def test_categorical_standardization_and_flags() -> None:
    df = pd.read_csv(CLEAN_DATA)
    assert set(df["waste_category"].unique()) == {"Dairy", "Grains", "Meat", "Vegetables"}
    assert set(df["staff_experience"].unique()) == {"Beginner", "Expert", "Intermediate", "Unknown"}
    assert int(df["is_temp_anomaly"].sum()) == 21
    assert int(df["is_high_volume_outlier"].sum()) == 22
    assert df["temperature_C"].isna().sum() == 21
    assert (df["food_waste_kg"] >= 0).all()
    assert (df["humidity_percent"].between(0, 100)).all()


def test_cleaning_summary_audit_log() -> None:
    assert CLEAN_SUMMARY.exists()
    summary = json.loads(CLEAN_SUMMARY.read_text(encoding="utf-8"))
    assert summary["raw_rows"] == 911
    assert summary["clean_rows"] == 867
    assert summary["date_check"]["day_of_week_mismatches"] == 0


def test_ml_artifacts_and_leakage_guardrails() -> None:
    assert MODEL_PATH.exists()
    assert METRICS_PATH.exists()
    assert METADATA_PATH.exists()

    metadata = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    assert metadata["target"] == "food_waste_kg"
    assert metadata["clip_negative_predictions"] is True
    assert "waste_category" not in metadata["feature_columns"]
    assert "waste_per_meal_kg" not in metadata["feature_columns"]
    assert "waste_category" in metadata["excluded_features"]

    metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    for key in ("baseline", "linear_regression_raw", "linear_regression_clipped"):
        for metric_name in ("mae", "rmse", "r2"):
            assert metric_name in metrics[key]
    assert metrics["linear_regression_clipped"]["mae"] < metrics["baseline"]["mae"]


def test_faiss_index_files_shipped() -> None:
    assert (FAISS_DIR / "index.faiss").exists()
    assert (FAISS_DIR / "index.pkl").exists()
    assert (FAISS_DIR / "index.faiss").stat().st_size > 0
