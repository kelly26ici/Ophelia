from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from ophelia.agents import build_ophelia_agent, configure_langsmith
from ophelia.api.routes import (
    assistants_router,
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
        await pool.open()
        try:
            await ensure_tables(pool)
            checkpointer = await init_checkpointer(pool)
            store = await init_store(pool, cfg)
            agent = await build_ophelia_agent(cfg, store=store, checkpointer=checkpointer)
            app.state.settings = cfg
            app.state.pool = pool
            app.state.checkpointer = checkpointer
            app.state.store = store
            app.state.agent = agent
            yield
        finally:
            await pool.close()

    cors_origins = settings.server.cors_origins if settings is not None else ["*"]
    app = FastAPI(title="Ophelia", version="0.1.0", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(health_router)
    app.include_router(assistants_router)
    app.include_router(threads_router)
    app.include_router(runs_router)
    app.include_router(memory_router)
    return app
