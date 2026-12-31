"""Aggregated EDA chart datasets endpoint (`/api/eda`)."""

from __future__ import annotations

from fastapi import APIRouter, Query

from app.services.analytics import get_eda_payload

router = APIRouter(prefix="/api", tags=["eda"])


@router.get("/eda")
def read_eda(
    start_date: str | None = Query(default=None),
    end_date: str | None = Query(default=None),
    category: str | None = Query(default=None),
    day_of_week: str | None = Query(default=None),
    special_event: int | None = Query(default=None, ge=0, le=1),
) -> dict:
    """Return filtered trend, category, weekday, event, and correlation payloads."""
    return get_eda_payload(
        start_date=start_date,
        end_date=end_date,
        category=category,
        day_of_week=day_of_week,
        special_event=special_event,
    )
