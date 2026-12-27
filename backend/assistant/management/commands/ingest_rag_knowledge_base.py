from django.core.management.base import BaseCommand, CommandError

from assistant.llm.gemini_client import GeminiNotConfiguredError
from assistant.rag import chroma_store, chunking, embeddings, loader


class Command(BaseCommand):
    help = "Ingest fictional knowledge-base markdown into Chroma with Gemini embeddings."

    def handle(self, *args, **options):
        docs = loader.read_kb_documents()
        if not docs:
            raise CommandError(f"No KB documents under configured RAG_KB_PATH.")

        all_chunks = []
        for doc in docs:
            all_chunks.extend(chunking.chunk_markdown(doc["text"], doc["source"]))

        if not all_chunks:
            raise CommandError("No chunks produced.")

        texts = [c["text"] for c in all_chunks]
        try:
            vectors = embeddings.embed_document_chunks(texts)
        except GeminiNotConfiguredError as exc:
            raise CommandError("GEMINI_API_KEY required for embedding ingest.") from exc

        collection = chroma_store.reset_collection()
        collection.add(
            ids=[c["id"] for c in all_chunks],
            documents=texts,
            embeddings=vectors,
            metadatas=[c["metadata"] for c in all_chunks],
        )
        self.stdout.write(
            self.style.SUCCESS(f"Ingested {len(all_chunks)} chunks into Chroma.")
        )