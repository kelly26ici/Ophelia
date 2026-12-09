from typing import Any

from psycopg.types.json import Jsonb
from psycopg_pool import AsyncConnectionPool


async def ensure_tables(pool: AsyncConnectionPool) -> None:
    async with pool.connection() as conn:
        await conn.execute("CREATE EXTENSION IF NOT EXISTS vector;")
        await conn.execute(
            """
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
            """
        )
        await conn.execute(
            """
            CREATE TABLE IF NOT EXISTS ophelia_runs (
                run_id TEXT PRIMARY KEY,
                thread_id TEXT NOT NULL REFERENCES ophelia_threads(thread_id) ON DELETE CASCADE,
                assistant_id TEXT NOT NULL DEFAULT 'ophelia',
                status TEXT NOT NULL DEFAULT 'pending',
                metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            );
            """
        )


async def create_thread(
    pool: AsyncConnectionPool,
    *,
    thread_id: str,
    user_id: str,
    assistant_id: str,
    metadata: dict[str, Any],
) -> dict[str, Any]:
    async with pool.connection() as conn:
        cur = await conn.execute(
            """
            INSERT INTO ophelia_threads (thread_id, assistant_id, graph_id, user_id, metadata)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (thread_id) DO UPDATE SET updated_at = NOW()
            RETURNING *;
            """,
            (thread_id, assistant_id, assistant_id, user_id, Jsonb(metadata)),
        )
        row = await cur.fetchone()
    return dict(row)


async def get_thread(pool: AsyncConnectionPool, thread_id: str) -> dict[str, Any] | None:
    async with pool.connection() as conn:
        cur = await conn.execute(
            "SELECT * FROM ophelia_threads WHERE thread_id = %s;",
            (thread_id,),
        )
        row = await cur.fetchone()
    return dict(row) if row is not None else None


async def search_threads(
    pool: AsyncConnectionPool,
    *,
    metadata: dict[str, Any] | None = None,
    limit: int = 100,
    offset: int = 0,
) -> list[dict[str, Any]]:
    async with pool.connection() as conn:
        if metadata:
            cur = await conn.execute(
                """
                SELECT * FROM ophelia_threads
                WHERE metadata @> %s
                ORDER BY updated_at DESC
                LIMIT %s OFFSET %s;
                """,
                (Jsonb(metadata), limit, offset),
            )
        else:
            cur = await conn.execute(
                """
                SELECT * FROM ophelia_threads
                ORDER BY updated_at DESC
                LIMIT %s OFFSET %s;
                """,
                (limit, offset),
            )
        rows = await cur.fetchall()
    return [dict(row) for row in rows]


async def update_thread_state(
    pool: AsyncConnectionPool,
    *,
    thread_id: str,
    values: dict[str, Any],
    status: str,
) -> None:
    async with pool.connection() as conn:
        await conn.execute(
            """
            UPDATE ophelia_threads
            SET values = %s, status = %s, updated_at = NOW()
            WHERE thread_id = %s;
            """,
            (Jsonb(values), status, thread_id),
        )


async def delete_thread(pool: AsyncConnectionPool, thread_id: str) -> bool:
    async with pool.connection() as conn:
        cur = await conn.execute(
            "DELETE FROM ophelia_threads WHERE thread_id = %s RETURNING thread_id;",
            (thread_id,),
        )
        row = await cur.fetchone()
    return row is not None


async def create_run(
    pool: AsyncConnectionPool,
    *,
    run_id: str,
    thread_id: str,
    assistant_id: str,
    metadata: dict[str, Any],
) -> dict[str, Any]:
    async with pool.connection() as conn:
        cur = await conn.execute(
            """
            INSERT INTO ophelia_runs (run_id, thread_id, assistant_id, status, metadata)
            VALUES (%s, %s, %s, 'running', %s)
            RETURNING *;
            """,
            (run_id, thread_id, assistant_id, Jsonb(metadata)),
        )
        row = await cur.fetchone()
    return dict(row)


async def update_run_status(
    pool: AsyncConnectionPool,
    *,
    run_id: str,
    status: str,
) -> None:
    async with pool.connection() as conn:
        await conn.execute(
            """
            UPDATE ophelia_runs
            SET status = %s, updated_at = NOW()
            WHERE run_id = %s;
            """,
            (status, run_id),
        )
