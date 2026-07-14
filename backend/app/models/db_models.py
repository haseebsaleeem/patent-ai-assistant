from sqlalchemy import Column, Integer, String, Text, DateTime, Float
from sqlalchemy.sql import func

from app.models.database import Base


class SearchHistory(Base):
    __tablename__ = "search_history"

    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    idea_text = Column(Text, nullable=False)

    keywords_json = Column(Text)     # JSON-encoded list of extracted keywords
    # JSON-encoded list of extracted technical concepts
    concepts_json = Column(Text)

    novelty_score = Column(Float)    # 0-100
    risk_level = Column(String(20))  # LOW / MEDIUM / HIGH
    novelty_summary = Column(Text)

    # full JSON payload: matches + novelty report, for instant reopening
    results_json = Column(Text)
