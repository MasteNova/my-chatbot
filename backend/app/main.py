"""
FastAPI entrypoint for the Ask Mastewal RAG chatbot API.

Endpoints:
  - GET  /health       Liveness check for hosting platforms (e.g. Render)
  - POST /chat         Standard request/response chat endpoint
  - POST /chat/stream  Server-Sent Events (SSE) endpoint that streams tokens
                       in real time as the LLM generates them
"""

import json
import logging
import os
import time
from collections import defaultdict, deque

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from app.llm import ask_llm, stream_llm
from app.schemas import ChatRequest, ChatResponse

logger = logging.getLogger(__name__)

app = FastAPI(title="Ask Mastewal API", version="0.4.0")

# Allowed origins — localhost during dev, Vercel in production.
ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

extra = os.getenv("CORS_ORIGINS", "")
if extra:
    ALLOWED_ORIGINS.extend(
        o.strip() for o in extra.split(",") if o.strip()
    )

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Simple in-memory per-IP rate limiter
RATE_LIMIT_REQUESTS = int(os.getenv("RATE_LIMIT_REQUESTS", "20"))
RATE_LIMIT_WINDOW = int(os.getenv("RATE_LIMIT_WINDOW", "60"))
_rate_buckets: dict[str, deque[float]] = defaultdict(deque)


def _check_rate_limit(req: Request) -> None:
    """
    Sliding-window rate limiter keyed by client IP.
    Drops timestamps older than RATE_LIMIT_WINDOW and rejects with HTTP 429
    if the remaining request count reaches RATE_LIMIT_REQUESTS.
    """
    forwarded = req.headers.get("x-forwarded-for")
    client_ip = (
        forwarded.split(",")[0].strip()
        if forwarded
        else (req.client.host if req.client else "unknown")
    )
    now = time.monotonic()
    bucket = _rate_buckets[client_ip]
    while bucket and now - bucket[0] > RATE_LIMIT_WINDOW:
        bucket.popleft()
    if len(bucket) >= RATE_LIMIT_REQUESTS:
        raise HTTPException(
            status_code=429,
            detail="Too many requests. Please wait a moment and try again.",
        )
    bucket.append(now)


@app.api_route("/health", methods=["GET", "HEAD"])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest, req: Request) -> ChatResponse:
    _check_rate_limit(req)
    try:
        reply = ask_llm(request.message, request.history)
        return ChatResponse(reply=reply)
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Chat request failed: %s", exc)
        raise HTTPException(
            status_code=502,
            detail="Failed to generate response. Please try again shortly.",
        ) from exc


@app.post("/chat/stream")
def chat_stream(request: ChatRequest, req: Request) -> StreamingResponse:
    _check_rate_limit(req)

    def event_generator():
        started_at = time.perf_counter()
        first_token = True
        try:
            yield ": connected\n\n"
            for token in stream_llm(request.message, request.history):
                if first_token:
                    first_token = False
                    logger.info(
                        "Chat stream produced its first token after %.2fs",
                        time.perf_counter() - started_at,
                    )
                yield f"data: {json.dumps({'token': token})}\n\n"
            yield f"data: {json.dumps({'done': True})}\n\n"
            logger.info(
                "Chat stream completed in %.2fs",
                time.perf_counter() - started_at,
            )
        except Exception as exc:
            logger.exception(
                "Streaming chat failed after %.2fs: %s",
                time.perf_counter() - started_at,
                exc,
            )
            yield f"data: {json.dumps({'error': 'Failed to generate response.'})}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )