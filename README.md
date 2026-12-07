# Ask Mastewal

A full-stack **Retrieval-Augmented Generation (RAG)** portfolio chatbot that answers questions about **Mastewal Molachew** from a structured Markdown knowledge base, with real-time token streaming, conversation memory, and multi-provider LLM/embedding support.

---

## How It Works

### 1. Offline Indexing Pipeline (`knowledge/` → PostgreSQL + `pgvector`)
1. **Chunking (`backend/scripts/chunker.py`):** Reads Markdown files in `knowledge/` and splits them by `##` / `###` headings into ~600-character chunks while preserving source and heading metadata.
2. **Embedding (`backend/scripts/embedder.py`):** Converts each chunk into a 768-dimensional vector using the configured provider (`jina`, `gemini`, or local `ollama`) and saves the output to `backend/data/embeddings.json`.
3. **Ingestion (`backend/scripts/ingest.py` / `ingest_neon.py`):** Loads the vectors into the `chunks` table in PostgreSQL (`pgvector`).

### 2. Live Query & Streaming Pipeline (User → Next.js → FastAPI → LLM)
```text
User Question
   │
   ▼
Next.js UI (ChatContainer.tsx)
   │  POST /chat/stream  (with last 10 messages of history + AbortController)
   ▼
FastAPI (main.py) ──► Rate limiter (20 req/min per IP)
   │
   ├──► 1. Embed query (app/embeddings.py)
   ├──► 2. Cosine similarity search in pgvector (app/retrieval.py, min_similarity >= 0.25)
   ├──► 3. Build grounded prompt + trimmed history (app/llm.py)
   └──► 4. Stream tokens via Groq or Ollama as Server-Sent Events (SSE)
   │
   ▼
Next.js UI renders tokens word-by-word in real time (with Stop button + localStorage history)
```

---

## Project Structure

```text
my-chatbot/
├── knowledge/                 # Personal knowledge base in Markdown
│   ├── about.md
│   ├── education.md
│   ├── faq.md
│   ├── goals.md
│   ├── projects.md
│   ├── services.md
│   └── skills.md
│
├── backend/                   # FastAPI + RAG + PostgreSQL/pgvector
│   ├── app/
│   │   ├── main.py            # FastAPI app, CORS, rate limiting, /chat & /chat/stream
│   │   ├── llm.py             # Prompt assembly, history trimming, Groq/Ollama streaming
│   │   ├── retrieval.py       # pgvector cosine similarity search + context builder
│   │   ├── embeddings.py      # Embedding provider abstraction (Jina, Gemini, Ollama)
│   │   ├── db.py              # PostgreSQL connection (DATABASE_URL or local DB_* vars)
│   │   └── schemas.py         # Pydantic request/response validation
│   ├── scripts/
│   │   ├── chunker.py         # Markdown-aware text chunker
│   │   ├── embedder.py        # Generates backend/data/embeddings.json
│   │   ├── ingest.py          # Loads embeddings into local PostgreSQL
│   │   ├── ingest_neon.py     # Loads embeddings into Neon PostgreSQL
│   │   ├── search.py          # CLI vector search over embeddings.json
│   │   └── search_db.py       # CLI vector search directly against PostgreSQL
│   ├── data/
│   │   └── schema.sql         # pgvector table definition
│   ├── .env.example           # Environment variable template
│   ├── render.yaml            # Render deployment configuration
│   └── requirements.txt       # Python dependencies
│
└── frontend/                  # Next.js (App Router) + Tailwind CSS chat UI
    └── src/app/
        ├── page.tsx
        └── components/
            ├── ChatContainer.tsx      # SSE streaming, AbortController, localStorage history
            ├── ChatHeader.tsx         # Header + New Chat button
            ├── ChatInput.tsx          # Auto-resizing input + SEND / STOP button
            ├── MessageList.tsx        # Session marker, message stream, typing indicator
            ├── MessageBubble.tsx      # Markdown rendering + copy-to-clipboard
            ├── SuggestedQuestions.tsx # Quick starter prompts
            └── TypingIndicator.tsx    # Animated processing indicator
```

---

## Features

- **Real-time SSE Streaming:** Tokens stream word-by-word from FastAPI (`/chat/stream`) to the UI.
- **Stop Generation & Timeouts:** Cancel an in-flight response anytime via the **STOP** button (`AbortController`). The browser allows up to 150 seconds without stream data, then reports a timeout separately from a manual stop. The backend logs time-to-first-token and total stream duration.
- **Conversation Memory & Persistence:** Sends the last 10 turns to the LLM for context and persists chat history in `localStorage` (`⌘K` / `Ctrl+K` or **New Chat** to reset).
- **Grounded RAG Retrieval:** Filters `pgvector` matches by a minimum similarity threshold (`0.25`) and expands short follow-up questions with the prior user turn.
- **Multi-Provider Support:** Switch between **Groq** / **Ollama** for LLMs and **Jina** / **Gemini** / **Ollama** for embeddings via environment variables.
- **Security & Validation:** Pydantic input/history bounds, per-IP rate limiting (`429`), and clean error responses.

---

## Quick Start

### 1. Backend Setup

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Fill in your API keys and DB settings in backend/.env
```

Initialize PostgreSQL with `backend/data/schema.sql`, then embed & ingest the knowledge base:

```powershell
python scripts/embedder.py
python scripts/ingest.py          # or ingest_neon.py for Neon
```

Start the API server:

```powershell
uvicorn app.main:app --reload
```

### 2. Frontend Setup

```powershell
cd frontend
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000). Set `NEXT_PUBLIC_API_URL` in `frontend/.env.local` if the backend runs on a non-default URL.
