# Ask Mastewal

A portfolio chatbot that answers questions about Mastewal Molachew using a
Retrieval-Augmented Generation (RAG) pipeline over a personal knowledge base.

## Structure

- `frontend/` — Next.js chat UI
- `backend/` — FastAPI backend + LLM integration + RAG
- `knowledge/` — Markdown knowledge base (see `knowledge/README.md`)

## How to run locally

### Backend

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload