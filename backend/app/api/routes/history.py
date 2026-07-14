import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.models.database import get_db
from app.models.db_models import SearchHistory
from app.schemas.search import HistoryItem, SearchResponse, NoveltyReport
from app.schemas.patent import PatentMatch

router = APIRouter(prefix="/api/history", tags=["history"])


@router.get("", response_model=list[HistoryItem])
def list_history(limit: int = 20, db: Session = Depends(get_db)):
    rows = db.query(SearchHistory).order_by(
        desc(SearchHistory.created_at)).limit(limit).all()
    return [
        HistoryItem(
            id=r.id,
            created_at=r.created_at.isoformat(),
            idea_text=r.idea_text,
            novelty_score=r.novelty_score,
            risk_level=r.risk_level,
        )
        for r in rows
    ]


@router.get("/{search_id}", response_model=SearchResponse)
def get_history_item(search_id: int, db: Session = Depends(get_db)):
    row = db.query(SearchHistory).filter(SearchHistory.id == search_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Search not found")

    data = json.loads(row.results_json)
    return SearchResponse(
        search_id=row.id,
        idea_text=row.idea_text,
        extracted_keywords=data["extracted_keywords"],
        extracted_concepts=data["extracted_concepts"],
        optimized_query=data["optimized_query"],
        matches=[PatentMatch(**m) for m in data["matches"]],
        novelty_report=NoveltyReport(**data["novelty_report"]),
    )


@router.delete("/{search_id}")
def delete_history_item(search_id: int, db: Session = Depends(get_db)):
    row = db.query(SearchHistory).filter(SearchHistory.id == search_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Search not found")
    db.delete(row)
    db.commit()
    return {"deleted": search_id}
