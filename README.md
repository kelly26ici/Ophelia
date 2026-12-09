# Ophelia

Monorepo split by deployment target:

- [backend/](backend/) — FastAPI + LangChain `create_agent` + `langmem` + Neon Postgres + MCPs (Render Web Service, Root Directory: `backend`)
- [frontend/](frontend/) — Official Agent Chat UI (Vercel, Root Directory: `frontend`)
- [database/](database/) — Neon Postgres SQL migrations (`pgvector`, `ophelia_threads`, `ophelia_runs`)
