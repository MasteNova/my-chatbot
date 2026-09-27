"""
Retrieval for RAG.

Embeds a user query and returns the top-K most relevant chunks from the
`chunks` table in PostgreSQL, using pgvector's cosine distance operator.
"""

from __future__ import annotations

from dataclasses import dataclass

from ollama import Client

from app.db import get_connection


# --- Config ---------------------------------------------------------------

OLLAMA_HOST = "http://localhost:11434"
EMBED_MODEL = "nomic-embed-text"
TOP_K = 10


# --- Data model -----------------------------------------------------------

@dataclass
class RetrievedChunk:
    source: str
    heading: str
    subheading: str | None
    text: str
    similarity: float

    def label(self) -> str:
        if self.subheading:
            return f"{self.source} :: {self.heading} > {self.subheading}"
        return f"{self.source} :: {self.heading}"


# --- Core -----------------------------------------------------------------

_client = Client(host=OLLAMA_HOST)


def _embed_query(text: str) -> list[float]:
    return _client.embeddings(model=EMBED_MODEL, prompt=text)["embedding"]


def retrieve(question: str, top_k: int = TOP_K) -> list[RetrievedChunk]:
    """Return the top_k most relevant chunks for a question."""
    query_vec = _embed_query(question)

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    source,
                    heading,
                    subheading,
                    text,
                    1 - (embedding <=> %s::vector) AS similarity
                FROM chunks
                ORDER BY embedding <=> %s::vector
                LIMIT %s
                """,
                (query_vec, query_vec, top_k),
            )
            rows = cur.fetchall()
    finally:
        conn.close()

    return [
        RetrievedChunk(
            source=row[0],
            heading=row[1],
            subheading=row[2],
            text=row[3],
            similarity=float(row[4]),
        )
        for row in rows
    ]


def build_context(chunks: list[RetrievedChunk]) -> str:
    """
    Turn retrieved chunks into a single text block for the LLM prompt.

    Each chunk is clearly labeled with its source so the LLM can reference
    where the information came from.
    """
    if not chunks:
        return "(no relevant information found)"

    parts: list[str] = []
    for i, chunk in enumerate(chunks, start=1):
        parts.append(f"[{i}] {chunk.label()}\n{chunk.text.strip()}")
    return "\n\n---\n\n".join(parts)


# --- CLI ------------------------------------------------------------------

if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print('Usage: python -m app.retrieval "your question"')
        sys.exit(1)

    question = " ".join(sys.argv[1:])
    print(f"Query: {question}\n")

    chunks = retrieve(question)

    for i, chunk in enumerate(chunks, start=1):
        print(f"#{i}  score={chunk.similarity:.4f}  {chunk.label()}")
        print(f"     {chunk.text.replace(chr(10), ' ')[:160]}...")
        print()