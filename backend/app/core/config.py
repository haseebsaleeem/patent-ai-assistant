from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Gemini
    groq_api_key: str
    llm_model: str = "openai/gpt-oss-120b"
    embedding_model: str = "all-MiniLM-L6-v2"
    # Database
    database_url: str = "sqlite:///./data/app.db"

    # App
    environment: str = "development"
    cors_origins: str = "http://localhost:5173"

    # Patent corpus / index paths
    patent_corpus_raw: str = "data/raw/patents_corpus.csv"
    patent_corpus_processed: str = "data/processed/patents_clean.parquet"
    faiss_index_path: str = "data/index/patents.faiss"
    faiss_ids_path: str = "data/index/patents_ids.npy"

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
