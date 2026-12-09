from langchain_nvidia_ai_endpoints import NVIDIAEmbeddings
from langgraph.store.postgres.aio import AsyncPostgresStore
from psycopg_pool import AsyncConnectionPool

from ophelia.config import Settings


async def init_store(pool: AsyncConnectionPool, settings: Settings) -> AsyncPostgresStore:
    embeddings = NVIDIAEmbeddings(
        model=settings.memory.embedding_model,
        api_key=settings.nvidia.api_key.get_secret_value(),
        base_url=str(settings.nvidia.base_url) if settings.nvidia.base_url else None,
        dimensions=settings.memory.embedding_dims,
        truncate="END",
    )
    store = AsyncPostgresStore(
        pool,
        index={
            "dims": settings.memory.embedding_dims,
            "embed": embeddings,
        },
    )
    await store.setup()
    return store
