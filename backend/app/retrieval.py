"""
Retrieval for RAG.

Embeds a user query (via the configured provider) and returns the top-K
most relevant chunks from the `chunks` table in PostgreSQL.
"""

from __future__ import annotations

from dataclasses import dataclass

from app.db import get_connection
from app.embeddings import embed_query


# --- Config ---------------------------------------------------------------

TOP_K = 10
MIN_SIMILARITY = 0.25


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

def retrieve(
    question: str,
    top_k: int = TOP_K,
    min_similarity: float = MIN_SIMILARITY,
) -> list[RetrievedChunk]:
    """
    Semantic search over the `chunks` table:
      1. Convert the user's question into a 768-dim vector via `embed_query`.
      2. Ask pgvector to rank rows by cosine distance (`<=>`), where
         `1 - cosine_distance` gives cosine similarity in [-1, 1].
      3. Filter out chunks below `min_similarity` so off-topic queries don't
         inject unrelated context into the LLM prompt.
    """
    query_vec = embed_query(question)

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

    chunks = [
        RetrievedChunk(
            source=row[0],
            heading=row[1],
            subheading=row[2],
            text=row[3],
            similarity=float(row[4]),
        )
        for row in rows
    ]
    return [c for c in chunks if c.similarity >= min_similarity]


def build_context(chunks: list[RetrievedChunk]) -> str:
    if not chunks:
        return "(no relevant information found)"

    parts: list[str] = []
    for i, chunk in enumerate(chunks, start=1):
        parts.append(f"[{i}] {chunk.label()}\n{chunk.text.strip()}")
    return "\n\n---\n\n".join(parts)


def retrieve_sources(sources: list[str]) -> list[RetrievedChunk]:
    """Retrieve every chunk from selected knowledge-base files."""
    if not sources:
        return []

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    source,
                    heading,
                    subheading,
                    text
                FROM chunks
                WHERE source = ANY(%s)
                ORDER BY source, id
                """,
                (sources,),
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
            similarity=1.0,
        )
        for row in rows
    ]
    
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