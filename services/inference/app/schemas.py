"""Pydantic schemas for PhishLens internal inference API."""

from typing import List, Optional
from pydantic import BaseModel, Field


class PredictRequest(BaseModel):
    text: str = Field(..., min_length=3, max_length=10000)


class ModelInfoResponse(BaseModel):
    model_version: str
    model_loaded: bool
    threshold: float
    model_type: str


class PredictResponse(BaseModel):
    label: str
    probability: float
    threshold: float
    model_version: str
    text_score: float
    url_score: Optional[float]
    combined_score: float
    risk_band: str
    suspicious_phrases: List[str]
