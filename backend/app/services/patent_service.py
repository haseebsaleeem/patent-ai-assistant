import os
import faiss
import numpy as np
import pandas as pd

from app.core.config import settings
from app.core.logging_config import logger
from app.utils.exceptions import PatentIndexNotFoundError


def _clean_text(value):
    """Cast a pandas/numpy scalar to a native Python str (or None), so it's
    always safely JSON-serializable downstream."""
    if value is None or pd.isna(value):
        return None
    return str(value)


class PatentIndex:
    """Lazy-loaded wrapper around the FAISS index + patent metadata built by scripts/build_embeddings.py."""

    def __init__(self):
        self.index = None
        self.metadata = None
        self.ids = None
        self._loaded = False

    def load(self):
        if self._loaded:
            return

        if not os.path.exists(settings.faiss_index_path) or not os.path.exists(settings.patent_corpus_processed):
            raise PatentIndexNotFoundError(
                "Patent index not found. Run scripts/build_embeddings.py first (see Step 3)."
            )

        logger.info("Loading FAISS index and patent metadata into memory...")
        self.index = faiss.read_index(settings.faiss_index_path)
        self.ids = np.load(settings.faiss_ids_path, allow_pickle=True)
        self.metadata = pd.read_parquet(
            settings.patent_corpus_processed).set_index("row_id")
        self._loaded = True
        logger.info(f"Patent index ready: {self.index.ntotal} patents.")

    def search(self, query_embedding: list, top_k: int = 10) -> list:
        self.load()

        query_vec = np.array([query_embedding], dtype="float32")
        faiss.normalize_L2(query_vec)

        scores, indices = self.index.search(query_vec, top_k)

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx == -1:
                continue
            row_id = self.ids[idx]
            row = self.metadata.loc[row_id]

            publication_number = (
                _clean_text(row.get("publication_number"))
                or _clean_text(row.get("patent_number"))
                or f"UNKNOWN-{row_id}"
            )

            results.append({
                "publication_number": publication_number,
                "patent_number": _clean_text(row.get("patent_number")),
                "title": _clean_text(row.get("title")) or "Untitled",
                "abstract": _clean_text(row.get("abstract")) or "",
                "filing_date": _clean_text(row.get("filing_date")),
                "publication_date": _clean_text(row.get("date_published")),
                "inventors": _clean_text(row.get("inventors")),
                "cpc_label": _clean_text(row.get("cpc_label")),
                "source_url": _clean_text(row.get("source_url")),
                "similarity_score": float(score),
            })
        return results


# Singleton — this exact name is what similarity_service.py imports.
# If your dataset uses a different metadata column name than "cpc_label"
# (from your earlier "fixed metadata mismatches" pass), update just that
# one key above — everything else in this file can stay as-is.
patent_index = PatentIndex()
