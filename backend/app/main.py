import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.llm import ask_llm
from app.schemas import ChatRequest, ChatResponse

app = FastAPI(title="Ask Mastewal API", version="0.3.0")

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


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    reply = ask_llm(request.message, request.history)
    return ChatResponse(reply=reply)