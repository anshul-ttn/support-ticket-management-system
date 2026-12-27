from unittest.mock import patch

import pytest

from assistant.rag import chunking, loader


def test_loader_skips_non_numbered_docs():
    files = loader.list_kb_files()
    names = [f.name for f in files]
    assert "README.md" not in names
    assert "10_rag_evaluation_questions.md" not in names
    assert any(n.startswith("01_") for n in names)


def test_chunk_markdown_produces_chunks():
    text = "# Title\n\nBody paragraph.\n\n## Section\n\nMore text."
    chunks = chunking.chunk_markdown(text, "01_test.md")
    assert len(chunks) >= 1
    assert chunks[0]["metadata"]["source"] == "01_test.md"


@pytest.mark.django_db
@patch("assistant.rag.retrieval.embeddings.embed_query")
@patch("assistant.rag.chroma_store.get_collection")
def test_retrieve_empty_collection(mock_collection, mock_embed):
    mock_collection.return_value.count.return_value = 0
    context, sources = __import__(
        "assistant.rag.retrieval", fromlist=["retrieve_knowledge_context"]
    ).retrieve_knowledge_context("policy question")
    assert context == ""
    assert sources == []
    mock_embed.assert_not_called()