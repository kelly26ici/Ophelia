# Database (Neon Postgres)

Run [001_init.sql](migrations/001_init.sql) in Neon SQL Editor (or let the backend apply it on startup).

`AsyncPostgresSaver.setup()` and `AsyncPostgresStore.setup()` provision LangGraph checkpoint and LangMem store tables on first boot.
