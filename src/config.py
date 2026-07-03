from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    ollama_base_url: str = "http://localhost:11434"
    ollama_embedding_model_id: str = "nomic-embed-text"
    ollama_llm_model_id: str = "llama3"

    database_url: str = "postgresql+psycopg2://demo:demo_secret@localhost:5433/demo"

    pdf_dir: str = "./data"
    chroma_db_path: str = "./chromadb"

    enable_webhook: bool = False
    demo_backend_url: str = "http://localhost:9000/api/companies"

    max_workers: int = 1


    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
