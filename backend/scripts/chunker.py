"""
Chunker for the Ask Mastewal knowledge base.

Loads every .md file in knowledge/, splits each file by top-level sections
(## heading), and further splits long sections into ~600-character chunks
with overlap.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path


# --- Config ---------------------------------------------------------------

CHUNK_SIZE = 600       # target characters per chunk
CHUNK_OVERLAP = 50     # characters of overlap between adjacent chunks
MIN_CHUNK_SIZE = 100   # discard tiny leftover fragments below this

# knowledge/ lives two levels above this script (scripts/ -> backend/ -> root)
KNOWLEDGE_DIR = Path(__file__).resolve().parent.parent.parent / "knowledge"


# --- Data model -----------------------------------------------------------

@dataclass
class Chunk:
    text: str
    source: str        # e.g. "projects.md"
    heading: str       # e.g. "Campus Gig"


# --- Chunking logic -------------------------------------------------------

def split_long_text(text: str, size: int, overlap: int) -> list[str]:
    """Split text into chunks of roughly `size` characters with `overlap`."""
    text = text.strip()
    if len(text) <= size:
        return [text]

    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = start + size
        chunk = text[start:end].strip()
        if len(chunk) >= MIN_CHUNK_SIZE:
            chunks.append(chunk)
        if end >= len(text):
            break
        start = end - overlap
    return chunks


def chunk_markdown(path: Path) -> list[Chunk]:
    """Split a markdown file into chunks by '## ' headings, then by size."""
    raw = path.read_text(encoding="utf-8")

    # Split on level-2 headings, keeping the heading as part of each section
    parts = re.split(r"(?m)^##\s+", raw)

    chunks: list[Chunk] = []
    for i, part in enumerate(parts):
        part = part.strip()
        if not part:
            continue

        # First line is the heading (except for part[0], which is the file header)
        lines = part.split("\n", 1)
        heading = lines[0].strip() if i > 0 else "(intro)"
        body = lines[1].strip() if i > 0 and len(lines) > 1 else part

        # Re-prepend the heading so the chunk is self-contained
        full_text = f"{heading}\n\n{body}" if i > 0 else body

        for sub in split_long_text(full_text, CHUNK_SIZE, CHUNK_OVERLAP):
            chunks.append(
                Chunk(
                    text=sub,
                    source=path.name,
                    heading=heading,
                )
            )

    return chunks


def load_all_chunks() -> list[Chunk]:
    """Load and chunk every markdown file in knowledge/."""
    if not KNOWLEDGE_DIR.exists():
        raise FileNotFoundError(f"Knowledge directory not found: {KNOWLEDGE_DIR}")

    all_chunks: list[Chunk] = []
    for md_file in sorted(KNOWLEDGE_DIR.glob("*.md")):
        # Skip the README — it describes the folder, not Mastewal
        if md_file.name.lower() == "readme.md":
            continue
        all_chunks.extend(chunk_markdown(md_file))
    return all_chunks


# --- CLI ------------------------------------------------------------------

if __name__ == "__main__":
    chunks = load_all_chunks()
    print(f"Loaded {len(chunks)} chunks from {KNOWLEDGE_DIR}")
    print()
    for c in chunks[:5]:
        print(f"--- {c.source} :: {c.heading} ({len(c.text)} chars) ---")
        print(c.text[:200] + ("..." if len(c.text) > 200 else ""))
        print()
        