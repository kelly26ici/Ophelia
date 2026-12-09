from datetime import UTC, datetime

from fastapi import APIRouter, Request

from ophelia.api.schemas import AssistantSchema, AssistantSearchRequest

router = APIRouter(prefix="/assistants", tags=["assistants"])


def _default_assistant(request: Request) -> AssistantSchema:
    settings = request.app.state.settings
    now = datetime.now(UTC)
    return AssistantSchema(
        assistant_id=settings.assistant_id,
        graph_id=settings.assistant_id,
        name=settings.app_name,
        description="Ophelia LangChain + LangMem assistant",
        created_at=now,
        updated_at=now,
    )


@router.post("/search", response_model=list[AssistantSchema])
async def search_assistants(
    request: Request,
    _: AssistantSearchRequest | None = None,
) -> list[AssistantSchema]:
    return [_default_assistant(request)]


@router.get("/{assistant_id}", response_model=AssistantSchema)
async def get_assistant(request: Request, assistant_id: str) -> AssistantSchema:
    assistant = _default_assistant(request)
    assistant.assistant_id = assistant_id
    return assistant


@router.get("/{assistant_id}/graph")
async def get_assistant_graph(assistant_id: str) -> dict[str, list[object]]:
    return {"nodes": [], "edges": []}
