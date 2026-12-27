from pathlib import Path

from django.conf import settings

# Policy docs 01–09 only (exclude 10_rag_evaluation_questions.md).
INGEST_GLOB = "[0][1-9]_*.md"


def list_kb_files() -> list[Path]:
    root = Path(settings.RAG_KB_PATH)
    if not root.is_dir():
        return []
    return sorted(root.glob(INGEST_GLOB))


def read_kb_documents() -> list[dict]:
    docs = []
    for path in list_kb_files():
        text = path.read_text(encoding="utf-8")
        docs.append(
            {
                "source": path.name,
                "text": text,
                "document_type": "policy",
            }
        )
    return docs