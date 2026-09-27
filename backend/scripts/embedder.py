"""
Embedding pipeline for the Ask Mastewal knowledge base.

- Loads chunks from chunker.py
- Embeds each chunk via Ollama (nomic-embed-text)
- Saves {chunk text, source, heading, subheading, embedding} to
  backend/data/embeddings.json
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from ollama import Client

from scripts.chunker import Chunk, load_all_chunks


# --- Config ---------------------------------------------------------------

OLLAMA_HOST = "http://localhost:11434"
EMBED_MODEL = "nomic-embed-text"

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
OUTPUT_FILE = DATA_DIR / "embeddings.json"


# --- Embedding ------------------------------------------------------------

_client = Client(host=OLLAMA_HOST)


def embed_text(text: str) -> list[float]:
    """Return the embedding vector for a piece of text."""
    response = _client.embeddings(model=EMBED_MODEL, prompt=text)
    return response["embedding"]


def embed_all(chunks: list[Chunk]) -> list[dict]:
    """Embed every chunk and return a list of records."""
    records: list[dict] = []
    total = len(chunks)

    for i, chunk in enumerate(chunks, start=1):
        # Build a context-enriched version of the text for embedding.
        # The original `text` field stays clean for the LLM.
        context_parts = [chunk.source, chunk.heading]
        if chunk.subheading:
            context_parts.append(chunk.subheading)
        context_prefix = " — ".join(context_parts)
        embedded_text = f"{context_prefix}\n\n{chunk.text}"

        start = time.time()
        vector = embed_text(embedded_text)
        elapsed = time.time() - start

        records.append(
            {
                "text": chunk.text,
                "source": chunk.source,
                "heading": chunk.heading,
                "subheading": chunk.subheading,
                "embedding": vector,
            }
        )

        label = f"{chunk.source} :: {chunk.heading}"
        if chunk.subheading:
            label += f" > {chunk.subheading}"

        print(
            f"[{i:>3}/{total}] {label} "
            f"({len(chunk.text)} chars, dim={len(vector)}, {elapsed:.2f}s)"
        )

    return records

# --- CLI ------------------------------------------------------------------

def main() -> None:
    print(f"Loading chunks...")
    chunks = load_all_chunks()
    print(f"Found {len(chunks)} chunks. Embedding with {EMBED_MODEL}...\n")

    records = embed_all(chunks)

    DATA_DIR.mkdir(exist_ok=True)
    OUTPUT_FILE.write_text(json.dumps(records, indent=2), encoding="utf-8")

    print(f"\nSaved {len(records)} embeddings to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()