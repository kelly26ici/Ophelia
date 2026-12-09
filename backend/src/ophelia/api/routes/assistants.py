from datetime import UTC, datetime

from fastapi import APIRouter, Depends, Request

from ophelia.api.auth import AuthenticatedUser, get_current_user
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
    _user: AuthenticatedUser = Depends(get_current_user),
) -> list[AssistantSchema]:
    return [_default_assistant(request)]


@router.get("/{assistant_id}", response_model=AssistantSchema)
async def get_assistant(
    request: Request,
    assistant_id: str,
    _user: AuthenticatedUser = Depends(get_current_user),
) -> AssistantSchema:
    assistant = _default_assistant(request)
    assistant.assistant_id = assistant_id
    return assistant


@router.get("/{assistant_id}/graph")
async def get_assistant_graph(
    assistant_id: str,
    _user: AuthenticatedUser = Depends(get_current_user),
) -> dict[str, list[object]]:
    return {"nodes": [], "edges": []}
