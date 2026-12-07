"""Pydantic request and response schemas for the TholNalam API."""

from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field


class PredictionItem(BaseModel):
    """Single predicted condition with model confidence percentage."""

    model_config = ConfigDict(populate_by_name=True)

    class_name: str = Field(..., alias="class", description="Exact DermNet class label.")
    confidence: float = Field(..., ge=0.0, le=100.0, description="Confidence percentage (0-100).")


class HealthResponse(BaseModel):
    """Server health and readiness status."""

    status: str
    model_loaded: bool
    model_name: Optional[str] = None
    classes: int = 0
    gemini_enabled: bool = False
    gemini_model: Optional[str] = None


class AnalyzeResponse(BaseModel):
    """Response returned by POST /api/analyze."""

    success: bool
    predicted_class: str
    confidence: float = Field(..., ge=0.0, le=100.0)
    confidence_level: str
    is_uncertain: bool
    uncertainty_reason: Optional[str] = None
    top_predictions: List[PredictionItem]
    model_name: str
    disclaimer: str


class ExplainTopPrediction(BaseModel):
    """Minimal non-sensitive prediction context passed to /api/explain."""

    class_name: str = Field(..., min_length=1, max_length=200)
    confidence: float = Field(..., ge=0.0, le=100.0)


class ExplainRequest(BaseModel):
    """Request payload for POST /api/explain (no images or personal info)."""

    predicted_class: str = Field(..., min_length=1, max_length=200)
    confidence: float = Field(..., ge=0.0, le=100.0)
    is_uncertain: bool = False
    top_predictions: Optional[List[ExplainTopPrediction]] = Field(default=None, max_length=3)


class EducationalExplanation(BaseModel):
    """Structured educational guidance returned by Gemini."""

    overview: str
    common_visual_features: str
    uncertainty_note: str
    when_to_see_doctor: str
    general_skin_care_tips: List[str]


class ExplainResponse(BaseModel):
    """Response returned by POST /api/explain."""

    success: bool
    available: bool
    model_used: Optional[str] = None
    predicted_class: str
    explanation: Optional[EducationalExplanation] = None
    message: Optional[str] = None
    disclaimer: str
