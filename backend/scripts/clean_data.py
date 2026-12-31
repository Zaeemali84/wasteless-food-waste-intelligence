"""Reproducible data cleaning pipeline for WasteLess (Option 5).

Reads raw Kaggle train.csv, validates schema and data quality rules,
logs before/after counts, and writes data/processed/cleaned_food_waste.csv.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
RAW_TRAIN_PATH = REPO_ROOT / "data" / "raw" / "train.csv"
RAW_TEST_PATH = REPO_ROOT / "data" / "raw" / "test.csv"
RAW_SUB_PATH = REPO_ROOT / "data" / "raw" / "submission.csv"
CLEAN_OUTPUT_PATH = REPO_ROOT / "data" / "processed" / "cleaned_food_waste.csv"
SUMMARY_OUTPUT_PATH = REPO_ROOT / "data" / "processed" / "cleaning_summary.json"

DAY_NAMES = {
    0: "Monday",
    1: "Tuesday",
    2: "Wednesday",
    3: "Thursday",
    4: "Friday",
    5: "Saturday",
    6: "Sunday",
}


def clean_dataset(raw_path: Path = RAW_TRAIN_PATH) -> tuple[pd.DataFrame, dict]:
    """Load, inspect, clean, and return (cleaned_df, audit_summary)."""
    df = pd.read_csv(raw_path)
    summary: dict = {"raw_rows": int(len(df)), "raw_cols": int(df.shape[1]), "steps": []}

    # 1. Verify date parsing and day_of_week agreement
    parsed_date = pd.to_datetime(df["date"], errors="coerce")
    unparseable_dates = int(parsed_date.isna().sum())
    expected_dow = parsed_date.dt.day_of_week
    dow_mismatches = int(
        ((expected_dow != df["day_of_week"]) & parsed_date.notna() & df["day_of_week"].notna()).sum()
    )
    summary["date_check"] = {
        "unparseable_dates": unparseable_dates,
        "day_of_week_mismatches": dow_mismatches,
        "min_date": str(parsed_date.min().date()),
        "max_date": str(parsed_date.max().date()),
        "unique_dates_raw": int(parsed_date.nunique()),
        "calendar_days_span": int((parsed_date.max() - parsed_date.min()).days + 1),
    }

    # 2. Check exact & near-duplicate records (same date)
    exact_dups = int(df.duplicated().sum())
    before_dedup = len(df)
    dup_mask = df.sort_values("ID").duplicated(subset=["date"], keep="first")
    ordered_df = df.sort_values("ID").copy()
    dropped_dup_ids = ordered_df.loc[dup_mask, "ID"].astype(int).tolist()
    df = ordered_df.loc[~dup_mask].copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    after_dedup = len(df)
    summary["steps"].append(
        {
            "step": "Deduplicate near-duplicate daily records (keep lowest ID per date)",
            "exact_duplicates_found": exact_dups,
            "before_rows": int(before_dedup),
            "after_rows": int(after_dedup),
            "rows_removed": int(before_dedup - after_dedup),
            "dropped_ids_sample": dropped_dup_ids[:10],
        }
    )

    # 3. Standardize categorical casing & whitespace
    raw_waste_cats = int(df["waste_category"].nunique(dropna=True))
    df["waste_category"] = df["waste_category"].astype(str).str.strip().str.title()
    clean_waste_cats = int(df["waste_category"].nunique(dropna=True))

    raw_staff_cats = int(df["staff_experience"].nunique(dropna=True))
    staff_missing_before = int(df["staff_experience"].isna().sum())
    df["staff_experience_was_missing"] = df["staff_experience"].isna().astype(int)
    df["staff_experience"] = (
        df["staff_experience"].fillna("Unknown").astype(str).str.strip().str.title()
    )
    clean_staff_cats = int(df["staff_experience"].nunique(dropna=True))
    summary["steps"].append(
        {
            "step": "Standardize waste_category casing (strip + title)",
            "before_unique": raw_waste_cats,
            "after_unique": clean_waste_cats,
            "categories": sorted(df["waste_category"].unique().tolist()),
        }
    )
    summary["steps"].append(
        {
            "step": "Standardize staff_experience casing & tag missing as 'Unknown' (no leakage)",
            "before_unique_non_null": raw_staff_cats,
            "missing_before": staff_missing_before,
            "missing_after": int((df["staff_experience"] == "Unknown").sum()),
            "after_unique_including_unknown": clean_staff_cats,
            "categories": sorted(df["staff_experience"].unique().tolist()),
        }
    )

    # 4. Handle temperature_C sentinel extremes (<= 0 C or >= 45 C)
    # Normal range in dataset is ~9.78 C to 35.12 C; extremes are exact spikes (-10, 60).
    # Rule: DO NOT delete rows. Flag them, preserve raw value, set temperature_C = NaN
    # so EDA summaries are unskewed and ML imputes on TRAINING split only.
    df["temperature_C_raw"] = df["temperature_C"].astype(float)
    temp_anomaly_mask = (df["temperature_C"] <= 0.0) | (df["temperature_C"] >= 45.0)
    temp_anomaly_count = int(temp_anomaly_mask.sum())
    temp_low_count = int((df["temperature_C"] <= 0.0).sum())
    temp_high_count = int((df["temperature_C"] >= 45.0).sum())
    df["is_temp_anomaly"] = temp_anomaly_mask.astype(int)
    df.loc[temp_anomaly_mask, "temperature_C"] = np.nan
    summary["steps"].append(
        {
            "step": "Flag temperature_C sentinel anomalies (<=0 C or >=45 C) and set to NaN",
            "before_rows": int(len(df)),
            "after_rows": int(len(df)),
            "anomalies_flagged": temp_anomaly_count,
            "low_anomalies": temp_low_count,
            "high_anomalies": temp_high_count,
            "valid_temp_min": round(float(df["temperature_C"].min()), 2),
            "valid_temp_max": round(float(df["temperature_C"].max()), 2),
            "valid_temp_mean": round(float(df["temperature_C"].mean()), 2),
        }
    )

    # 5. Flag high-volume outliers (meals_served > 500) — DO NOT delete or divide blindly
    high_vol_mask = df["meals_served"] > 500
    high_vol_count = int(high_vol_mask.sum())
    all_div_10 = bool((df.loc[high_vol_mask, "meals_served"] % 10 == 0).all())
    df["is_high_volume_outlier"] = high_vol_mask.astype(int)
    summary["steps"].append(
        {
            "step": "Flag high-volume records (meals_served > 500) without deleting",
            "before_rows": int(len(df)),
            "after_rows": int(len(df)),
            "flagged_count": high_vol_count,
            "all_divisible_by_10": all_div_10,
            "normal_meals_min": int(df.loc[~high_vol_mask, "meals_served"].min()),
            "normal_meals_max": int(df.loc[~high_vol_mask, "meals_served"].max()),
            "flagged_meals_min": int(df.loc[high_vol_mask, "meals_served"].min()),
            "flagged_meals_max": int(df.loc[high_vol_mask, "meals_served"].max()),
            "normal_waste_mean_kg": round(float(df.loc[~high_vol_mask, "food_waste_kg"].mean()), 2),
            "flagged_waste_mean_kg": round(float(df.loc[high_vol_mask, "food_waste_kg"].mean()), 2),
        }
    )

    # 6. Validate remaining numeric bounds (humidity, kitchen_staff, past_waste_kg, food_waste_kg)
    summary["bounds_check"] = {
        "humidity_out_of_0_100": int(((df["humidity_percent"] < 0) | (df["humidity_percent"] > 100)).sum()),
        "kitchen_staff_non_positive": int((df["kitchen_staff"] <= 0).sum()),
        "meals_served_non_positive": int((df["meals_served"] <= 0).sum()),
        "past_waste_negative": int((df["past_waste_kg"] < 0).sum()),
        "food_waste_negative": int((df["food_waste_kg"] < 0).sum()),
        "special_event_values": sorted(df["special_event"].unique().astype(int).tolist()),
    }

    # 7. Enforce clean data types & add calendar/EDA helper columns
    df = df.sort_values(["date", "ID"]).reset_index(drop=True)
    df["ID"] = df["ID"].astype(int)
    df["meals_served"] = df["meals_served"].astype(int)
    df["kitchen_staff"] = df["kitchen_staff"].astype(int)
    df["day_of_week"] = df["day_of_week"].astype(int)
    df["special_event"] = df["special_event"].astype(int)
    df["day_name"] = df["day_of_week"].map(DAY_NAMES)
    df["year_month"] = df["date"].dt.to_period("M").astype(str)
    df["week_start"] = (df["date"] - pd.to_timedelta(df["date"].dt.day_of_week, unit="D")).dt.strftime("%Y-%m-%d")
    # Descriptive EDA-only metric (NEVER use as an ML feature — leaks target!)
    df["waste_per_meal_kg"] = (df["food_waste_kg"] / df["meals_served"]).round(4)
    df["date"] = df["date"].dt.strftime("%Y-%m-%d")

    column_order = [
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
        "staff_experience_was_missing",
        "waste_category",
        "food_waste_kg",
        "waste_per_meal_kg",
        "is_temp_anomaly",
        "is_high_volume_outlier",
    ]
    df = df[column_order]

    summary["clean_rows"] = int(len(df))
    summary["clean_cols"] = int(df.shape[1])
    summary["remaining_nulls"] = {k: int(v) for k, v in df.isna().sum().items() if v > 0}
    summary["waste_totals"] = {
        "total_food_waste_kg": round(float(df["food_waste_kg"].sum()), 2),
        "mean_food_waste_kg": round(float(df["food_waste_kg"].mean()), 2),
        "median_food_waste_kg": round(float(df["food_waste_kg"].median()), 2),
        "min_food_waste_kg": round(float(df["food_waste_kg"].min()), 2),
        "max_food_waste_kg": round(float(df["food_waste_kg"].max()), 2),
    }
    return df, summary


def check_competition_files() -> dict:
    """Verify whether test.csv and submission.csv mirror train.csv."""
    if not (RAW_TEST_PATH.exists() and RAW_SUB_PATH.exists()):
        return {"checked": False}
    train = pd.read_csv(RAW_TRAIN_PATH)
    test = pd.read_csv(RAW_TEST_PATH)
    sub = pd.read_csv(RAW_SUB_PATH)
    feat_cols = [c for c in train.columns if c != "food_waste_kg"]
    return {
        "checked": True,
        "test_matches_train_features": bool(train[feat_cols].equals(test[feat_cols])),
        "submission_matches_train_target": bool(
            np.allclose(train["food_waste_kg"], sub["food_waste_kg"], equal_nan=True)
        ),
    }


def main() -> None:
    CLEAN_OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    cleaned_df, summary = clean_dataset(RAW_TRAIN_PATH)
    summary["competition_files_check"] = check_competition_files()

    cleaned_df.to_csv(CLEAN_OUTPUT_PATH, index=False)
    SUMMARY_OUTPUT_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(f"Saved cleaned dataset: {CLEAN_OUTPUT_PATH} ({len(cleaned_df)} rows x {cleaned_df.shape[1]} cols)")
    print(f"Saved audit summary:   {SUMMARY_OUTPUT_PATH}")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
