from fastapi import APIRouter, Depends, HTTPException, Request

from ophelia.api.auth import AuthenticatedUser, get_current_user
from ophelia.api.runtime import get_user_session
from ophelia.api.schemas import (
    AuthorizeRequest,
    AuthorizeResponseSchema,
    ToolkitConnectionSchema,
)

router = APIRouter(prefix="/connections", tags=["connections"])


@router.get("", response_model=list[ToolkitConnectionSchema])
async def list_connections(
    request: Request,
    user: AuthenticatedUser = Depends(get_current_user),
) -> list[ToolkitConnectionSchema]:
    settings = request.app.state.settings
    session = await get_user_session(request.app, user.user_id)
    details = await session.toolkits(toolkits=settings.composio.toolkits)
    return [
        ToolkitConnectionSchema(
            slug=item.slug,
            name=item.name,
            is_connected=bool(item.connection and item.connection.is_active),
            is_no_auth=item.is_no_auth,
            logo=item.logo,
        )
        for item in details.items
    ]


@router.post("/{toolkit}/authorize", response_model=AuthorizeResponseSchema)
async def authorize_toolkit(
    request: Request,
    toolkit: str,
    body: AuthorizeRequest | None = None,
    user: AuthenticatedUser = Depends(get_current_user),
) -> AuthorizeResponseSchema:
    settings = request.app.state.settings
    if toolkit not in settings.composio.toolkits:
        raise HTTPException(status_code=400, detail="Unsupported toolkit")
    session = await get_user_session(request.app, user.user_id)
    callback = (
        body.callback_url
        if body is not None and body.callback_url
        else (str(settings.composio.callback_url) if settings.composio.callback_url else None)
    )
    conn_request = await session.authorize(toolkit, callback_url=callback)
    return AuthorizeResponseSchema(
        toolkit=toolkit,
        connection_id=conn_request.id,
        redirect_url=conn_request.redirect_url,
    )
