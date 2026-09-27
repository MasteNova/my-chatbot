"""
Embedding pipeline for the Ask Mastewal knowledge base.

- Loads chunks from chunker.py
- Embeds each chunk via the configured provider (Gemini or Ollama)
- Saves {chunk text, source, heading, subheading, embedding} to
  backend/data/embeddings.json
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from app.embeddings import EMBED_PROVIDER, embed_text
from scripts.chunker import Chunk, load_all_chunks


# --- Config ---------------------------------------------------------------

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
OUTPUT_FILE = DATA_DIR / "embeddings.json"


# --- Embedding ------------------------------------------------------------

def embed_all(chunks: list[Chunk]) -> list[dict]:
    records: list[dict] = []
    total = len(chunks)

    for i, chunk in enumerate(chunks, start=1):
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
    print(f"Embedding provider: {EMBED_PROVIDER}")
    chunks = load_all_chunks()
    print(f"Found {len(chunks)} chunks. Embedding...\n")

    records = embed_all(chunks)

    DATA_DIR.mkdir(exist_ok=True)
    OUTPUT_FILE.write_text(json.dumps(records, indent=2), encoding="utf-8")

    print(f"\nSaved {len(records)} embeddings to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()