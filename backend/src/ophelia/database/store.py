from langgraph.store.postgres.aio import AsyncPostgresStore
from psycopg_pool import AsyncConnectionPool

from ophelia.config import Settings


async def init_store(pool: AsyncConnectionPool, settings: Settings) -> AsyncPostgresStore:
    store = AsyncPostgresStore(
        pool,
        index={
            "dims": settings.memory.embedding_dims,
            "embed": settings.memory.embedding_model,
        },
    )
    await store.setup()
    return store
