"""KPI summary and filter-options endpoints (`/api/summary`, `/api/filters`)."""

from __future__ import annotations

from fastapi import APIRouter, Query

from app.services.analytics import get_filters, get_summary

router = APIRouter(prefix="/api", tags=["summary"])


@router.get("/summary")
def read_summary(
    start_date: str | None = Query(default=None, description="Inclusive start date (YYYY-MM-DD)"),
    end_date: str | None = Query(default=None, description="Inclusive end date (YYYY-MM-DD)"),
    category: str | None = Query(default=None, description="Dominant waste_category filter"),
    day_of_week: str | None = Query(default=None, description="Day name (Monday..Sunday) or index (0..6)"),
    special_event: int | None = Query(default=None, ge=0, le=1, description="0=Regular Day, 1=Special Event"),
) -> dict:
    """Return live KPI summary calculated directly from cleaned_food_waste.csv."""
    return get_summary(
        start_date=start_date,
        end_date=end_date,
        category=category,
        day_of_week=day_of_week,
        special_event=special_event,
    )


@router.get("/filters")
def read_filters() -> dict:
    """Return unique filter values and date range for dashboard controls."""
    return get_filters()
