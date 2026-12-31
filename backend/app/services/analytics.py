"""Shared data loading, filtering, KPI, and EDA analytics service.

This module is the single source of truth for exact dataset calculations.
It powers `/api/summary`, `/api/filters`, `/api/data`, `/api/eda`,
`/api/report/download`, and is also designed to be imported by Partner A's
`rag_service.py` so the AI assistant never guesses numeric totals.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from app.config import get_settings

DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

DISPLAY_COLUMNS = [
    "date",
    "day_name",
    "meals_served",
    "kitchen_staff",
    "temperature_C",
    "humidity_percent",
    "special_event",
    "past_waste_kg",
    "staff_experience",
    "waste_category",
    "food_waste_kg",
    "waste_per_meal_kg",
    "is_high_volume_outlier",
    "is_temp_anomaly",
]


@lru_cache(maxsize=4)
def _load_csv_cached(path_str: str) -> pd.DataFrame:
    df = pd.read_csv(path_str)
    if "date" in df.columns:
        df["date"] = df["date"].astype(str)
        df = df.sort_values("date").reset_index(drop=True)
    return df


def load_dataframe(data_path: Path | None = None) -> pd.DataFrame:
    """Return a copy of the cleaned food-waste DataFrame."""
    path = data_path or get_settings().clean_data_path
    if not path.exists():
        raise FileNotFoundError(f"Cleaned dataset not found: {path}")
    return _load_csv_cached(str(path)).copy()


def is_data_loaded() -> bool:
    """Check whether the cleaned dataset exists and is readable."""
    try:
        df = load_dataframe()
        return not df.empty
    except Exception:
        return False


def apply_filters(
    df: pd.DataFrame,
    start_date: str | None = None,
    end_date: str | None = None,
    category: str | None = None,
    day_of_week: str | None = None,
    special_event: int | None = None,
) -> pd.DataFrame:
    """Apply shared dashboard filters consistently across all endpoints."""
    filtered = df

    if start_date:
        filtered = filtered[filtered["date"] >= start_date]
    if end_date:
        filtered = filtered[filtered["date"] <= end_date]
    if category and category.lower() not in {"all", ""}:
        filtered = filtered[filtered["waste_category"].str.lower() == category.strip().lower()]
    if day_of_week is not None and str(day_of_week).strip().lower() not in {"all", ""}:
        val = str(day_of_week).strip()
        if val.isdigit():
            filtered = filtered[filtered["day_of_week"] == int(val)]
        else:
            filtered = filtered[filtered["day_name"].str.lower() == val.lower()]
    if special_event is not None:
        filtered = filtered[filtered["special_event"] == int(special_event)]

    return filtered


def get_filters(df: pd.DataFrame | None = None) -> dict[str, Any]:
    """Return unique filter dropdown options from the full cleaned dataset."""
    data = df if df is not None else load_dataframe()
    available_days = set(data["day_name"].dropna().astype(str).unique().tolist())
    ordered_days = [d for d in DAY_ORDER if d in available_days]

    return {
        "categories": sorted(data["waste_category"].dropna().astype(str).unique().tolist()),
        "days": ordered_days,
        "special_events": [
            {"value": 0, "label": "Regular Day"},
            {"value": 1, "label": "Special Event"},
        ],
        "date_min": str(data["date"].min()) if not data.empty else None,
        "date_max": str(data["date"].max()) if not data.empty else None,
        "total_records": int(len(data)),
    }


def _safe_float(value: Any, decimals: int = 2) -> float | None:
    if value is None or pd.isna(value) or np.isinf(value):
        return None
    return round(float(value), decimals)


def get_summary(
    df: pd.DataFrame | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    category: str | None = None,
    day_of_week: str | None = None,
    special_event: int | None = None,
) -> dict[str, Any]:
    """Calculate exact KPI summary metrics for the filtered subset."""
    base = df if df is not None else load_dataframe()
    filtered = apply_filters(
        base,
        start_date=start_date,
        end_date=end_date,
        category=category,
        day_of_week=day_of_week,
        special_event=special_event,
    )

    if filtered.empty:
        return {
            "total_waste_kg": 0.0,
            "avg_waste_kg": 0.0,
            "median_waste_kg": 0.0,
            "max_waste_kg": 0.0,
            "min_waste_kg": 0.0,
            "total_meals_served": 0,
            "avg_waste_per_meal_kg": None,
            "record_count": 0,
            "special_event_days": 0,
            "high_volume_outlier_days": 0,
            "date_min": None,
            "date_max": None,
            "waste_pct": None,
            "waste_pct_note": (
                "True waste percentage (leftover / prepared) is not calculable because "
                "this Kaggle dataset does not include prepared_food_kg or leftover_kg."
            ),
            "label": "measured",
        }

    return {
        "total_waste_kg": _safe_float(filtered["food_waste_kg"].sum(), 2),
        "avg_waste_kg": _safe_float(filtered["food_waste_kg"].mean(), 2),
        "median_waste_kg": _safe_float(filtered["food_waste_kg"].median(), 2),
        "max_waste_kg": _safe_float(filtered["food_waste_kg"].max(), 2),
        "min_waste_kg": _safe_float(filtered["food_waste_kg"].min(), 2),
        "total_meals_served": int(filtered["meals_served"].sum()),
        "avg_waste_per_meal_kg": _safe_float(filtered["waste_per_meal_kg"].mean(), 4),
        "record_count": int(len(filtered)),
        "special_event_days": int((filtered["special_event"] == 1).sum()),
        "high_volume_outlier_days": int((filtered["is_high_volume_outlier"] == 1).sum()),
        "date_min": str(filtered["date"].min()),
        "date_max": str(filtered["date"].max()),
        "waste_pct": None,
        "waste_pct_note": (
            "True waste percentage (leftover / prepared) is not calculable because "
            "this Kaggle dataset does not include prepared_food_kg or leftover_kg."
        ),
        "label": "measured",
    }


def _clean_record_dict(row: dict[str, Any]) -> dict[str, Any]:
    cleaned: dict[str, Any] = {}
    for k, v in row.items():
        if pd.isna(v):
            cleaned[k] = None
        elif isinstance(v, (np.floating, float)):
            cleaned[k] = round(float(v), 4)
        elif isinstance(v, (np.integer, int)):
            cleaned[k] = int(v)
        else:
            cleaned[k] = v
    return cleaned


def get_paginated_data(
    df: pd.DataFrame | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    category: str | None = None,
    day_of_week: str | None = None,
    special_event: int | None = None,
    search: str | None = None,
    sort_by: str = "date",
    sort_dir: str = "desc",
    page: int = 1,
    page_size: int = 25,
) -> dict[str, Any]:
    """Return searchable, sortable, paginated records for Explore Data."""
    base = df if df is not None else load_dataframe()
    filtered = apply_filters(
        base,
        start_date=start_date,
        end_date=end_date,
        category=category,
        day_of_week=day_of_week,
        special_event=special_event,
    )

    if search and search.strip():
        needle = search.strip().lower()
        search_cols = [c for c in ["date", "day_name", "waste_category", "staff_experience"] if c in filtered.columns]
        mask = pd.Series(False, index=filtered.index)
        for col in search_cols:
            mask = mask | filtered[col].astype(str).str.lower().str.contains(needle, na=False, regex=False)
        filtered = filtered[mask]

    cols = [c for c in DISPLAY_COLUMNS if c in filtered.columns]
    if sort_by not in filtered.columns:
        sort_by = "date"
    ascending = sort_dir.lower() != "desc"
    filtered = filtered.sort_values(by=sort_by, ascending=ascending, na_position="last")

    total_rows = int(len(filtered))
    safe_page_size = max(1, min(int(page_size), 200))
    total_pages = max(1, (total_rows + safe_page_size - 1) // safe_page_size)
    safe_page = max(1, min(int(page), total_pages))

    start_idx = (safe_page - 1) * safe_page_size
    page_df = filtered.iloc[start_idx : start_idx + safe_page_size][cols]

    rows = [_clean_record_dict(rec) for rec in page_df.to_dict(orient="records")]

    return {
        "rows": rows,
        "columns": cols,
        "total_rows": total_rows,
        "page": safe_page,
        "page_size": safe_page_size,
        "total_pages": total_pages,
        "label": "measured",
    }


def get_eda_payload(
    df: pd.DataFrame | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    category: str | None = None,
    day_of_week: str | None = None,
    special_event: int | None = None,
) -> dict[str, Any]:
    """Return aggregated chart datasets for Recharts dashboards."""
    base = df if df is not None else load_dataframe()
    filtered = apply_filters(
        base,
        start_date=start_date,
        end_date=end_date,
        category=category,
        day_of_week=day_of_week,
        special_event=special_event,
    )

    if filtered.empty:
        return {
            "daily_trend": [],
            "weekly_trend": [],
            "monthly_trend": [],
            "by_category": [],
            "by_day_of_week": [],
            "by_special_event": [],
            "by_staff_experience": [],
            "correlations": {},
            "notes": ["No records match the selected filters."],
            "label": "measured",
        }

    daily_trend = [
        {
            "date": str(row.date),
            "food_waste_kg": _safe_float(row.food_waste_kg, 2),
            "meals_served": int(row.meals_served),
            "waste_category": str(row.waste_category),
            "special_event": int(row.special_event),
            "is_high_volume_outlier": int(row.is_high_volume_outlier),
        }
        for row in filtered.sort_values("date").itertuples()
    ]

    weekly_df = (
        filtered.groupby("week_start", as_index=False)
        .agg(
            total_waste_kg=("food_waste_kg", "sum"),
            avg_waste_kg=("food_waste_kg", "mean"),
            record_count=("food_waste_kg", "count"),
        )
        .sort_values("week_start")
    )
    weekly_trend = [
        {
            "week_start": str(row.week_start),
            "total_waste_kg": _safe_float(row.total_waste_kg, 2),
            "avg_waste_kg": _safe_float(row.avg_waste_kg, 2),
            "record_count": int(row.record_count),
        }
        for row in weekly_df.itertuples()
    ]

    monthly_df = (
        filtered.groupby("year_month", as_index=False)
        .agg(
            total_waste_kg=("food_waste_kg", "sum"),
            avg_waste_kg=("food_waste_kg", "mean"),
            record_count=("food_waste_kg", "count"),
        )
        .sort_values("year_month")
    )
    monthly_trend = [
        {
            "year_month": str(row.year_month),
            "total_waste_kg": _safe_float(row.total_waste_kg, 2),
            "avg_waste_kg": _safe_float(row.avg_waste_kg, 2),
            "record_count": int(row.record_count),
        }
        for row in monthly_df.itertuples()
    ]

    cat_df = (
        filtered.groupby("waste_category", as_index=False)
        .agg(
            total_waste_kg=("food_waste_kg", "sum"),
            avg_waste_kg=("food_waste_kg", "mean"),
            median_waste_kg=("food_waste_kg", "median"),
            record_count=("food_waste_kg", "count"),
        )
        .sort_values("total_waste_kg", ascending=False)
    )
    by_category = [
        {
            "category": str(row.waste_category),
            "total_waste_kg": _safe_float(row.total_waste_kg, 2),
            "avg_waste_kg": _safe_float(row.avg_waste_kg, 2),
            "median_waste_kg": _safe_float(row.median_waste_kg, 2),
            "record_count": int(row.record_count),
        }
        for row in cat_df.itertuples()
    ]

    dow_df = (
        filtered.groupby("day_name", as_index=False)
        .agg(
            total_waste_kg=("food_waste_kg", "sum"),
            avg_waste_kg=("food_waste_kg", "mean"),
            median_waste_kg=("food_waste_kg", "median"),
            record_count=("food_waste_kg", "count"),
        )
    )
    dow_df["_order"] = dow_df["day_name"].map({d: i for i, d in enumerate(DAY_ORDER)})
    dow_df = dow_df.sort_values("_order")
    by_day_of_week = [
        {
            "day_name": str(row.day_name),
            "total_waste_kg": _safe_float(row.total_waste_kg, 2),
            "avg_waste_kg": _safe_float(row.avg_waste_kg, 2),
            "median_waste_kg": _safe_float(row.median_waste_kg, 2),
            "record_count": int(row.record_count),
        }
        for row in dow_df.itertuples()
    ]

    evt_df = (
        filtered.groupby("special_event", as_index=False)
        .agg(
            total_waste_kg=("food_waste_kg", "sum"),
            avg_waste_kg=("food_waste_kg", "mean"),
            avg_waste_per_meal_kg=("waste_per_meal_kg", "mean"),
            record_count=("food_waste_kg", "count"),
        )
        .sort_values("special_event")
    )
    by_special_event = [
        {
            "special_event": int(row.special_event),
            "label": "Special Event" if int(row.special_event) == 1 else "Regular Day",
            "total_waste_kg": _safe_float(row.total_waste_kg, 2),
            "avg_waste_kg": _safe_float(row.avg_waste_kg, 2),
            "avg_waste_per_meal_kg": _safe_float(row.avg_waste_per_meal_kg, 4),
            "record_count": int(row.record_count),
        }
        for row in evt_df.itertuples()
    ]

    exp_df = (
        filtered.groupby("staff_experience", as_index=False)
        .agg(
            avg_waste_kg=("food_waste_kg", "mean"),
            median_waste_kg=("food_waste_kg", "median"),
            record_count=("food_waste_kg", "count"),
        )
        .sort_values("avg_waste_kg", ascending=False)
    )
    by_staff_experience = [
        {
            "staff_experience": str(row.staff_experience),
            "avg_waste_kg": _safe_float(row.avg_waste_kg, 2),
            "median_waste_kg": _safe_float(row.median_waste_kg, 2),
            "record_count": int(row.record_count),
        }
        for row in exp_df.itertuples()
    ]

    corr_cols = [
        "meals_served",
        "kitchen_staff",
        "temperature_C",
        "humidity_percent",
        "special_event",
        "past_waste_kg",
        "day_of_week",
        "is_high_volume_outlier",
    ]
    correlations: dict[str, float | None] = {}
    if len(filtered) >= 3:
        for col in corr_cols:
            if col in filtered.columns and filtered[col].nunique(dropna=True) > 1:
                correlations[col] = _safe_float(filtered["food_waste_kg"].corr(filtered[col]), 3)
            else:
                correlations[col] = None

    normal_only = filtered[filtered["is_high_volume_outlier"] == 0]
    normal_corr_meals = (
        _safe_float(normal_only["food_waste_kg"].corr(normal_only["meals_served"]), 3)
        if len(normal_only) >= 3 and normal_only["meals_served"].nunique() > 1
        else None
    )

    notes = [
        "All KPIs and charts reflect live calculations from cleaned_food_waste.csv.",
        f"High-volume outlier days (>500 meals) in current view: {int((filtered['is_high_volume_outlier'] == 1).sum())}.",
        "waste_per_meal_kg and waste_category are EDA-only and excluded from ML predictions.",
        "True waste % and prepared-vs-consumed-vs-wasted charts are omitted because source columns do not exist.",
    ]
    if normal_corr_meals is not None:
        notes.append(
            f"Normal-volume correlation r(meals_served, food_waste_kg) excluding >500-meal days: {normal_corr_meals}."
        )

    return {
        "daily_trend": daily_trend,
        "weekly_trend": weekly_trend,
        "monthly_trend": monthly_trend,
        "by_category": by_category,
        "by_day_of_week": by_day_of_week,
        "by_special_event": by_special_event,
        "by_staff_experience": by_staff_experience,
        "correlations": correlations,
        "normal_volume_meals_correlation": normal_corr_meals,
        "notes": notes,
        "label": "measured",
    }


def get_analytics_snapshot_for_rag() -> dict[str, Any]:
    """Compact factual dataset snapshot for Partner A's RAG service tool calls."""
    df = load_dataframe()
    summary = get_summary(df)
    eda = get_eda_payload(df)
    return {
        "summary": summary,
        "by_category": eda["by_category"],
        "by_special_event": eda["by_special_event"],
        "by_day_of_week": eda["by_day_of_week"],
        "correlations": eda["correlations"],
        "normal_volume_meals_correlation": eda["normal_volume_meals_correlation"],
        "disclaimer": "All figures are computed directly from cleaned_food_waste.csv.",
    }
