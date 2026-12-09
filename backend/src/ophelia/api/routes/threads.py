from uuid import uuid4

from fastapi import APIRouter, HTTPException, Request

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
async def create_thread_route(request: Request, body: ThreadCreateRequest) -> ThreadSchema:
    settings = request.app.state.settings
    pool = request.app.state.pool
    thread_id = body.thread_id or str(uuid4())
    metadata = {
        "graph_id": settings.assistant_id,
        "assistant_id": settings.assistant_id,
        **body.metadata,
    }
    row = await create_thread(
        pool,
        thread_id=thread_id,
        user_id=settings.user.user_id,
        assistant_id=settings.assistant_id,
        metadata=metadata,
    )
    return ThreadSchema.model_validate(row)


@router.post("/search", response_model=list[ThreadSchema])
async def search_threads_route(request: Request, body: ThreadSearchRequest) -> list[ThreadSchema]:
    rows = await search_threads(
        request.app.state.pool,
        metadata=body.metadata,
        limit=body.limit,
        offset=body.offset,
    )
    return [ThreadSchema.model_validate(row) for row in rows]


@router.get("/{thread_id}", response_model=ThreadSchema)
async def get_thread_route(request: Request, thread_id: str) -> ThreadSchema:
    row = await get_thread(request.app.state.pool, thread_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Thread not found")
    return ThreadSchema.model_validate(row)


@router.get("/{thread_id}/state", response_model=ThreadStateSchema)
async def get_thread_state_route(request: Request, thread_id: str) -> ThreadStateSchema:
    config = {"configurable": {"thread_id": thread_id}}
    snapshot = await request.app.state.agent.aget_state(config)
    return snapshot_to_thread_state(snapshot, thread_id)


@router.get("/{thread_id}/history", response_model=list[ThreadStateSchema])
async def get_thread_history_route(
    request: Request,
    thread_id: str,
    limit: int = 10,
) -> list[ThreadStateSchema]:
    config = {"configurable": {"thread_id": thread_id}}
    return [
        snapshot_to_thread_state(snapshot, thread_id)
        async for snapshot in request.app.state.agent.aget_state_history(config, limit=limit)
    ]


@router.post("/{thread_id}/history", response_model=list[ThreadStateSchema])
async def post_thread_history_route(
    request: Request,
    thread_id: str,
    body: ThreadHistoryRequest | None = None,
) -> list[ThreadStateSchema]:
    limit = body.limit if body is not None else 10
    config = {"configurable": {"thread_id": thread_id}}
    return [
        snapshot_to_thread_state(snapshot, thread_id)
        async for snapshot in request.app.state.agent.aget_state_history(config, limit=limit)
    ]


@router.delete("/{thread_id}")
async def delete_thread_route(request: Request, thread_id: str) -> dict[str, bool]:
    deleted = await delete_thread(request.app.state.pool, thread_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Thread not found")
    return {"deleted": True}
