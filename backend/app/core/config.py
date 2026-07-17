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

    epo_ops_consumer_key: str = ""
    epo_ops_consumer_secret: str = ""
    epo_ops_base_url: str = "https://ops.epo.org/3.2/rest-services"
    epo_ops_auth_url: str = "https://ops.epo.org/3.2/auth/accesstoken"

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
