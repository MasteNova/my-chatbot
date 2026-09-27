"""
Similarity search directly from PostgreSQL + pgvector.

Given a question, embed it, then ask PostgreSQL to find the nearest chunks
using the <=> cosine distance operator.

Usage:
    python scripts/search_db.py "What projects has Mastewal built?"
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from ollama import Client

from app.db import get_connection


# --- Config ---------------------------------------------------------------

OLLAMA_HOST = "http://localhost:11434"
EMBED_MODEL = "nomic-embed-text"
TOP_K = 10


# --- Core -----------------------------------------------------------------

_client = Client(host=OLLAMA_HOST)


def embed_query(text: str) -> list[float]:
    return _client.embeddings(model=EMBED_MODEL, prompt=text)["embedding"]


def search(question: str, top_k: int = TOP_K):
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
            return cur.fetchall()
    finally:
        conn.close()


# --- CLI ------------------------------------------------------------------

def main() -> None:
    if len(sys.argv) < 2:
        print('Usage: python scripts/search_db.py "your question"')
        sys.exit(1)

    question = " ".join(sys.argv[1:])
    print(f"Query: {question}\n")

    results = search(question)

    for rank, (source, heading, subheading, text, similarity) in enumerate(
        results, start=1
    ):
        label = f"{source} :: {heading}"
        if subheading:
            label += f" > {subheading}"

        preview = text.replace("\n", " ")[:160]
        print(f"#{rank}  score={similarity:.4f}  {label}")
        print(f"     {preview}...")
        print()


if __name__ == "__main__":
    main()
    