from app.services import ai_service
from app.services.patent_service import patent_index
from app.core.logging_config import logger


def find_similar_patents(idea_text: str, top_k: int = 10) -> list:
    """
    Full retrieval pipeline:
    1. Convert idea into embedding
    2. Search FAISS index
    3. Explain relevance of each matched patent
    """

    query_embedding = ai_service.generate_embedding(idea_text)

    raw_matches = patent_index.search(
        query_embedding,
        top_k=top_k
    )

    enriched = []

    for match in raw_matches:
        try:
            explanation = ai_service.explain_relevance(
                idea_text,
                match["title"],
                match["abstract"]
            )

        except Exception as e:
            logger.warning(
                f"Explanation generation failed for {match.get('publication_number')}: {e}"
            )

            explanation = {
                "why_relevant": "Semantically similar based on vector search.",
                "matching_concepts": [],
                "key_differences": "Not available."
            }

        enriched.append({
            **match,
            **explanation
        })

    return enriched
