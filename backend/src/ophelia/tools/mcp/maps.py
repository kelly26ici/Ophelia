from fastmcp.client import Client
from fastmcp.client.transports import StreamableHttpTransport

from ophelia.config import Settings, constants
from ophelia.tools.mcp.models import McpEndpoint


def build_maps_client(settings: Settings) -> Client:
    endpoint = McpEndpoint(
        name="google_maps",
        url=settings.maps.url,
        headers={constants.MAPS_API_KEY_HEADER: settings.maps.api_key.get_secret_value()},
    )
    return Client(StreamableHttpTransport(url=str(endpoint.url), headers=endpoint.headers))
