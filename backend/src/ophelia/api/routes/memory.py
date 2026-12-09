from fastapi import APIRouter, Request

from ophelia.api.schemas import MemoryItemSchema

router = APIRouter(prefix="/memories", tags=["memories"])


@router.get("/{user_id}", response_model=list[MemoryItemSchema])
async def list_memories(request: Request, user_id: str, limit: int = 50) -> list[MemoryItemSchema]:
    settings = request.app.state.settings
    namespace = (settings.memory.namespace_prefix, user_id)
    items = await request.app.state.store.asearch(namespace, limit=limit)
    return [
        MemoryItemSchema(
            namespace=item.namespace,
            key=item.key,
            value=item.value,
            created_at=item.created_at,
            updated_at=item.updated_at,
        )
        for item in items
    ]
