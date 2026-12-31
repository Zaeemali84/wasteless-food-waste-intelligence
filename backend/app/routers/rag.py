"""RAG Assistant FastAPI router (Partner A — Phase 3).

Mount in backend/app/main.py with:
    from app.routers import rag
    app.include_router(rag.router)
"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.rag_service import DISCLAIMER, answer_question

router = APIRouter(prefix="/api", tags=["assistant"])


class AssistantRequest(BaseModel):
    question: str = Field(..., min_length=2, max_length=1000, description="User question for the RAG assistant")


class SourceCitation(BaseModel):
    title: str
    source: str
    url: str
    snippet: str


class AssistantResponse(BaseModel):
    answer: str
    sources: list[SourceCitation]
    used_analytics_tool: bool
    insufficient_evidence: bool
    disclaimer: str = DISCLAIMER


@router.post("/assistant", response_model=AssistantResponse)
def assistant(payload: AssistantRequest) -> AssistantResponse:
    """Answer domain & dataset questions using FAISS RAG + deterministic analytics."""
    try:
        result = answer_question(payload.question)
        return AssistantResponse(**result)
    except (FileNotFoundError, RuntimeError) as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Assistant error: {exc}") from exc
