"""
Embedding provider abstraction.

Supports:
  - "jina"   → Jina AI jina-embeddings-v3 (768-dim via Matryoshka truncation)
  - "gemini" → Google Gemini text-embedding-004 (768-dim)
  - "ollama" → local Ollama nomic-embed-text (768-dim)

Selected via the EMBED_PROVIDER environment variable.
"""

from __future__ import annotations

import os
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")


# --- Config ---------------------------------------------------------------

EMBED_PROVIDER = os.getenv("EMBED_PROVIDER", "ollama").lower()

JINA_API_KEY = os.getenv("JINA_API_KEY", "")
JINA_EMBED_MODEL = os.getenv("JINA_EMBED_MODEL", "jina-embeddings-v3")
JINA_EMBED_DIMENSIONS = int(os.getenv("JINA_EMBED_DIMENSIONS", "768"))
JINA_API_URL = "https://api.jina.ai/v1/embeddings"

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_EMBED_MODEL = os.getenv("GEMINI_EMBED_MODEL", "text-embedding-004")

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_EMBED_MODEL = os.getenv("EMBED_MODEL", "nomic-embed-text")


# --- Jina -----------------------------------------------------------------

def _embed_jina(text: str, task: str) -> list[float]:
    """
    task should be:
      - "retrieval.passage" for documents being indexed
      - "retrieval.query"   for user queries
    """
    headers = {
        "Authorization": f"Bearer {JINA_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": JINA_EMBED_MODEL,
        "input": [text],
        "task": task,
        "dimensions": JINA_EMBED_DIMENSIONS,
        "normalized": True,
    }
    r = requests.post(JINA_API_URL, headers=headers, json=payload, timeout=120)
    r.raise_for_status()
    data = r.json()
    return data["data"][0]["embedding"]


# --- Gemini (kept as fallback) --------------------------------------------

_gemini_client = None


def _get_gemini_client():
    global _gemini_client
    if _gemini_client is None:
        from google import genai

        _gemini_client = genai.Client(api_key=GEMINI_API_KEY)
    return _gemini_client


def _embed_gemini(text: str, task_type: str) -> list[float]:
    client = _get_gemini_client()
    response = client.models.embed_content(
        model=GEMINI_EMBED_MODEL,
        contents=text,
        config={"task_type": task_type},
    )
    return list(response.embeddings[0].values)


# --- Ollama (local fallback) ----------------------------------------------

def _embed_ollama(text: str) -> list[float]:
    from ollama import Client

    client = Client(host=OLLAMA_HOST)
    return client.embeddings(model=OLLAMA_EMBED_MODEL, prompt=text)["embedding"]


# --- Public API -----------------------------------------------------------
# Note on asymmetric retrieval:
# Modern embedding models (Jina v3, Gemini) embed documents ("passage") and
# search queries ("query") into slightly different subspaces so short questions
# match longer informational paragraphs more accurately.

def embed_text(text: str) -> list[float]:
    """Embed a document chunk (indexing side)."""
    if EMBED_PROVIDER == "jina":
        return _embed_jina(text, task="retrieval.passage")
    if EMBED_PROVIDER == "gemini":
        return _embed_gemini(text, task_type="RETRIEVAL_DOCUMENT")
    return _embed_ollama(text)


def embed_query(text: str) -> list[float]:
    """Embed a user query (search side)."""
    if EMBED_PROVIDER == "jina":
        return _embed_jina(text, task="retrieval.query")
    if EMBED_PROVIDER == "gemini":
        return _embed_gemini(text, task_type="RETRIEVAL_QUERY")
    return embed_text(text)