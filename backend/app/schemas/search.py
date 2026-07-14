from pydantic import BaseModel, Field
from typing import List, Optional

from app.schemas.patent import PatentMatch


class SearchRequest(BaseModel):
    idea_text: str = Field(..., min_length=20, max_length=5000)
    top_k: int = Field(default=10, ge=1, le=30)


class NoveltyReport(BaseModel):
    novelty_score: float
    risk_level: str
    closest_prior_art: Optional[str] = None
    innovation_areas: List[str]
    summary: str


class SearchResponse(BaseModel):
    search_id: int
    idea_text: str
    extracted_keywords: List[str]
    extracted_concepts: List[str]
    optimized_query: str
    matches: List[PatentMatch]
    novelty_report: NoveltyReport


class HistoryItem(BaseModel):
    id: int
    created_at: str
    idea_text: str
    novelty_score: Optional[float] = None
    risk_level: Optional[str] = None
