import base64
import time

import httpx
import numpy as np

from app.core.config import settings
from app.core.logging_config import logger
from app.services import ai_service
from app.utils.exceptions import PatentIndexNotFoundError


class _TokenManager:
    """Caches the EPO OPS OAuth2 bearer token and refreshes it automatically
    before it expires (tokens last ~20 minutes)."""

    def __init__(self):
        self._token = None
        self._expires_at = 0

    def get_token(self) -> str:
        if self._token and time.time() < self._expires_at - 60:
            return self._token

        credentials = f"{settings.epo_ops_consumer_key}:{settings.epo_ops_consumer_secret}"
        encoded = base64.b64encode(credentials.encode()).decode()

        response = httpx.post(
            settings.epo_ops_auth_url,
            headers={
                "Authorization": f"Basic {encoded}",
                "Content-Type": "application/x-www-form-urlencoded",
            },
            data={"grant_type": "client_credentials"},
            timeout=15,
        )
        response.raise_for_status()
        data = response.json()
        self._token = data["access_token"]
        self._expires_at = time.time() + int(data.get("expires_in", 1200))
        return self._token


_token_manager = _TokenManager()


# ---------------------------------------------------------------------------
# EPO OPS response parsing helpers — text sits under "$", XML attributes
# under "@name". Anything that can appear as either one item or a list in
# XML gets normalized to always-a-list via _as_list().
# ---------------------------------------------------------------------------

def _as_list(value):
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def _text(value):
    if value is None:
        return None
    if isinstance(value, dict):
        return value.get("$")
    if isinstance(value, str):
        return value
    return None


def _pick_localized(nodes, lang="en"):
    items = _as_list(nodes)
    if not items:
        return None
    for item in items:
        if isinstance(item, dict) and item.get("@lang") == lang:
            return _text(item)
    return _text(items[0])


def _extract_names(biblio: dict, plural_key: str, singular_key: str, name_field: str) -> list:
    parties = biblio.get("parties", {}) or {}
    role_block = parties.get(plural_key, {}) or {}
    entries = _as_list(role_block.get(singular_key))
    preferred = [e for e in entries if e.get(
        "@data-format") == "epodoc"] or entries
    names, seen = [], set()
    for e in preferred:
        name = _text((e.get(name_field) or {}).get("name"))
        if name and name not in seen:
            names.append(name)
            seen.add(name)
    return names


def _parse_document(exchange_doc: dict) -> dict:
    biblio = exchange_doc.get("bibliographic-data", {}) or {}

    pub_ref = biblio.get("publication-reference", {}) or {}
    doc_ids = _as_list(pub_ref.get("document-id"))
    docdb = next((d for d in doc_ids if d.get("@document-id-type")
                 == "docdb"), doc_ids[0] if doc_ids else {})

    country = _text(docdb.get("country")) or exchange_doc.get("@country")
    doc_number = _text(docdb.get("doc-number")
                       ) or exchange_doc.get("@doc-number")
    kind = _text(docdb.get("kind")) or exchange_doc.get("@kind")
    raw_date = _text(docdb.get("date"))
    publication_date = f"{raw_date[:4]}-{raw_date[4:6]}-{raw_date[6:8]}" if raw_date and len(
        raw_date) == 8 else None

    publication_number = f"{country}{doc_number}{kind}" if country and doc_number else None

    title = _pick_localized(biblio.get("invention-title")) or "Untitled"

    applicants = _extract_names(
        biblio, "applicants", "applicant", "applicant-name")
    inventors = _extract_names(
        biblio, "inventors", "inventor", "inventor-name")

    cpc_label = None
    classifications = _as_list(
        (biblio.get("patent-classifications") or {}).get("patent-classification"))
    if classifications:
        c = classifications[0]
        section = _text(c.get("section")) or ""
        cls = _text(c.get("class")) or ""
        subclass = _text(c.get("subclass")) or ""
        main_group = _text(c.get("main-group")) or ""
        subgroup = _text(c.get("subgroup")) or ""
        if section and cls and subclass:
            cpc_label = f"{section}{cls}{subclass} {main_group}/{subgroup}".strip()

    abstract_text = None
    for a in _as_list(exchange_doc.get("abstract")):
        if not isinstance(a, dict):
            continue
        texts = [_text(p) for p in _as_list(a.get("p")) if _text(p)]
        if texts:
            abstract_text = " ".join(texts)
            if a.get("@lang") == "en":
                break

    if country and doc_number and kind:
        source_url = (
            f"https://worldwide.espacenet.com/publicationDetails/biblio"
            f"?CC={country}&NR={doc_number}{kind}&KC={kind}&FT=D"
        )
    else:
        source_url = None

    return {
        "publication_number": publication_number or "UNKNOWN",
        "patent_number": publication_number,
        "title": title,
        "abstract": abstract_text or "",
        # would need the application-reference block — skipped for now, not critical
        "filing_date": None,
        "publication_date": publication_date,
        "inventors": "; ".join(inventors) if inventors else None,
        # not in the schema yet — see note below
        "applicants": "; ".join(applicants) if applicants else None,
        "cpc_label": cpc_label,
        "source_url": source_url,
    }


def _build_cql_query(keywords: list, max_terms: int = 6) -> str:
    terms = [k for k in (keywords or []) if k][:max_terms]
    if not terms:
        return None
    clauses = [f'ta="{kw}"' if " " in kw else f"ta={kw}" for kw in terms]
    return " OR ".join(clauses)


class PatentIndex:
    """Live EPO OPS search, re-ranked using our own AI embeddings. Replaces
    the local FAISS index — same public `search()` interface, so nothing
    outside this file changed except passing `keywords` through one extra
    argument in similarity_service.py."""

    def search(self, query_embedding: list, top_k: int = 10, keywords: list = None) -> list:
        query = _build_cql_query(keywords)
        if not query:
            logger.warning(
                "No keywords available to build an EPO OPS query; returning no matches.")
            return []

        token = _token_manager.get_token()
        url = f"{settings.epo_ops_base_url}/published-data/search/biblio,abstract"

        try:
            response = httpx.get(
                url,
                headers={"Authorization": f"Bearer {token}",
                         "Accept": "application/json"},
                params={"q": query, "Range": "1-25"},
                timeout=30,
            )
            response.raise_for_status()
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                return []  # EPO returns 404 for zero-result searches, not a real error
            logger.error(
                f"EPO OPS search failed: {e.response.status_code} - {e.response.text[:300]}")
            raise PatentIndexNotFoundError(
                f"EPO OPS search failed: {e.response.status_code}")

        data = response.json()
        try:
            search_result = data["ops:world-patent-data"]["ops:biblio-search"]["ops:search-result"]
            exchange_docs = _as_list(search_result.get("exchange-documents"))
        except (KeyError, TypeError):
            logger.warning(
                "Unexpected EPO OPS response shape; returning no matches.")
            return []

        candidates = []
        for doc_wrapper in exchange_docs:
            exchange_doc = doc_wrapper.get("exchange-document")
            if exchange_doc:
                parsed = _parse_document(exchange_doc)
                if parsed["abstract"]:
                    candidates.append(parsed)

        if not candidates:
            return []

        candidate_texts = [
            f"{c['title']}. {c['abstract']}" for c in candidates]
        candidate_embeddings = ai_service.generate_embeddings_batch(
            candidate_texts, batch_size=len(candidate_texts))

        query_vec = np.array(query_embedding, dtype="float32")
        query_vec = query_vec / (np.linalg.norm(query_vec) + 1e-10)

        for candidate, emb in zip(candidates, candidate_embeddings):
            cand_vec = np.array(emb, dtype="float32")
            cand_vec = cand_vec / (np.linalg.norm(cand_vec) + 1e-10)
            candidate["similarity_score"] = float(np.dot(query_vec, cand_vec))

        candidates.sort(key=lambda c: c["similarity_score"], reverse=True)
        return candidates[:top_k]


patent_index = PatentIndex()
