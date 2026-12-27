from __future__ import annotations

import chromadb
from django.conf import settings

COLLECTION_NAME = "support_kb"


def get_client() -> chromadb.PersistentClient:
    settings.CHROMA_PERSIST_DIR.mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(path=str(settings.CHROMA_PERSIST_DIR))


def get_collection():
    client = get_client()
    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={
            "embedding_model": settings.GEMINI_EMBEDDING_MODEL,
        },
    )


def reset_collection():
    client = get_client()
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass
    return get_collection()