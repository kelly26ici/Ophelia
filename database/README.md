# Database (Neon Postgres)

Run migrations in order in Neon SQL Editor:

1. [001_init.sql](migrations/001_init.sql) — `pgvector`, `ophelia_threads`, `ophelia_runs`
2. [002_better_auth.sql](migrations/002_better_auth.sql) — Better Auth `user`, `session`, `account`, `verification`, `jwks`

`AsyncPostgresSaver.setup()` and `AsyncPostgresStore.setup()` provision LangGraph checkpoint and LangMem store tables on backend startup.
