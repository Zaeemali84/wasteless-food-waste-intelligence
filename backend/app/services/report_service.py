"""Downloadable waste-reduction report generator (Markdown & CSV)."""

from __future__ import annotations

import csv
import io
from datetime import datetime, timezone

from app.services.analytics import apply_filters, get_eda_payload, get_summary, load_dataframe


def build_report_markdown(
    start_date: str | None = None,
    end_date: str | None = None,
    category: str | None = None,
    day_of_week: str | None = None,
    special_event: int | None = None,
) -> str:
    """Generate a concise, evidence-based Markdown waste-reduction report."""
    df = load_dataframe()
    summary = get_summary(
        df,
        start_date=start_date,
        end_date=end_date,
        category=category,
        day_of_week=day_of_week,
        special_event=special_event,
    )
    eda = get_eda_payload(
        df,
        start_date=start_date,
        end_date=end_date,
        category=category,
        day_of_week=day_of_week,
        special_event=special_event,
    )

    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    filter_desc = (
        f"start_date={start_date or 'all'}, end_date={end_date or 'all'}, "
        f"category={category or 'all'}, day_of_week={day_of_week or 'all'}, "
        f"special_event={special_event if special_event is not None else 'all'}"
    )

    lines = [
        "# WasteLess — Cafeteria Food Waste Summary Report",
        "",
        f"- **Generated:** {generated_at}",
        f"- **Active Filters:** `{filter_desc}`",
        f"- **Data Source:** `data/processed/cleaned_food_waste.csv` (Kaggle *Messy Food Waste Prediction Dataset*)",
        "",
        "> **Labeling Note:** All metrics below are **Measured** directly from cleaned historical records. "
        "Recommendations are **Operational Guidance** — not food-safety certification.",
        "",
        "## 1. Key Measured KPIs",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| Service Days (`n`) | `{summary['record_count']}` |",
        f"| Date Range | `{summary['date_min']}` to `{summary['date_max']}` |",
        f"| Total Measured Waste | `{summary['total_waste_kg']} kg` |",
        f"| Mean Daily Waste | `{summary['avg_waste_kg']} kg` |",
        f"| Median Daily Waste | `{summary['median_waste_kg']} kg` |",
        f"| Min / Max Daily Waste | `{summary['min_waste_kg']} kg` / `{summary['max_waste_kg']} kg` |",
        f"| Total Meals Served | `{summary['total_meals_served']:,}` |",
        f"| Mean Waste per Meal | `{summary['avg_waste_per_meal_kg']} kg/meal` |",
        f"| Special Event Days | `{summary['special_event_days']}` |",
        f"| High-Volume Outlier Days (`>500` meals) | `{summary['high_volume_outlier_days']}` |",
        "",
        "## 2. Breakdown by Dominant Waste Category *(Measured, EDA-Only)*",
        "",
        "| Category | Days | Total Waste (kg) | Mean (kg/day) | Median (kg/day) |",
        "|---|---:|---:|---:|---:|",
    ]
    for row in eda["by_category"]:
        lines.append(
            f"| {row['category']} | {row['record_count']} | {row['total_waste_kg']} | "
            f"{row['avg_waste_kg']} | {row['median_waste_kg']} |"
        )

    lines.extend([
        "",
        "## 3. Special Event vs. Regular Day *(Measured)*",
        "",
        "| Day Type | Days | Total Waste (kg) | Mean (kg/day) | Mean Waste/Meal (kg) |",
        "|---|---:|---:|---:|---:|",
    ])
    for row in eda["by_special_event"]:
        lines.append(
            f"| {row['label']} | {row['record_count']} | {row['total_waste_kg']} | "
            f"{row['avg_waste_kg']} | {row['avg_waste_per_meal_kg']} |"
        )

    lines.extend([
        "",
        "## 4. Evidence-Based Recommendations *(Guidance)*",
        "",
        "1. **Focus portion planning on high-frequency categories:** Monitor the highest-total category "
        "(e.g., `Meat` accounts for the largest share of overall waste days) using smaller batch cooking "
        "and closer pre-service headcounts.",
        "2. **Tighten special-event buffers:** Special event days show notably higher average waste and "
        "waste per meal than regular days. Use RSVP/attendance caps and staggered replenishment trays.",
        "3. **Audit high-volume spike days (`>500` meals):** Investigate whether extreme volume rows reflect "
        "real campus-wide banquets or data-entry scaling errors before basing procurement targets on them.",
        "4. **Follow authoritative food-safety guidance:** Store and cool leftovers promptly in accordance "
        "with USDA FSIS safe temperature guidelines. *This report is not food-safety certification.*",
        "",
        "## 5. Dataset Limitations",
        "",
        "- `prepared_food_kg`, `leftover_kg`, and `consumed_kg` are not provided, so true waste percentage "
        "(`leftover / prepared`) cannot be computed.",
        "- `meal_period` and `location` are not present in this dataset.",
        "",
    ])
    return "\n".join(lines)


def build_report_csv(
    start_date: str | None = None,
    end_date: str | None = None,
    category: str | None = None,
    day_of_week: str | None = None,
    special_event: int | None = None,
) -> str:
    """Generate a downloadable CSV of the filtered records."""
    df = load_dataframe()
    filtered = apply_filters(
        df,
        start_date=start_date,
        end_date=end_date,
        category=category,
        day_of_week=day_of_week,
        special_event=special_event,
    ).sort_values("date")

    buffer = io.StringIO()
    cols = [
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
    ]
    export_cols = [c for c in cols if c in filtered.columns]
    writer = csv.writer(buffer)
    writer.writerow(export_cols)
    for row in filtered[export_cols].itertuples(index=False, name=None):
        writer.writerow(["" if v != v else v for v in row])
    return buffer.getvalue()
