from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.logging_config import logger
from app.models.database import init_db
from app.api.routes import search, history

app = FastAPI(
    title="AI Patent Search & Prior Art Assistant",
    description="Describe your invention in plain language; get an AI-powered prior-art analysis.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(search.router)
app.include_router(history.router)


@app.on_event("startup")
def on_startup():
    logger.info(
        f"Starting Patent AI Assistant in '{settings.environment}' mode")
    init_db()
    logger.info("Database initialized.")


@app.get("/")
def root():
    return {"status": "ok", "service": "AI Patent Search & Prior Art Assistant"}


@app.get("/health")
def health():
    return {"status": "healthy"}
