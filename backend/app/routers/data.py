"""Searchable, sortable, paginated records endpoint (`/api/data`)."""

from __future__ import annotations

from fastapi import APIRouter, Query

from app.services.analytics import get_paginated_data

router = APIRouter(prefix="/api", tags=["data"])


@router.get("/data")
def read_data(
    start_date: str | None = Query(default=None),
    end_date: str | None = Query(default=None),
    category: str | None = Query(default=None),
    day_of_week: str | None = Query(default=None),
    special_event: int | None = Query(default=None, ge=0, le=1),
    search: str | None = Query(default=None, description="Case-insensitive text search"),
    sort_by: str = Query(default="date", description="Column name to sort by"),
    sort_dir: str = Query(default="desc", pattern="^(asc|desc)$"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=25, ge=1, le=200),
) -> dict:
    """Return paginated, filtered, searchable records for Explore Data."""
    return get_paginated_data(
        start_date=start_date,
        end_date=end_date,
        category=category,
        day_of_week=day_of_week,
        special_event=special_event,
        search=search,
        sort_by=sort_by,
        sort_dir=sort_dir,
        page=page,
        page_size=page_size,
    )
