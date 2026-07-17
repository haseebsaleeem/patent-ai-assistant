import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.models.database import get_db
from app.models.db_models import SearchHistory
from app.schemas.search import SearchRequest, SearchResponse, NoveltyReport
from app.schemas.patent import PatentMatch
from app.services import ai_service, similarity_service, novelty_service
from app.core.logging_config import logger
from app.utils.exceptions import PatentAIException
from app.utils.json_utils import json_safe_default

router = APIRouter(prefix="/api/search", tags=["search"])


@router.post("", response_model=SearchResponse)
def search_patents(payload: SearchRequest, db: Session = Depends(get_db)):
    try:
        logger.info(f"New search request: {payload.idea_text[:80]}...")

        concepts = ai_service.extract_concepts(payload.idea_text)
        matches = similarity_service.find_similar_patents(
            payload.idea_text, top_k=payload.top_k, keywords=concepts.get("keywords", []))
        print("\nFIRST MATCH:")
        print(matches[0])
        print(type(matches[0]["publication_number"]))
        print(matches[0]["publication_number"])

        novelty = novelty_service.build_novelty_report(
            payload.idea_text, matches)

        history_entry = SearchHistory(
            idea_text=payload.idea_text,
            keywords_json=json.dumps(concepts.get(
                "keywords", []), default=json_safe_default),
            concepts_json=json.dumps(concepts.get(
                "technical_concepts", []), default=json_safe_default),
            novelty_score=novelty.get("novelty_score"),
            risk_level=novelty.get("risk_level"),
            novelty_summary=novelty.get("summary"),
            results_json=json.dumps({
                "extracted_keywords": concepts.get("keywords", []),
                "extracted_concepts": concepts.get("technical_concepts", []),
                "optimized_query": concepts.get("optimized_query", ""),
                "matches": matches,
                "novelty_report": novelty,
            }, default=json_safe_default),
        )
        db.add(history_entry)
        db.commit()
        db.refresh(history_entry)

        return SearchResponse(
            search_id=history_entry.id,
            idea_text=payload.idea_text,
            extracted_keywords=concepts.get("keywords", []),
            extracted_concepts=concepts.get("technical_concepts", []),
            optimized_query=concepts.get("optimized_query", ""),
            matches=[PatentMatch(**m) for m in matches],
            novelty_report=NoveltyReport(**novelty),
        )
    except PatentAIException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.exception("Unexpected error during search")
        raise HTTPException(
            status_code=500, detail=f"Internal error: {str(e)}")
