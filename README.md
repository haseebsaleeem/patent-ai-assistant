# AI Patent Search & Prior Art Assistant

An AI-powered tool that takes a plain-language description of a product or invention idea, understands its underlying technical concepts, searches a patent corpus for similar prior art, and generates an AI-written novelty assessment — similarity scores, relevance explanations, and an overall risk verdict — through a clean web interface.

## What it does

1. **Understands the idea** — extracts keywords, technical concepts, and an optimized search query from a natural-language description using an LLM
2. **Searches for prior art** — runs semantic vector search against a local patent corpus to surface the most similar existing patents
3. **Explains each match** — for every retrieved patent, generates a plain-language explanation of *why* it's relevant and *how* the new idea differs from it
4. **Produces a novelty verdict** — an overall novelty score (0–100), a LOW/MEDIUM/HIGH risk level, the closest prior art, and potential areas of genuine innovation
5. **Remembers past searches** — every search is saved and can be reopened instantly without re-running the analysis

## Architecture

┌─────────────┐      REST API      ┌──────────────────┐
│   React     │ ─────────────────> │     FastAPI       │
│  (Vite +    │ <───────────────── │     Backend        │
│  Tailwind)  │                    └─────────┬──────────┘
└─────────────┘                              │
┌──────────┼──────────────┐
│          │              │
┌────────▼───┐ ┌────▼─────┐ ┌──────▼──────┐
│  Groq LLM  │ │  FAISS    │ │   SQLite    │
│ (reasoning)│ │  (local   │ │  (search    │
│            │ │  vector   │ │  history)   │
│            │ │  search)  │ │             │
└────────────┘ └───────────┘ └─────────────┘

The service layer (`app/services/`) is deliberately isolated by responsibility:
- `ai_service.py` — every call to Groq (reasoning) and Sentence Transformers (embeddings) goes through here
- `patent_service.py` — owns the FAISS index and patent metadata; this is the **only** file that would need to change to swap the local corpus for a commercial patent API later
- `similarity_service.py` / `novelty_service.py` — orchestrate the above into the full search and novelty-analysis pipeline

Routes, schemas, and the database layer never talk to Groq, FAISS, or the corpus directly — only to the services above — which is what keeps the AI stack and data source swappable without touching the API surface or frontend.

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React (Vite), Tailwind CSS, React Router, Axios |
| Backend | FastAPI, Pydantic, SQLAlchemy |
| LLM reasoning | Groq API (`openai/gpt-oss-120b`) |
| Embeddings | Sentence Transformers (`all-MiniLM-L6-v2`), fully local |
| Vector search | FAISS (local, in-process) |
| Database | SQLite (search history) |
| Patent corpus | [HUPD — Harvard USPTO Patent Dataset](https://huggingface.co/datasets/HUPD/hupd) |
| Testing | pytest |

## Project Structure

patent-ai-assistant/
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI entry point
│   │   ├── core/                    # config, logging
│   │   ├── api/routes/              # search.py, history.py
│   │   ├── models/                  # SQLAlchemy models (search history)
│   │   ├── schemas/                 # Pydantic request/response models
│   │   ├── services/                # ai_service, patent_service, similarity_service, novelty_service
│   │   └── utils/                   # custom exceptions
│   ├── scripts/
│   │   ├── fetch_dataset.py         # pulls the HUPD corpus from Hugging Face
│   │   └── build_embeddings.py      # cleans corpus + builds the FAISS index
│   ├── data/
│   │   ├── raw/                     # raw corpus CSV (not committed)
│   │   ├── processed/               # cleaned corpus (parquet)
│   │   └── index/                   # FAISS index files
│   ├── tests/                       # pytest suite
│   └── requirements.txt
└── frontend/
├── src/
│   ├── pages/                   # SearchPage, ResultsPage, HistoryPage
│   ├── components/               # PatentCard, RiskStamp, SimilarityGauge, Layout
│   └── api/client.js             # backend API wrapper
└── package.json

## Getting Started

### Prerequisites
- Python 3.10+
- Node.js 18+
- A free [Groq API key](https://console.groq.com)

### Backend setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Mac/Linux

pip install -r requirements.txt
```

Create `backend/.env` (copy `.env.example` and fill in your key):

GROQ_API_KEY=your_groq_key_here
LLM_MODEL=openai/gpt-oss-120b
EMBEDDING_MODEL=all-MiniLM-L6-v2
DATABASE_URL=sqlite:///./data/app.db
ENVIRONMENT=development
CORS_ORIGINS=http://localhost:5173
PATENT_CORPUS_RAW=data/raw/patents_corpus.csv
PATENT_CORPUS_PROCESSED=data/processed/patents_clean.parquet
FAISS_INDEX_PATH=data/index/patents.faiss
FAISS_IDS_PATH=data/index/patents_ids.npy

Build the patent corpus and vector index (only needed once, or whenever you want to change the corpus size):

```bash
python -m scripts.fetch_dataset
python -m scripts.build_embeddings
```

Run the API:

```bash
uvicorn app.main:app --reload
```

API docs available at `http://localhost:8000/docs`.

### Frontend setup

```bash
cd frontend
npm install
```

Create `frontend/.env`:

VITE_API_BASE_URL=http://localhost:8000

```bash
npm run dev
```

App available at `http://localhost:5173`.

## API Reference

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/search` | Run a full prior-art search on an idea description |
| `GET` | `/api/history` | List past searches |
| `GET` | `/api/history/{id}` | Reopen a specific past search's full report |
| `DELETE` | `/api/history/{id}` | Delete a past search |

## Running Tests

```bash
cd backend
pytest -v
```

## Known Limitations (honest scope, current MVP)

- **Corpus size**: currently indexed against a curated ~200-patent sample for fast iteration during development. The pipeline scales to the full ~25,000-patent HUPD corpus (or beyond) with no code changes — just re-running `build_embeddings.py` without a row limit.
- **Coverage**: HUPD covers US patent applications filed in a specific historical window (2004–2018 range), not a live, comprehensive, global patent database.
- **No assignee data**: the corpus includes inventor names but not corporate assignee records.
- **Not legal advice**: this tool is a research aid, not a substitute for a professional prior-art search or patent attorney review before filing.

## Roadmap

- [ ] Scale the local corpus to the full HUPD dataset (or beyond)
- [ ] Swap the local FAISS corpus for a commercial/live patent API (`patent_service.py` is the only file this touches)
- [ ] Deploy to production (Docker + managed hosting)
- [ ] Migrate search-history storage from SQLite to managed Postgres for production durability

## License

*(add your preferred license — e.g. MIT — here before making the repo public, if it isn't already)*

## Acknowledgments

- [HUPD (Harvard USPTO Patent Dataset)](https://huggingface.co/datasets/HUPD/hupd) — Suzgun et al.
- [Groq](https://groq.com) for LLM inference
- [Sentence Transformers](https://www.sbert.net/) for local embeddings

