import asyncio

from composio.core.models.tool_router import ToolRouterSessionWithMcp
from fastapi import FastAPI
from langgraph.graph.state import CompiledStateGraph

from ophelia.agents import build_ophelia_agent
from ophelia.tools.mcp import create_composio_session


def _user_lock(app: FastAPI, user_id: str) -> asyncio.Lock:
    locks: dict[str, asyncio.Lock] = app.state.user_locks
    if user_id not in locks:
        locks[user_id] = asyncio.Lock()
    return locks[user_id]


async def get_user_session(app: FastAPI, user_id: str) -> ToolRouterSessionWithMcp:
    sessions: dict[str, ToolRouterSessionWithMcp] = app.state.user_sessions
    if user_id in sessions:
        return sessions[user_id]
    async with _user_lock(app, user_id):
        if user_id not in sessions:
            sessions[user_id] = await create_composio_session(
                app.state.composio,
                app.state.settings,
                user_id,
            )
    return sessions[user_id]


async def get_user_agent(app: FastAPI, user_id: str) -> CompiledStateGraph:
    agents: dict[str, CompiledStateGraph] = app.state.user_agents
    if user_id in agents:
        return agents[user_id]
    async with _user_lock(app, user_id):
        if user_id not in agents:
            session, agent = await build_ophelia_agent(
                app.state.settings,
                composio=app.state.composio,
                user_id=user_id,
                store=app.state.store,
                checkpointer=app.state.checkpointer,
            )
            app.state.user_sessions[user_id] = session
            agents[user_id] = agent
    return agents[user_id]
