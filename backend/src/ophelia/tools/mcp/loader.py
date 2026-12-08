from fastmcp.client.group import ClientGroup
from langchain.mcp import MCPAdapter
from langchain_core.tools import BaseTool

from ophelia.config import Settings
from ophelia.tools.mcp.composio import build_composio_whatsapp_client
from ophelia.tools.mcp.maps import build_maps_client
from ophelia.tools.mcp.workspace import build_workspace_clients


async def load_mcp_tools(settings: Settings) -> list[BaseTool]:
    clients = {
        "composio_whatsapp": await build_composio_whatsapp_client(settings),
        "google_maps": build_maps_client(settings),
        **build_workspace_clients(settings),
    }
    async with MCPAdapter(ClientGroup(clients)) as adapter:
        return await adapter.list_tools()
