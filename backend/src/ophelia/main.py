import uvicorn

from ophelia.api import create_app
from ophelia.config import load_settings

app = create_app()


def main() -> None:
    settings = load_settings()
    uvicorn.run(
        "ophelia.main:app",
        host=settings.server.host,
        port=settings.server.port,
        reload=settings.debug,
    )
