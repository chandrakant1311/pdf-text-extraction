import uuid
from typing import List, Optional

import chromadb
from chromadb.config import Settings as ChromaSettings
from langchain_chroma import Chroma
from langchain_core.embeddings import Embeddings

from src.config import settings


import threading

_CLIENT = None
_LOCK = threading.Lock()

def _get_chroma_client() -> chromadb.PersistentClient:
    global _CLIENT
    if _CLIENT is None:
        with _LOCK:
            if _CLIENT is None:
                _CLIENT = chromadb.PersistentClient(
                    path=settings.chroma_db_path,
                    settings=ChromaSettings(anonymized_telemetry=False),
                )
    return _CLIENT


def _collection_name(pdf_filename: str) -> str:
    safe = "".join(c if c.isalnum() or c in "_-" else "_" for c in pdf_filename)
    return f"pdf_{safe}_{uuid.uuid4().hex[:8]}"


def create_store(embeddings: Embeddings, pdf_filename: str) -> Chroma:
    chroma_client = _get_chroma_client()
    return Chroma(
        client=chroma_client,
        collection_name=_collection_name(pdf_filename),
        embedding_function=embeddings,
    )


def index_chunks(store: Chroma, chunks: List[str]) -> List[str]:
    ids = [str(uuid.uuid4()) for _ in chunks]
    batch_size = 100
    for i in range(0, len(chunks), batch_size):
        batch_chunks = chunks[i:i + batch_size]
        batch_ids = ids[i:i + batch_size]
        store.add_texts(texts=batch_chunks, ids=batch_ids)
    return ids


def similarity_search(store: Chroma, query: str, k: int = 5) -> str:
    results = store.similarity_search(query, k=k)
    return "\n\n".join(doc.page_content for doc in results)


def delete_collection(pdf_filename: str):
    chroma_client = _get_chroma_client()
    collections = chroma_client.list_collections()
    for col in collections:
        if col.name.startswith(f"pdf_{pdf_filename}"):
            chroma_client.delete_collection(col.name)
