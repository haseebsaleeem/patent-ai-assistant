from app.services import ai_service


def build_novelty_report(idea_text: str, matches: list) -> dict:
    """
    Produce the final novelty verdict.

    Handles:
    - No matching patents found
    - AI-based assessment from retrieved matches
    """

    if not matches:
        return {
            "novelty_score": 95.0,
            "risk_level": "LOW",
            "closest_prior_art": None,
            "innovation_areas": [
                "No closely related prior art was found in the searched corpus."
            ],
            "summary": (
                "No sufficiently similar patents were found in the searched corpus. "
                "This idea appears novel relative to the available data, although a "
                "professional prior-art search across broader patent databases is "
                "recommended before filing."
            ),
        }

    return ai_service.generate_novelty_report(
        idea_text,
        matches
    )
