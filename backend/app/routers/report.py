"""Downloadable waste-reduction report endpoint (`/api/report/download`)."""

from __future__ import annotations

from fastapi import APIRouter, Query
from fastapi.responses import PlainTextResponse

from app.services.report_service import build_report_csv, build_report_markdown

router = APIRouter(prefix="/api", tags=["report"])


@router.get("/report/download")
def download_report(
    format: str = Query(default="md", pattern="^(md|csv)$", description="Export format: md or csv"),
    start_date: str | None = Query(default=None),
    end_date: str | None = Query(default=None),
    category: str | None = Query(default=None),
    day_of_week: str | None = Query(default=None),
    special_event: int | None = Query(default=None, ge=0, le=1),
) -> PlainTextResponse:
    """Download filtered WasteLess summary report in Markdown or CSV format."""
    if format == "csv":
        content = build_report_csv(
            start_date=start_date,
            end_date=end_date,
            category=category,
            day_of_week=day_of_week,
            special_event=special_event,
        )
        return PlainTextResponse(
            content=content,
            media_type="text/csv",
            headers={"Content-Disposition": 'attachment; filename="wasteless_report.csv"'},
        )

    content = build_report_markdown(
        start_date=start_date,
        end_date=end_date,
        category=category,
        day_of_week=day_of_week,
        special_event=special_event,
    )
    return PlainTextResponse(
        content=content,
        media_type="text/markdown",
        headers={"Content-Disposition": 'attachment; filename="wasteless_report.md"'},
    )
