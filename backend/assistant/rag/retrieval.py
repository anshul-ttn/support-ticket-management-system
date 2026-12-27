from __future__ import annotations

from dataclasses import dataclass

from django.conf import settings

from assistant.rag import chroma_store, embeddings


@dataclass
class KnowledgeChunk:
    text: str
    source: str
    score: float


def retrieve_knowledge_context(query: str) -> tuple[str, list[dict]]:
    """Return (formatted context, sources list). Empty if below threshold."""
    try:
        collection = chroma_store.get_collection()
        if collection.count() == 0:
            return "", []
        vector = embeddings.embed_query(query)
        results = collection.query(
            query_embeddings=[vector],
            n_results=settings.RAG_TOP_K,
            include=["documents", "metadatas", "distances"],
        )
    except Exception:
        return "", []

    docs = results.get("documents", [[]])[0]
    metas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]
    if not docs:
        return "", []

    chunks: list[KnowledgeChunk] = []
    sources: list[dict] = []
    for doc, meta, dist in zip(docs, metas, distances):
        similarity = 1.0 - float(dist) if dist is not None else 0.0
        if similarity < settings.RAG_MIN_SIMILARITY:
            continue
        source = (meta or {}).get("source", "unknown")
        chunks.append(KnowledgeChunk(text=doc, source=source, score=similarity))
        sources.append({"source": source, "score": round(similarity, 3)})

    if not chunks:
        return "", []

    lines = []
    for c in chunks:
        lines.append(f"[Source: {c.source}]\n{c.text}")
    return "\n\n---\n\n".join(lines), sources