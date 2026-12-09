from composio import AsyncComposio
from composio.core.models.tool_router import ToolRouterSessionWithMcp
from fastmcp.client import Client
from fastmcp.client.transports import StreamableHttpTransport

from ophelia.config import Settings
from ophelia.tools.mcp.models import McpEndpoint


async def create_composio_session(
    composio: AsyncComposio,
    settings: Settings,
    user_id: str,
) -> ToolRouterSessionWithMcp:
    return await composio.create(
        user_id=user_id,
        toolkits=settings.composio.toolkits,
        manage_connections=settings.composio.manage_connections,
        mcp=True,
    )


def composio_mcp_client(session: ToolRouterSessionWithMcp) -> Client:
    headers = {k: v for k, v in (session.mcp.headers or {}).items() if v is not None}
    endpoint = McpEndpoint(name="composio", url=session.mcp.url, headers=headers)
    return Client(StreamableHttpTransport(url=str(endpoint.url), headers=endpoint.headers))
