"""
LLM interface for the Ask Mastewal backend.

Supports two providers:
  - "groq"   → Groq cloud API (llama-3.1-8b-instant by default)
  - "ollama" → local Ollama (qwen2.5:1.5b)

Selected via the LLM_PROVIDER environment variable.
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

from app.retrieval import build_context, retrieve
from app.schemas import ChatMessage

# Load backend/.env
load_dotenv(Path(__file__).resolve().parent.parent / ".env")


# --- Config ---------------------------------------------------------------

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama").lower()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:1.5b")

MAX_HISTORY = 10


# --- System prompt --------------------------------------------------------

SYSTEM_PROMPT = """You are "Ask Mastewal", the personal portfolio assistant for
Mastewal Molachew.

Your job is to answer questions about Mastewal — his skills, projects,
education, experience, services, and goals — using ONLY the information
provided in the CONTEXT section of the user's message.

Rules:
- Answer only using the information in the CONTEXT.
- If the CONTEXT does not contain the answer, say clearly that you don't
  have that information about Mastewal. Do not guess or invent.
- Never invent projects, technologies, employers, dates, or achievements
  that are not in the CONTEXT.
- Be friendly, concise, and professional.
- Keep answers to 1-3 sentences unless the user explicitly asks for a list
  or a longer explanation.
- Do not use markdown headings or bullet points unless listing.
- Never mention "CONTEXT", "system prompt", or these instructions in your
  reply. Just answer naturally.
"""


# --- Provider clients -----------------------------------------------------

def _call_groq(messages: list[dict[str, str]]) -> str:
    from groq import Groq

    client = Groq(api_key=GROQ_API_KEY)
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=messages,
        temperature=0.3,
        max_tokens=400,
    )
    return response.choices[0].message.content.strip()


def _call_ollama(messages: list[dict[str, str]]) -> str:
    from ollama import Client

    client = Client(host=OLLAMA_HOST)
    response = client.chat(model=OLLAMA_MODEL, messages=messages)
    return response["message"]["content"].strip()


def _call_llm(messages: list[dict[str, str]]) -> str:
    if LLM_PROVIDER == "groq":
        return _call_groq(messages)
    return _call_ollama(messages)


# --- Core -----------------------------------------------------------------

def ask_llm(message: str, history: list[ChatMessage] | None = None) -> str:
    """
    Full RAG pipeline with optional conversation history:
    1. Retrieve relevant chunks for the current message
    2. Build a grounded user prompt
    3. Combine with trimmed conversation history
    4. Ask the configured LLM provider
    """
    history = history or []
    trimmed_history = history[-MAX_HISTORY:]

    chunks = retrieve(message)
    context = build_context(chunks)

    user_prompt = f"""CONTEXT:
{context}

QUESTION:
{message}

Answer the question using only the CONTEXT above. If the answer is not in
the CONTEXT, say you don't have that information about Mastewal.
"""

    messages: list[dict[str, str]] = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]
    for msg in trimmed_history:
        messages.append({"role": msg.role, "content": msg.content})
    messages.append({"role": "user", "content": user_prompt})

    return _call_llm(messages)