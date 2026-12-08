COMPOSIO_WHATSAPP_TOOLKIT = "whatsapp"

MAPS_MCP_URL = "https://mapstools.googleapis.com/mcp"
MAPS_API_KEY_HEADER = "X-Goog-Api-Key"

GOOGLE_WORKSPACE_MCP_URLS: dict[str, str] = {
    "gmail": "https://gmailmcp.googleapis.com/mcp/v1",
    "calendar": "https://calendarmcp.googleapis.com/mcp/v1",
    "docs": "https://docsmcp.googleapis.com/mcp/v1",
    "drive": "https://drivemcp.googleapis.com/mcp/v1",
    "sheets": "https://sheetsmcp.googleapis.com/mcp/v1",
    "contacts": "https://people.googleapis.com/mcp/v1",
    "slides": "https://slidesmcp.googleapis.com/mcp/v1",
    "chat": "https://chatmcp.googleapis.com/mcp/v1",
    "tasks": "https://tasksmcp.googleapis.com/mcp/v1",
    "classroom": "https://classroommcp.googleapis.com/mcp/v1",
    "workspace": "https://workspacemcp.googleapis.com/mcp/v1",
}

ALL_WORKSPACE_SERVICES: tuple[str, ...] = tuple(GOOGLE_WORKSPACE_MCP_URLS.keys())
