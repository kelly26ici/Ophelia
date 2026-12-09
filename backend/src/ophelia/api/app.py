from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager
from typing import Any

from composio import AsyncComposio
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware

from ophelia.agents import configure_langsmith
from ophelia.api.auth import TokenVerifier
from ophelia.api.routes import (
    assistants_router,
    connections_router,
    health_router,
    memory_router,
    runs_router,
    threads_router,
)
from ophelia.config import Settings, load_settings
from ophelia.database import create_pool, ensure_tables, init_checkpointer, init_store


def create_app(settings: Settings | None = None) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        cfg = settings or load_settings()
        configure_langsmith(cfg)
        pool = create_pool(cfg)
        composio = AsyncComposio(api_key=cfg.composio.api_key.get_secret_value())
        await pool.open()
        try:
            await ensure_tables(pool)
            checkpointer = await init_checkpointer(pool)
            store = await init_store(pool, cfg)
            app.state.settings = cfg
            app.state.pool = pool
            app.state.composio = composio
            app.state.verifier = TokenVerifier(cfg)
            app.state.checkpointer = checkpointer
            app.state.store = store
            app.state.user_sessions = {}
            app.state.user_agents = {}
            app.state.user_locks = {}
            yield
        finally:
            await composio.aclose()
            await pool.close()

    cors_origins = settings.server.cors_origins if settings is not None else ["http://localhost:3000"]
    app = FastAPI(title="Ophelia", version="0.1.0", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def security_headers(request: Request, call_next: Callable[..., Any]) -> Response:
        response: Response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        return response

    app.include_router(health_router)
    app.include_router(assistants_router)
    app.include_router(connections_router)
    app.include_router(threads_router)
    app.include_router(runs_router)
    app.include_router(memory_router)
    return app
