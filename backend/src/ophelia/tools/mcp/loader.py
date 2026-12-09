from composio import AsyncComposio
from composio.core.models.tool_router import ToolRouterSessionWithMcp
from fastmcp.client.group import ClientGroup
from langchain.mcp import MCPAdapter
from langchain_core.tools import BaseTool

from ophelia.config import Settings
from ophelia.tools.mcp.composio import composio_mcp_client, create_composio_session
from ophelia.tools.mcp.maps import build_maps_client


async def load_user_mcp_tools(
    composio: AsyncComposio,
    settings: Settings,
    user_id: str,
) -> tuple[ToolRouterSessionWithMcp, list[BaseTool]]:
    session = await create_composio_session(composio, settings, user_id)
    clients = {
        "composio": composio_mcp_client(session),
        "google_maps": build_maps_client(settings),
    }
    async with MCPAdapter(ClientGroup(clients)) as adapter:
        tools = await adapter.list_tools()
    return session, tools
