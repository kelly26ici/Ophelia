from composio import AsyncComposio
from fastmcp.client import Client
from fastmcp.client.transports import StreamableHttpTransport

from ophelia.config import Settings
from ophelia.tools.mcp.models import McpEndpoint


async def build_composio_whatsapp_client(settings: Settings) -> Client:
    async with AsyncComposio(api_key=settings.composio.api_key.get_secret_value()) as composio:
        session = await composio.create(
            user_id=settings.user.user_id,
            toolkits=[settings.composio.whatsapp_toolkit],
            manage_connections=settings.composio.manage_connections,
            mcp=True,
        )
    headers = {k: v for k, v in (session.mcp.headers or {}).items() if v is not None}
    endpoint = McpEndpoint(name="composio_whatsapp", url=session.mcp.url, headers=headers)
    return Client(StreamableHttpTransport(url=str(endpoint.url), headers=endpoint.headers))
