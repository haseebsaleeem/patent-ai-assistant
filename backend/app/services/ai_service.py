# isort: skip_file
from app.utils.exceptions import AIServiceError
from app.core.logging_config import logger
from app.core.config import settings
from tenacity import retry, stop_after_attempt, wait_exponential
from sentence_transformers import SentenceTransformer
from groq import Groq
import torch
import time
import json
import os

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")

os.environ.setdefault("OMP_NUM_THREADS", str(os.cpu_count() or 4))
os.environ.setdefault("MKL_NUM_THREADS", str(os.cpu_count() or 4))


torch.set_num_threads(os.cpu_count() or 4)

groq_client = Groq(api_key=settings.groq_api_key)
LLM_MODEL = settings.llm_model

logger.info(f"Loading embedding model '{settings.embedding_model}'...")
_embedding_model = SentenceTransformer(settings.embedding_model)
_embedding_model.max_seq_length = 128

if hasattr(_embedding_model, "get_embedding_dimension"):
    EMBED_DIM = _embedding_model.get_embedding_dimension()
else:
    EMBED_DIM = _embedding_model.get_sentence_embedding_dimension()

logger.info(f"Embedding model loaded. Vector dimension: {EMBED_DIM}")


# ---------------------------------------------------------------------------
# Embeddings — Sentence Transformers, fully local, no API calls
# ---------------------------------------------------------------------------

def generate_embedding(text: str) -> list:
    """Generate a single embedding vector — used at query time for the user's idea."""
    vector = _embedding_model.encode(text, convert_to_numpy=True)
    return vector.tolist()


def generate_embeddings_batch(texts: list, batch_size: int = 2000, delay_seconds: float = 0.0) -> list:
    total = len(texts)

    # Below this size, multiprocessing overhead costs more than it saves —
    # just encode directly in this process.
    if total < 1000:
        vectors = _embedding_model.encode(
            texts, batch_size=64, convert_to_numpy=True, show_progress_bar=False)
        logger.info(f"Embedded {total}/{total} (single-process — small batch)")
        return vectors.tolist()

    all_embeddings = []
    start_time = time.time()

    num_workers = os.cpu_count() or 4
    pool = _embedding_model.start_multi_process_pool(
        target_devices=["cpu"] * num_workers)
    logger.info(f"Started {num_workers} embedding worker processes.")

    try:
        for i in range(0, total, batch_size):
            chunk = texts[i:i + batch_size]
            vectors = _embedding_model.encode_multi_process(
                chunk, pool, batch_size=64)
            all_embeddings.extend(vectors.tolist())

            done = min(i + batch_size, total)
            elapsed = time.time() - start_time
            rate = done / elapsed if elapsed > 0 else 0
            remaining_min = (total - done) / rate / 60 if rate > 0 else 0
            logger.info(
                f"Embedded {done}/{total} | {elapsed/60:.1f} min elapsed | ~{remaining_min:.1f} min remaining")

            if delay_seconds > 0:
                time.sleep(delay_seconds)
    finally:
        _embedding_model.stop_multi_process_pool(pool)

    return all_embeddings


# ---------------------------------------------------------------------------
# Reasoning — Groq (chat completions, JSON mode)
# ---------------------------------------------------------------------------

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10), reraise=True)
def _generate_json(prompt: str) -> dict:
    """Call Groq and parse the response as JSON. Used by every reasoning function below."""
    try:
        response = groq_client.chat.completions.create(
            model=LLM_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "You are a precise patent analysis assistant. Respond only with "
                    "valid JSON — no markdown code fences, no commentary before or after.",
                },
                {"role": "user", "content": prompt},
            ],
            response_format={"type": "json_object"},
            temperature=0.2,
        )
        return json.loads(response.choices[0].message.content)
    except json.JSONDecodeError as e:
        logger.error(f"Groq returned non-JSON response: {e}")
        raise AIServiceError("AI returned an unexpected response format")
    except Exception as e:
        logger.error(f"Groq chat completion failed: {e}")
        raise AIServiceError(f"AI generation failed: {e}")


def extract_concepts(idea_text: str) -> dict:
    """Extract keywords, technical concepts, and an optimized search query from a natural-language idea."""
    prompt = f"""You are a patent search expert. Analyze the following invention/product description
and extract structured information for a prior-art search.

IDEA DESCRIPTION:
\"\"\"{idea_text}\"\"\"

Return ONLY valid JSON with this exact structure, no markdown fences, no extra text:
{{
  "keywords": ["short keyword", "..."],
  "technical_concepts": ["concept phrase", "..."],
  "optimized_query": "a concise search-engine-style query string combining the most important terms"
}}

Rules:
- keywords: 5 to 10 single or two-word terms, lowercase
- technical_concepts: 3 to 6 short phrases describing the core technical mechanisms/components
- optimized_query: plain text, no boolean operators, 8-15 words
"""
    result = _generate_json(prompt)
    result.setdefault("keywords", [])
    result.setdefault("technical_concepts", [])
    result.setdefault("optimized_query", idea_text[:150])
    return result


def explain_relevance(idea_text: str, patent_title: str, patent_abstract: str) -> dict:
    """Explain why one specific patent is relevant to the user's idea, and how it differs."""
    prompt = f"""You are a patent analyst. Compare a new invention idea against one existing patent.

NEW IDEA:
\"\"\"{idea_text}\"\"\"

EXISTING PATENT TITLE: {patent_title}
EXISTING PATENT ABSTRACT: \"\"\"{patent_abstract}\"\"\"

Return ONLY valid JSON, no markdown fences:
{{
  "why_relevant": "1-2 sentence explanation of why this patent is relevant to the idea",
  "matching_concepts": ["shared technical concept", "..."],
  "key_differences": "1-2 sentence explanation of how the new idea differs from this patent"
}}
"""
    result = _generate_json(prompt)
    result.setdefault(
        "why_relevant", "Semantically similar based on vector search.")
    result.setdefault("matching_concepts", [])
    result.setdefault("key_differences", "Not available.")
    return result


def generate_novelty_report(idea_text: str, top_matches: list) -> dict:
    """Produce the final novelty verdict from the top matched patents (with explanations already attached)."""
    matches_summary = "\n".join([
        f"- {m['title']} (similarity: {m['similarity_score']:.0%}): {m['why_relevant']}"
        for m in top_matches[:5]
    ])

    prompt = f"""You are a senior patent analyst producing a novelty assessment.

NEW IDEA:
\"\"\"{idea_text}\"\"\"

TOP MATCHING PRIOR ART:
{matches_summary}

Return ONLY valid JSON, no markdown fences:
{{
  "novelty_score": <number 0-100, higher = more novel/unique>,
  "risk_level": "LOW" | "MEDIUM" | "HIGH",
  "closest_prior_art": "title of the single closest matching patent, or null if none are close",
  "innovation_areas": ["aspect of the idea that appears genuinely novel", "..."],
  "summary": "3-5 sentence overall novelty assessment summarizing findings and risk"
}}

Guidance:
- risk_level HIGH means existing patents closely cover this idea
- risk_level LOW means the idea appears meaningfully novel vs. the matches shown
- Base your assessment only on the prior art listed above, do not assume anything else exists
"""
    result = _generate_json(prompt)
    result.setdefault("novelty_score", 50.0)
    result.setdefault("risk_level", "MEDIUM")
    result.setdefault("closest_prior_art",
                      top_matches[0]["title"] if top_matches else None)
    result.setdefault("innovation_areas", [])
    result.setdefault(
        "summary", "Novelty assessment could not be fully generated.")
    return result
