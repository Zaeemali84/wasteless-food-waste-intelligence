"""Prediction and model-info FastAPI router (Partner A — Phase 3).

Mount in backend/app/main.py with:
    from app.routers import predict
    app.include_router(predict.router)
"""

from __future__ import annotations

from typing import Literal, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.ml_service import get_model_info, predict_waste

router = APIRouter(prefix="/api", tags=["predictions"])


class PredictionRequest(BaseModel):
    """Strictly limited to features accepted by the trained ML pipeline.

    Excluded on purpose: waste_category (potential post-hoc leakage) and
    waste_per_meal_kg (derived directly from target).
    """

    meals_served: int = Field(..., gt=0, description="Planned/expected meals served (> 0)")
    kitchen_staff: int = Field(..., gt=0, description="Scheduled kitchen staff count (> 0)")
    temperature_C: Optional[float] = Field(
        default=None,
        description="Ambient temperature in Celsius (optional; median-imputed if omitted)",
    )
    humidity_percent: float = Field(..., ge=0.0, le=100.0, description="Relative humidity (%)")
    day_of_week: int = Field(..., ge=0, le=6, description="0=Monday .. 6=Sunday")
    special_event: Literal[0, 1] = Field(..., description="1 if special event, else 0")
    past_waste_kg: float = Field(..., ge=0.0, description="Prior recorded waste in kg")
    staff_experience: Literal["Beginner", "Intermediate", "Expert", "Unknown"] = Field(
        default="Unknown",
        description="Standardized staff experience level",
    )


class PredictionResponse(BaseModel):
    predicted_waste_kg: float
    raw_prediction_kg: float
    was_clipped: bool
    label: str = "model_estimate"
    warning: Optional[str] = None
    inputs_used: dict
    disclaimer: str


@router.get("/model-info")
def model_info() -> dict:
    """Return model metadata, leakage audit notes, and chronological test metrics."""
    try:
        return get_model_info()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.post("/predict", response_model=PredictionResponse)
def predict(payload: PredictionRequest) -> PredictionResponse:
    """Estimate food_waste_kg using the trained Scikit-learn Linear Regression pipeline."""
    try:
        result = predict_waste(payload.model_dump())
        return PredictionResponse(**result)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {exc}") from exc
