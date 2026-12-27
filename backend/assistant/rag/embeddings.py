from assistant.llm import gemini_client


def embed_document_chunks(texts: list[str]) -> list[list[float]]:
    return gemini_client.embed_texts(texts)


def embed_query(text: str) -> list[float]:
    return gemini_client.embed_query(text)