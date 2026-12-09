COMPOSIO_WHATSAPP_TOOLKIT = "whatsapp"

COMPOSIO_WORKSPACE_TOOLKITS: tuple[str, ...] = (
    "gmail",
    "googlecalendar",
    "googledrive",
    "googledocs",
    "googlesheets",
    "googlecontacts",
    "googleslides",
    "googletasks",
    "google_chat",
    "googlemeet",
    "googleforms",
    "google_classroom",
)

COMPOSIO_TOOLKITS: tuple[str, ...] = (
    COMPOSIO_WHATSAPP_TOOLKIT,
    *COMPOSIO_WORKSPACE_TOOLKITS,
)

MAPS_MCP_URL = "https://mapstools.googleapis.com/mcp"
MAPS_API_KEY_HEADER = "X-Goog-Api-Key"
