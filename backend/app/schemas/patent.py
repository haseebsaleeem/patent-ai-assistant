from pydantic import BaseModel
from typing import List, Optional


class PatentBase(BaseModel):
    publication_number: str
    patent_number: Optional[str] = None
    title: str
    abstract: str
    filing_date: Optional[str] = None
    publication_date: Optional[str] = None
    inventors: Optional[str] = None
    cpc_label: Optional[str] = None
    source_url: Optional[str] = None


class PatentMatch(PatentBase):
    """A single retrieved patent, enriched with AI-generated relevance analysis."""
    similarity_score: float
    why_relevant: str
    matching_concepts: List[str]
    key_differences: str
