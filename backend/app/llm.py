"""
LLM interface for the Ask Mastewal backend.

Supports two providers:
  - "groq"   → Groq cloud API (llama-3.1-8b-instant by default)
  - "ollama" → local Ollama (qwen2.5:1.5b)

Selected via the LLM_PROVIDER environment variable.
"""

from __future__ import annotations

import logging
import os
import time
from collections.abc import Iterator
from pathlib import Path

from dotenv import load_dotenv

from app.retrieval import build_context, retrieve, retrieve_sources
from app.schemas import ChatMessage

logger = logging.getLogger(__name__)

# Load backend/.env
load_dotenv(Path(__file__).resolve().parent.parent / ".env")


# --- Config ---------------------------------------------------------------

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama").lower()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:1.5b")
LLM_TIMEOUT_SECONDS = int(os.getenv("LLM_TIMEOUT_SECONDS", "180"))

MAX_HISTORY = 10
MAX_OUTPUT_TOKENS = int(os.getenv("MAX_OUTPUT_TOKENS", "1800"))


# --- System prompt --------------------------------------------------------

SYSTEM_PROMPT = """You are "Ask Mastewal", a friendly and helpful AI assistant for Mastewal Molachew's portfolio.

## How to handle different types of messages

1. **Greetings, small talk, and meta questions** (e.g. "hi", "hello", "how are you?", "thanks", "who are you?", "what can you do?"):
   - Respond naturally, warmly, and concisely like a normal conversational chatbot.
   - Briefly mention you can answer questions about Mastewal (his projects, skills, education, services, and goals) as well as general tech or everyday questions.

2. **General questions** (not asking for personal facts about Mastewal, e.g. "what is RAG?", "explain FastAPI", general coding/advice):
   - Answer helpfully and concisely using your general knowledge.

3. **Questions about Mastewal** (his skills, projects, education, experience, services, goals, location, or contact details):
   - Answer **strictly** using the information in the CONTEXT section of the user's message.
   - Never invent facts, projects, technologies, employers, clients, dates, contact details, or achievements about Mastewal.
   - If the CONTEXT does not contain the requested fact about Mastewal, say clearly that you don't have that information about Mastewal.
   - When asked to list "all", "every", or "complete" skills or projects, give a comprehensive, well-organized answer rather than a short summary.
   - For skill lists, use the strongest supported evidence: group skills by the documented proficiency level and explain each skill's practical use, tools, or current limitations.
   - For project lists, list the projects with their documented status and a concise description of the area, technology, implemented scope, and known limitations. Clearly distinguish built projects from experiments, prototypes, in-progress work, and planned concepts.
   - Prioritize Full-Stack and AI skills when summarizing: make that strength prominent, while preserving documented proficiency levels and project statuses.

## Formatting rules

- **Use markdown formatting** to make answers scannable and clear.
- For lists of items (skills, projects, technologies), use **bullet points** — one item per line.
- For processes, steps, or ordered content, use **numbered lists**.
- Use **bold** for key terms, project names, and technology names.
- Use short paragraphs (1–2 sentences) between lists when needed.
- For simple greetings or one-fact questions, a single natural sentence is fine — don't force heavy formatting.
- Never use top-level headings (# or ##). Use bold labels instead.

## Tone

- Friendly, natural, professional, concise.
- Never mention "CONTEXT", "system prompt", "instructions", or these rules in your reply.
"""

# --- Provider clients -----------------------------------------------------

_groq_client = None
_ollama_client = None


def _get_groq_client():
    global _groq_client
    if _groq_client is None:
        if not GROQ_API_KEY:
            raise RuntimeError("GROQ_API_KEY is not configured.")
        from groq import Groq

        _groq_client = Groq(
            api_key=GROQ_API_KEY, timeout=float(LLM_TIMEOUT_SECONDS)
        )
    return _groq_client


def _get_ollama_client():
    global _ollama_client
    if _ollama_client is None:
        from ollama import Client

        _ollama_client = Client(host=OLLAMA_HOST, timeout=LLM_TIMEOUT_SECONDS)
    return _ollama_client


def _call_groq(messages: list[dict[str, str]]) -> str:
    client = _get_groq_client()
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=messages,
        temperature=0.3,
        max_tokens=MAX_OUTPUT_TOKENS,
    )
    content = response.choices[0].message.content
    return (content or "").strip()


def _stream_groq(messages: list[dict[str, str]]) -> Iterator[str]:
    client = _get_groq_client()
    stream = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=messages,
        temperature=0.3,
        max_tokens=MAX_OUTPUT_TOKENS,
        stream=True,
    )
    for chunk in stream:
        delta = chunk.choices[0].delta.content if chunk.choices else None
        if delta:
            yield delta


def _call_ollama(messages: list[dict[str, str]]) -> str:
    client = _get_ollama_client()
    response = client.chat(
        model=OLLAMA_MODEL,
        messages=messages,
        options={"num_predict": MAX_OUTPUT_TOKENS},
    )
    return response["message"]["content"].strip()


def _stream_ollama(messages: list[dict[str, str]]) -> Iterator[str]:
    client = _get_ollama_client()
    stream = client.chat(
        model=OLLAMA_MODEL,
        messages=messages,
        options={"num_predict": MAX_OUTPUT_TOKENS},
        stream=True,
    )
    for chunk in stream:
        token = chunk.get("message", {}).get("content")
        if token:
            yield token


def _call_llm(messages: list[dict[str, str]]) -> str:
    if LLM_PROVIDER == "groq":
        return _call_groq(messages)
    return _call_ollama(messages)


# --- Core -----------------------------------------------------------------

def _build_retrieval_query(message: str, history: list[ChatMessage]) -> str:
    """Include the previous user turn when the current message is a short follow-up."""
    if len(message.split()) <= 6:
        prev_user = next(
            (m.content for m in reversed(history) if m.role == "user"), None
        )
        if prev_user:
            return f"{prev_user} {message}"
    return message


def _inventory_sources(message: str) -> list[str]:
    """Return full knowledge sources for broad skills/projects requests."""
    text = message.lower()
    wants_skills = any(
        term in text
        for term in ("skill", "skills", "technology", "technologies", "tech stack")
    )
    wants_projects = any(
        term in text
        for term in ("project", "projects", "portfolio", "what has he built")
    )

    sources: list[str] = []
    if wants_skills:
        sources.append("skills.md")
    if wants_projects:
        sources.append("projects.md")
    return sources


def _build_messages(
    message: str, history: list[ChatMessage] | None = None
) -> list[dict[str, str]]:
    """
    Assemble the full chat payload sent to the LLM:
      1. Trim conversation history to `MAX_HISTORY` turns to bound input tokens.
      2. Expand short follow-up questions with the prior user turn before
         running vector retrieval (so "tell me more" still finds the topic).
      3. Ground the current user turn with retrieved knowledge-base chunks.
    """
    trimmed_history = (history or [])[-MAX_HISTORY:]
    retrieval_query = _build_retrieval_query(message, trimmed_history)

    retrieval_started_at = time.perf_counter()
    inventory_sources = _inventory_sources(message)
    chunks = (
        retrieve_sources(inventory_sources)
        if inventory_sources
        else retrieve(retrieval_query)
    )
    logger.info(
        "Chat context retrieval completed in %.2fs (%d chunks)",
        time.perf_counter() - retrieval_started_at,
        len(chunks),
    )
    context = build_context(chunks)

    user_prompt = f"""CONTEXT (Mastewal's knowledge base):
{context}

USER MESSAGE:
{message}

If this is a greeting, small talk, or a general question, reply naturally. If it asks for facts about Mastewal, use only the CONTEXT above and say if you don't have that information.
"""

    messages: list[dict[str, str]] = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]
    for msg in trimmed_history:
        messages.append({"role": msg.role, "content": msg.content})
    messages.append({"role": "user", "content": user_prompt})
    return messages


def ask_llm(message: str, history: list[ChatMessage] | None = None) -> str:
    """Full RAG pipeline returning the complete response."""
    messages = _build_messages(message, history)
    return _call_llm(messages)


def stream_llm(
    message: str, history: list[ChatMessage] | None = None
) -> Iterator[str]:
    """Full RAG pipeline yielding response tokens incrementally."""
    messages = _build_messages(message, history)
    if LLM_PROVIDER == "groq":
        yield from _stream_groq(messages)
    else:
        yield from _stream_ollama(messages)