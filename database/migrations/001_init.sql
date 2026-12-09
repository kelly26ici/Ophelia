-- Neon Postgres initial schema for Ophelia
-- LangGraph checkpointer (checkpoints, checkpoint_blobs, checkpoint_writes)
-- and store tables are provisioned by AsyncPostgresSaver.setup() and AsyncPostgresStore.setup().

CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS ophelia_threads (
    thread_id TEXT PRIMARY KEY,
    assistant_id TEXT NOT NULL DEFAULT 'ophelia',
    graph_id TEXT NOT NULL DEFAULT 'ophelia',
    user_id TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'idle',
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    values JSONB NOT NULL DEFAULT '{}'::jsonb,
    interrupts JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_ophelia_threads_user_updated
    ON ophelia_threads (user_id, updated_at DESC);

CREATE TABLE IF NOT EXISTS ophelia_runs (
    run_id TEXT PRIMARY KEY,
    thread_id TEXT NOT NULL REFERENCES ophelia_threads(thread_id) ON DELETE CASCADE,
    user_id TEXT NOT NULL,
    assistant_id TEXT NOT NULL DEFAULT 'ophelia',
    status TEXT NOT NULL DEFAULT 'pending',
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_ophelia_runs_thread_created
    ON ophelia_runs (thread_id, created_at DESC);
