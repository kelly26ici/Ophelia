from fastmcp.client import Client
from fastmcp.client.auth import BearerAuth, OAuth

from ophelia.config import Settings, constants
from ophelia.tools.mcp.models import McpEndpoint


def _workspace_url(service: str, self_mode: bool) -> str:
    url = constants.GOOGLE_WORKSPACE_MCP_URLS[service]
    if self_mode and url.endswith("/mcp/v1"):
        return f"{url}self"
    return url


def _workspace_auth(settings: Settings, url: str) -> BearerAuth | OAuth:
    if settings.workspace.access_token is not None:
        return BearerAuth(settings.workspace.access_token.get_secret_value())
    secret = (
        settings.workspace.oauth_client_secret.get_secret_value()
        if settings.workspace.oauth_client_secret is not None
        else None
    )
    return OAuth(
        mcp_url=url,
        client_id=settings.workspace.oauth_client_id,
        client_secret=secret,
    )


def build_workspace_clients(settings: Settings) -> dict[str, Client]:
    clients: dict[str, Client] = {}
    for service in settings.workspace.services:
        url = _workspace_url(service, settings.workspace.self_mode)
        endpoint = McpEndpoint(name=f"workspace_{service}", url=url)
        clients[endpoint.name] = Client(
            str(endpoint.url),
            auth=_workspace_auth(settings, str(endpoint.url)),
        )
    return clients
