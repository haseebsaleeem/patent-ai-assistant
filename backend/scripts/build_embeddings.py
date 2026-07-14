import os

import faiss
import numpy as np
import pandas as pd

from app.core.config import settings
from app.core.logging_config import logger
from app.services import ai_service


def main():
    logger.info("Loading raw patent corpus...")
    df = pd.read_csv(settings.patent_corpus_raw)
    logger.info(f"Raw rows: {len(df)}")

    df = df.drop_duplicates(subset=["patent_number"])
    df = df.dropna(subset=["title", "abstract", "patent_number"])
    df = df[df["patent_number"].astype(str).str.strip() != ""]
    df = df[df["abstract"].str.len() > 50]

    df = df.reset_index(drop=True)
    df["row_id"] = df.index
    logger.info(f"Cleaned rows: {len(df)}")

    df = df.sample(n=min(200, len(df)), random_state=42).reset_index(drop=True)
    df["row_id"] = df.index
    logger.info(f"Sub-sampled to {len(df)} patents for MVP/demo purposes.")

    texts = (df["title"].fillna("") + ". " +
             df["abstract"].fillna("")).tolist()

    logger.info(
        f"Computing embeddings for {len(texts)} patents via Sentence Transformers (local, no rate limits)...")
    embeddings = ai_service.generate_embeddings_batch(texts, batch_size=100)
    embeddings = np.array(embeddings, dtype="float32")

    logger.info(
        "Normalizing vectors and building FAISS index (cosine similarity via inner product)...")
    faiss.normalize_L2(embeddings)
    dim = embeddings.shape[1]
    index = faiss.IndexFlatIP(dim)
    index.add(embeddings)

    os.makedirs(os.path.dirname(settings.faiss_index_path), exist_ok=True)
    os.makedirs(os.path.dirname(
        settings.patent_corpus_processed), exist_ok=True)

    faiss.write_index(index, settings.faiss_index_path)
    np.save(settings.faiss_ids_path, df["row_id"].values)
    df.to_parquet(settings.patent_corpus_processed, index=False)

    logger.info(f"Done. Indexed {index.ntotal} patents.")
    logger.info(f"FAISS index -> {settings.faiss_index_path}")
    logger.info(f"Metadata parquet -> {settings.patent_corpus_processed}")


if __name__ == "__main__":
    main()
