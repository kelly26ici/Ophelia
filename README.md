# Ophelia

Monorepo split by deployment target:

- [backend/](backend/) — FastAPI + LangChain `create_agent` + `langmem` + MCPs (Render Web Service)
- [frontend/](frontend/) — Agent Chat UI (Vercel)
- [database/](database/) — Neon Postgres SQL migrations (`pgvector`, threads, runs)
