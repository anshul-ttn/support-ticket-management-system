from langchain_text_splitters import MarkdownHeaderTextSplitter

HEADERS = [
    ("#", "h1"),
    ("##", "h2"),
    ("###", "h3"),
]


def chunk_markdown(text: str, source: str) -> list[dict]:
    splitter = MarkdownHeaderTextSplitter(headers_to_split_on=HEADERS)
    sections = splitter.split_text(text)
    chunks = []
    for i, doc in enumerate(sections):
        content = doc.page_content.strip()
        if not content:
            continue
        chunks.append(
            {
                "id": f"{source}::{i}",
                "text": content,
                "metadata": {
                    "source": source,
                    "document_type": "policy",
                    "synthetic": True,
                },
            }
        )
    return chunks