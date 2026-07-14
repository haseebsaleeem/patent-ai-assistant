import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.core.config import settings

os.makedirs("data", exist_ok=True)

engine = create_engine(
    settings.database_url,
    # required for SQLite + FastAPI's threaded requests
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """FastAPI dependency — yields a DB session per request and always closes it."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Create all tables if they don't exist yet. Safe to call every startup."""
    from app.models import db_models  # noqa: F401 — import so Base knows about the table
    Base.metadata.create_all(bind=engine)
