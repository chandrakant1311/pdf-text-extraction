from langchain_ollama import OllamaEmbeddings
from src.config import settings


def get_embedding_model() -> OllamaEmbeddings:
    return OllamaEmbeddings(
        model=settings.ollama_embedding_model_id,
        base_url=settings.ollama_base_url,
    )
