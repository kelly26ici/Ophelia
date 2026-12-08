from langgraph.checkpoint.memory import InMemorySaver
from langgraph.store.memory import InMemoryStore

from ophelia.config import Settings


def build_memory_store(settings: Settings) -> InMemoryStore:
    return InMemoryStore(
        index={
            "dims": settings.memory.embedding_dims,
            "embed": settings.memory.embedding_model,
        }
    )


def build_checkpointer() -> InMemorySaver:
    return InMemorySaver()
