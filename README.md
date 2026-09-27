# Ask Mastewal

A portfolio chatbot that answers questions about Mastewal Molachew using a
Retrieval-Augmented Generation (RAG) pipeline over a personal knowledge base.

## Structure

- `frontend/` — Next.js chat UI
- `backend/` — FastAPI backend + LLM integration + RAG
- `knowledge/` — Markdown knowledge base (see `knowledge/README.md`)

## Status
## Status

- Phase 1 — Knowledge base: ✅
- Phase 2 — Chat UI: ✅
- Phase 3 — FastAPI backend + frontend wiring: ✅
- Phase 4 — Local LLM (Ollama + qwen2.5:1.5b): ✅
- Phase 5 — Embeddings: 🚧 next
- Phase 6+ — pgvector, RAG, memory, deploy: planned

### Ollama (required for the backend)

Install Ollama and pull the model:

```powershell
ollama pull qwen2.5:1.5b