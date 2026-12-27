"""Pydantic schemas for EcoScan AI API."""

from __future__ import annotations

from typing import Dict, List, Optional

from pydantic import BaseModel, Field


class PredictionItem(BaseModel):
    label: str
    category: str
    confidence: float


class ScanResponse(BaseModel):
    id: str
    image_url: Optional[str] = None
    original_filename: Optional[str] = None
    detected_material: str
    waste_category: str
    confidence: float
    identified: bool
    recyclable: str
    bin_name: str
    bin_color: str
    recycling_info: str
    disposal_instructions: List[str]
    eco_tip: str
    top_predictions: List[PredictionItem] = Field(default_factory=list)
    model_name: str
    scan_ms: int
    created_at: str


class CategoryInfo(BaseModel):
    name: str
    bin_name: str
    bin_color: str
    recyclable: str
    description: str
    recycling_info: str
    disposal_instructions: List[str]
    eco_tip: str
    examples: List[str]


class ContactCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    email: str = Field(..., min_length=3, max_length=180)
    subject: Optional[str] = Field(default="General Inquiry", max_length=200)
    message: str = Field(..., min_length=3, max_length=3000)


class StatsResponse(BaseModel):
    total_scans: int
    dry_waste_count: int
    wet_waste_count: int
    e_waste_count: int
    hazardous_count: int
    unknown_count: int
    avg_confidence: float
    identified_rate: float
    category_counts: Dict[str, int]
    database_backend: str
