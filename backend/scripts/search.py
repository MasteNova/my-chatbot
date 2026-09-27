"""
Similarity search over the embedded knowledge base.

Given a question, embed it, compare against all stored chunk embeddings,
and return the top N most similar chunks.

Usage:
    python scripts/search.py "What projects has Mastewal built?"
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from ollama import Client


# --- Config ---------------------------------------------------------------

OLLAMA_HOST = "http://localhost:11434"
EMBED_MODEL = "nomic-embed-text"

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
EMBEDDINGS_FILE = DATA_DIR / "embeddings.json"

TOP_K = 10


# --- Core -----------------------------------------------------------------

_client = Client(host=OLLAMA_HOST)


def cosine_similarity(a: list[float], b: list[float]) -> float:
    """Cosine similarity between two vectors. Returns a value in [-1, 1]."""
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = sum(x * x for x in a) ** 0.5
    norm_b = sum(y * y for y in b) ** 0.5
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def embed_query(text: str) -> list[float]:
    """Embed a single query string."""
    response = _client.embeddings(model=EMBED_MODEL, prompt=text)
    return response["embedding"]


def load_embeddings() -> list[dict]:
    return json.loads(EMBEDDINGS_FILE.read_text(encoding="utf-8"))


def search(question: str, top_k: int = TOP_K) -> list[tuple[dict, float]]:
    """Return the top_k most similar chunks with their similarity scores."""
    records = load_embeddings()
    query_vec = embed_query(question)

    scored = [
        (record, cosine_similarity(query_vec, record["embedding"]))
        for record in records
    ]
    scored.sort(key=lambda pair: pair[1], reverse=True)
    return scored[:top_k]


# --- CLI ------------------------------------------------------------------

def main() -> None:
    if len(sys.argv) < 2:
        print('Usage: python scripts/search.py "your question here"')
        sys.exit(1)

    question = " ".join(sys.argv[1:])
    print(f"Query: {question}\n")

    results = search(question)

    for rank, (record, score) in enumerate(results, start=1):
        label = f"{record['source']} :: {record['heading']}"
        if record.get("subheading"):
            label += f" > {record['subheading']}"

        print(f"#{rank}  score={score:.4f}  {label}")
        preview = record["text"].replace("\n", " ")
        print(f"     {preview[:160]}...")
        print()


if __name__ == "__main__":
    main()