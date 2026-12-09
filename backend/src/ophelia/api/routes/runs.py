import json
from collections.abc import AsyncIterator
from typing import Any
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse
from langgraph.types import Command

from ophelia.api.schemas import RunStreamRequest
from ophelia.api.serializers import serialize_values
from ophelia.database import (
    create_run,
    create_thread,
    get_thread,
    update_run_status,
    update_thread_state,
)

router = APIRouter(tags=["runs"])


def _sse(event: str, data: Any) -> str:
    payload = "" if data == "" else json.dumps(data, default=str)
    return f"event: {event}\ndata: {payload}\n\n"


async def _stream_response(request: Request, thread_id: str | None, body: RunStreamRequest) -> StreamingResponse:
    settings = request.app.state.settings
    pool = request.app.state.pool
    agent = request.app.state.agent

    resolved_thread_id = thread_id or str(uuid4())
    existing = await get_thread(pool, resolved_thread_id)
    if existing is None:
        if thread_id is not None and body.if_not_exists == "reject":
            raise HTTPException(status_code=404, detail="Thread not found")
        await create_thread(
            pool,
            thread_id=resolved_thread_id,
            user_id=settings.user.user_id,
            assistant_id=body.assistant_id,
            metadata={
                "graph_id": body.assistant_id,
                "assistant_id": body.assistant_id,
                **body.metadata,
            },
        )

    run_id = str(uuid4())
    await create_run(
        pool,
        run_id=run_id,
        thread_id=resolved_thread_id,
        assistant_id=body.assistant_id,
        metadata=body.metadata,
    )

    graph_input: Any = Command(**body.command) if body.command else body.input
    config = {
        **body.config,
        "run_id": run_id,
        "configurable": {
            **body.config.get("configurable", {}),
            "thread_id": resolved_thread_id,
            "user_id": settings.user.user_id,
        },
        "metadata": {
            "thread_id": resolved_thread_id,
            "user_id": settings.user.user_id,
            "model": settings.nvidia.chat_model,
            **body.metadata,
        },
    }

    async def event_stream() -> AsyncIterator[str]:
        yield _sse("metadata", {"run_id": run_id, "thread_id": resolved_thread_id})
        latest_values: dict[str, Any] = {}
        async for mode, chunk in agent.astream(
            graph_input,
            config=config,
            stream_mode=["values", "messages"],
        ):
            if mode == "messages":
                msg, meta = chunk
                msg_data = msg.model_dump() if hasattr(msg, "model_dump") else msg
                yield _sse("messages", [msg_data, meta])
            elif mode == "values" and isinstance(chunk, dict):
                latest_values = serialize_values(chunk)
                yield _sse("values", latest_values)
        await update_thread_state(
            pool,
            thread_id=resolved_thread_id,
            values=latest_values,
            status="idle",
        )
        await update_run_status(pool, run_id=run_id, status="success")
        yield _sse("end", "")

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.post("/threads/{thread_id}/runs/stream")
async def stream_thread_run(
    request: Request,
    thread_id: str,
    body: RunStreamRequest,
) -> StreamingResponse:
    return await _stream_response(request, thread_id, body)


@router.post("/runs/stream")
async def stream_stateless_run(request: Request, body: RunStreamRequest) -> StreamingResponse:
    return await _stream_response(request, None, body)
