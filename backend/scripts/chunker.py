"""
Chunker for the Ask Mastewal knowledge base.

Loads every .md file in knowledge/, splits each file by sections:
  1. Level-2 headings (## ...)  →  top-level section
  2. Level-3 headings (### ...)  →  subsection inside a section

Long sections are further split into ~600-character chunks on word boundaries.

Each chunk records its source file, its parent heading, and its subheading
(if any), so downstream retrieval can reference the origin.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path


# --- Config ---------------------------------------------------------------

CHUNK_SIZE = 600
CHUNK_OVERLAP = 50
MIN_CHUNK_SIZE = 100

KNOWLEDGE_DIR = Path(__file__).resolve().parent.parent.parent / "knowledge"


# --- Data model -----------------------------------------------------------

@dataclass
class Chunk:
    text: str
    source: str
    heading: str            # level-2 heading, e.g. "Strong — Used Extensively..."
    subheading: str | None  # level-3 heading, e.g. "JavaScript" (or None)


# --- Low-level splitting --------------------------------------------------

def _find_break(text: str, target: int) -> int:
    """Find the nearest whitespace boundary at or before `target`."""
    if target >= len(text):
        return len(text)
    for i in range(target, max(target - 80, 0), -1):
        if text[i].isspace():
            return i
    return target


def split_long_text(text: str, size: int, overlap: int) -> list[str]:
    """Split text into chunks of roughly `size` chars on word boundaries."""
    text = text.strip()
    if len(text) <= size:
        return [text]

    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = _find_break(text, start + size)
        chunk = text[start:end].strip()
        if len(chunk) >= MIN_CHUNK_SIZE:
            chunks.append(chunk)
        if end >= len(text):
            break
        next_start = max(end - overlap, start + 1)
        while next_start < len(text) and not text[next_start - 1].isspace():
            next_start += 1
        start = next_start
    return chunks


# --- Markdown-aware splitting --------------------------------------------

def _split_h2(raw: str) -> list[tuple[str, str]]:
    """
    Split a markdown file into (heading, body) pairs at level-2 headings.

    The intro (text before the first ##) is returned with heading = "(intro)".
    """
    parts = re.split(r"(?m)^##\s+", raw)
    result: list[tuple[str, str]] = []

    # Intro (before first ##)
    intro = parts[0].strip()
    if intro:
        result.append(("(intro)", intro))

    for part in parts[1:]:
        part = part.strip()
        if not part:
            continue
        lines = part.split("\n", 1)
        heading = lines[0].strip()
        body = lines[1].strip() if len(lines) > 1 else ""
        result.append((heading, body))

    return result


def _split_h3(body: str) -> list[tuple[str | None, str]]:
    """
    Split a section body into (subheading, text) pairs at level-3 headings.

    If there are no level-3 headings, returns [(None, body)].
    Text before the first ### is returned as (None, preamble).
    """
    if "### " not in body:
        return [(None, body)]

    parts = re.split(r"(?m)^###\s+", body)
    result: list[tuple[str | None, str]] = []

    # Preamble (before first ###)
    preamble = parts[0].strip()
    if len(preamble) >= MIN_CHUNK_SIZE:
        result.append((None, preamble))

    for part in parts[1:]:
        part = part.strip()
        if not part:
            continue
        lines = part.split("\n", 1)
        subheading = lines[0].strip()
        text = lines[1].strip() if len(lines) > 1 else ""
        result.append((subheading, text))

    return result


# --- Main chunking --------------------------------------------------------

def chunk_markdown(path: Path) -> list[Chunk]:
    """Split a markdown file into Chunks respecting h2 + h3 structure."""
    raw = path.read_text(encoding="utf-8")
    chunks: list[Chunk] = []

    for heading, body in _split_h2(raw):
        # Skip the file intro — usually just the H1 title
        if heading == "(intro)":
            continue

        for subheading, text in _split_h3(body):
            if len(text) < MIN_CHUNK_SIZE:
                continue

            # Re-prepend the h2 heading so the chunk is self-contained
            full_text = f"{heading}\n\n{text}"

            for sub in split_long_text(full_text, CHUNK_SIZE, CHUNK_OVERLAP):
                chunks.append(
                    Chunk(
                        text=sub,
                        source=path.name,
                        heading=heading,
                        subheading=subheading,
                    )
                )

    return chunks


def load_all_chunks() -> list[Chunk]:
    """Load and chunk every markdown file in knowledge/."""
    if not KNOWLEDGE_DIR.exists():
        raise FileNotFoundError(f"Knowledge directory not found: {KNOWLEDGE_DIR}")

    all_chunks: list[Chunk] = []
    for md_file in sorted(KNOWLEDGE_DIR.glob("*.md")):
        if md_file.name.lower() == "readme.md":
            continue
        all_chunks.extend(chunk_markdown(md_file))
    return all_chunks


# --- CLI ------------------------------------------------------------------

if __name__ == "__main__":
    chunks = load_all_chunks()
    print(f"Loaded {len(chunks)} chunks from {KNOWLEDGE_DIR}")
    print()
    for c in chunks[:8]:
        label = f"{c.source} :: {c.heading}"
        if c.subheading:
            label += f" > {c.subheading}"
        print(f"--- {label} ({len(c.text)} chars) ---")
        print(c.text[:200] + ("..." if len(c.text) > 200 else ""))
        print()