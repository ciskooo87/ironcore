from __future__ import annotations

from typing import List, Optional
from pydantic import BaseModel, Field


class EvidenceModel(BaseModel):
    source_sheet: str
    calculation: str


class FactModel(BaseModel):
    entity: str
    period: str
    view: str
    metric: str
    value: float | int | None
    delta_mom: float | int | None
    delta_yoy: float | int | None
    benchmark: float | int | None
    status: str
    evidence: EvidenceModel
    tags: List[str] = Field(default_factory=list)


class AnalysisItem(BaseModel):
    type: str = Field(description="fact|inference|hypothesis")
    text: str
    confidence: float = Field(ge=0, le=1)
    evidence_refs: List[str] = Field(default_factory=list)


class AnalysisModel(BaseModel):
    period: str
    executive_summary: List[AnalysisItem]
    key_risks: List[AnalysisItem]
    root_causes: List[AnalysisItem]
    recommended_actions: List[AnalysisItem]
    questions_to_management: List[AnalysisItem]
    limitations: List[str]


class AskResponse(BaseModel):
    analysis: AnalysisModel
    repaired: bool = False
    raw_response: Optional[str] = None
