import os

from composio import AsyncComposio
from composio.core.models.tool_router import ToolRouterSessionWithMcp
from langchain.agents import create_agent
from langchain_nvidia_ai_endpoints import ChatNVIDIA
from langgraph.graph.state import CompiledStateGraph
from langgraph.store.base import BaseStore
from langgraph.types import Checkpointer

from ophelia.agents.schemas import AgentInput
from ophelia.config import Settings, prompts
from ophelia.tools import build_memory_tools, load_user_mcp_tools


def configure_langsmith(settings: Settings) -> None:
    ls = settings.langsmith
    os.environ["LANGSMITH_TRACING"] = "true" if ls.tracing else "false"
    os.environ["LANGSMITH_ENDPOINT"] = str(ls.endpoint)
    if ls.api_key is not None:
        os.environ["LANGSMITH_API_KEY"] = ls.api_key.get_secret_value()
    if ls.workspace_id:
        os.environ["LANGSMITH_WORKSPACE_ID"] = ls.workspace_id
    if ls.agent_id:
        os.environ["LANGSMITH_AGENT_ID"] = ls.agent_id
        if ls.agent_environment:
            os.environ["LANGSMITH_AGENT_ENVIRONMENT"] = ls.agent_environment
        os.environ.pop("LANGSMITH_PROJECT", None)
        os.environ.pop("LANGCHAIN_PROJECT", None)
    else:
        os.environ["LANGSMITH_PROJECT"] = ls.project


def build_chat_model(settings: Settings) -> ChatNVIDIA:
    return ChatNVIDIA(
        model=settings.nvidia.chat_model,
        api_key=settings.nvidia.api_key.get_secret_value(),
        base_url=str(settings.nvidia.base_url) if settings.nvidia.base_url else None,
        temperature=settings.nvidia.temperature,
    )


async def build_ophelia_agent(
    settings: Settings,
    *,
    composio: AsyncComposio,
    user_id: str,
    store: BaseStore,
    checkpointer: Checkpointer,
) -> tuple[ToolRouterSessionWithMcp, CompiledStateGraph]:
    configure_langsmith(settings)
    session, mcp_tools = await load_user_mcp_tools(composio, settings, user_id)
    tools = [*build_memory_tools(settings), *mcp_tools]
    agent = create_agent(
        model=build_chat_model(settings),
        tools=tools,
        system_prompt=prompts.SYSTEM_PROMPT,
        store=store,
        checkpointer=checkpointer,
        name=settings.app_name,
        debug=settings.debug,
    )
    return session, agent


async def run_turn(agent: CompiledStateGraph, payload: AgentInput) -> str:
    result = await agent.ainvoke(
        {"messages": [{"role": "user", "content": payload.message}]},
        config={
            "configurable": {
                "thread_id": payload.context.thread_id,
                "user_id": payload.context.user_id,
            },
            "metadata": {
                "thread_id": payload.context.thread_id,
                "user_id": payload.context.user_id,
            },
        },
    )
    return str(result["messages"][-1].content)
