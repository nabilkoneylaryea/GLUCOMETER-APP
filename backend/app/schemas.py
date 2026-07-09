from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


ConfidenceLevel = Literal["high", "medium", "low"]
GlCategory = Literal["low", "moderate", "high"]


class MealItemInput(BaseModel):
    name: str = Field(..., min_length=1)
    carbs_g: float | None = Field(default=None, ge=0)
    fiber_g: float = Field(default=0, ge=0)
    fat_g: float = Field(default=0, ge=0)
    portion_g: float = Field(default=100, gt=0)
    gi: int | None = Field(default=None, ge=0, le=100)


class MealAssumptions(BaseModel):
    cooking_method: str = "raw"
    ripeness: str = "ripe"
    vinegar_added: bool = False
    whole_vs_processed: str = "whole"


class TextAnalyzeRequest(BaseModel):
    meal: str = Field(..., min_length=1)
    assumptions: MealAssumptions = Field(default_factory=MealAssumptions)


class ManualAnalyzeRequest(BaseModel):
    items: list[MealItemInput] = Field(..., min_length=1)
    assumptions: MealAssumptions = Field(default_factory=MealAssumptions)


class Confidence(BaseModel):
    level: ConfidenceLevel
    reasons: list[str]


class ExplanationStep(BaseModel):
    label: str
    detail: str
    effect: str | None = None


class MealItemResult(BaseModel):
    name: str
    matched_food: str | None
    base_gi: int
    adjusted_gi: float
    carbs_g: float
    net_carbs_g: float
    fiber_g: float
    fat_g: float
    portion_g: float
    glycemic_load: float
    gl_category: GlCategory
    confidence: Confidence
    explanation: list[ExplanationStep]


class MealAnalysisResponse(BaseModel):
    id: int | None = None
    created_at: datetime | None = None
    source: Literal["text", "manual", "photo"]
    meal_label: str
    items: list[MealItemResult]
    total_glycemic_load: float
    overall_category: GlCategory
    estimated_glucose_rise_mgdl: dict[str, float]
    confidence: Confidence
    explanation: list[ExplanationStep]
    safety_note: str


class FeedbackRequest(BaseModel):
    analysis_id: int | None = None
    meal_label: str = Field(..., min_length=1)
    predicted_min_mgdl: float | None = None
    predicted_max_mgdl: float | None = None
    observed_delta_mgdl: float
    minutes_after_meal: int = Field(default=60, ge=0)
    notes: str | None = None


class FeedbackRecord(FeedbackRequest):
    id: int
    created_at: datetime

