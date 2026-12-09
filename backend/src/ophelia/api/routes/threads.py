from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Request

from ophelia.api.auth import AuthenticatedUser, get_current_user
from ophelia.api.runtime import get_user_agent
from ophelia.api.schemas import (
    ThreadCreateRequest,
    ThreadHistoryRequest,
    ThreadSchema,
    ThreadSearchRequest,
    ThreadStateSchema,
)
from ophelia.api.serializers import snapshot_to_thread_state
from ophelia.database import create_thread, delete_thread, get_thread, search_threads

router = APIRouter(prefix="/threads", tags=["threads"])


@router.post("", response_model=ThreadSchema)
async def create_thread_route(
    request: Request,
    body: ThreadCreateRequest,
    user: AuthenticatedUser = Depends(get_current_user),
) -> ThreadSchema:
    settings = request.app.state.settings
    pool = request.app.state.pool
    thread_id = body.thread_id or str(uuid4())
    metadata = {
        "graph_id": settings.assistant_id,
        "assistant_id": settings.assistant_id,
        **body.metadata,
    }
    try:
        row = await create_thread(
            pool,
            thread_id=thread_id,
            user_id=user.user_id,
            assistant_id=settings.assistant_id,
            metadata=metadata,
        )
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail="Forbidden") from exc
    return ThreadSchema.model_validate(row)


@router.post("/search", response_model=list[ThreadSchema])
async def search_threads_route(
    request: Request,
    body: ThreadSearchRequest,
    user: AuthenticatedUser = Depends(get_current_user),
) -> list[ThreadSchema]:
    rows = await search_threads(
        request.app.state.pool,
        user_id=user.user_id,
        metadata=body.metadata,
        limit=body.limit,
        offset=body.offset,
    )
    return [ThreadSchema.model_validate(row) for row in rows]


@router.get("/{thread_id}", response_model=ThreadSchema)
async def get_thread_route(
    request: Request,
    thread_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
) -> ThreadSchema:
    row = await get_thread(request.app.state.pool, thread_id, user_id=user.user_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Thread not found")
    return ThreadSchema.model_validate(row)


@router.get("/{thread_id}/state", response_model=ThreadStateSchema)
async def get_thread_state_route(
    request: Request,
    thread_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
) -> ThreadStateSchema:
    row = await get_thread(request.app.state.pool, thread_id, user_id=user.user_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Thread not found")
    agent = await get_user_agent(request.app, user.user_id)
    snapshot = await agent.aget_state({"configurable": {"thread_id": thread_id}})
    return snapshot_to_thread_state(snapshot, thread_id)


@router.get("/{thread_id}/history", response_model=list[ThreadStateSchema])
async def get_thread_history_route(
    request: Request,
    thread_id: str,
    limit: int = 10,
    user: AuthenticatedUser = Depends(get_current_user),
) -> list[ThreadStateSchema]:
    row = await get_thread(request.app.state.pool, thread_id, user_id=user.user_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Thread not found")
    agent = await get_user_agent(request.app, user.user_id)
    config = {"configurable": {"thread_id": thread_id}}
    return [
        snapshot_to_thread_state(snapshot, thread_id)
        async for snapshot in agent.aget_state_history(config, limit=limit)
    ]


@router.post("/{thread_id}/history", response_model=list[ThreadStateSchema])
async def post_thread_history_route(
    request: Request,
    thread_id: str,
    body: ThreadHistoryRequest | None = None,
    user: AuthenticatedUser = Depends(get_current_user),
) -> list[ThreadStateSchema]:
    row = await get_thread(request.app.state.pool, thread_id, user_id=user.user_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Thread not found")
    agent = await get_user_agent(request.app, user.user_id)
    limit = body.limit if body is not None else 10
    config = {"configurable": {"thread_id": thread_id}}
    return [
        snapshot_to_thread_state(snapshot, thread_id)
        async for snapshot in agent.aget_state_history(config, limit=limit)
    ]


@router.delete("/{thread_id}")
async def delete_thread_route(
    request: Request,
    thread_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
) -> dict[str, bool]:
    deleted = await delete_thread(request.app.state.pool, thread_id, user_id=user.user_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Thread not found")
    return {"deleted": True}
