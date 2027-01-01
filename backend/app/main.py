"""WasteLess FastAPI application entrypoint.

Mounts Partner B's core routers (`health`, `summary`, `data`, `eda`, `report`)
and automatically mounts Partner A's routers (`predict`, `rag`) once merged so
parallel Phase 3 branches integrate cleanly without merge conflicts.
"""

from __future__ import annotations

import importlib
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.routers import data, eda, health, report, summary

logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        description=(
            "Backend API for WasteLess — Cafeteria Food Waste Intelligence. "
            "Provides live dataset KPIs, filtering, EDA payloads, downloadable reports, "
            "ML waste estimates, and grounded RAG guidance."
        ),
    )

    default_vercel_origins = [
        "https://wasteless-food-waste-intelligence-git-main-zaeem21.vercel.app",
        "http://localhost:5173",
    ]
    allow_origins = list(dict.fromkeys([*settings.cors_origins, *default_vercel_origins]))

    app.add_middleware(
        CORSMiddleware,
        allow_origins=allow_origins,
        allow_origin_regex=r"https://.*\.vercel\.app",
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Partner B core routers
    app.include_router(health.router)
    app.include_router(summary.router)
    app.include_router(data.router)
    app.include_router(eda.router)
    app.include_router(report.router)

    # Partner A routers (mounted cleanly when present on main)
    for optional_module in ("app.routers.predict", "app.routers.rag"):
        try:
            mod = importlib.import_module(optional_module)
            if hasattr(mod, "router"):
                app.include_router(mod.router)
                logger.info("Mounted optional router: %s", optional_module)
        except ModuleNotFoundError:
            logger.info("Optional router not yet present: %s", optional_module)

    @app.get("/", tags=["root"])
    def root() -> dict:
        return {
            "service": settings.app_name,
            "docs_url": "/docs",
            "health_url": "/health",
        }

    return app


app = create_app()
