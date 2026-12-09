from fastapi import APIRouter, Depends, HTTPException, Request

from ophelia.api.auth import AuthenticatedUser, get_current_user
from ophelia.api.schemas import MemoryItemSchema

router = APIRouter(prefix="/memories", tags=["memories"])


@router.get("", response_model=list[MemoryItemSchema])
async def list_own_memories(
    request: Request,
    limit: int = 50,
    user: AuthenticatedUser = Depends(get_current_user),
) -> list[MemoryItemSchema]:
    settings = request.app.state.settings
    namespace = (settings.memory.namespace_prefix, user.user_id)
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


@router.get("/{user_id}", response_model=list[MemoryItemSchema])
async def list_memories_for_user(
    request: Request,
    user_id: str,
    limit: int = 50,
    user: AuthenticatedUser = Depends(get_current_user),
) -> list[MemoryItemSchema]:
    if user_id != user.user_id:
        raise HTTPException(status_code=403, detail="Forbidden")
    return await list_own_memories(request=request, limit=limit, user=user)
