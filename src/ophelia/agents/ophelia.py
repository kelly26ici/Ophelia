import os

from langchain.agents import create_agent
from langgraph.graph.state import CompiledStateGraph
from langgraph.store.base import BaseStore
from langgraph.types import Checkpointer

from ophelia.agents.memory import build_checkpointer, build_memory_store
from ophelia.agents.schemas import AgentInput
from ophelia.config import Settings, prompts
from ophelia.tools import build_memory_tools, load_mcp_tools


def _export_model_keys(settings: Settings) -> None:
    key_map = {
        "GOOGLE_API_KEY": settings.model.google_api_key,
        "OPENAI_API_KEY": settings.model.openai_api_key,
        "ANTHROPIC_API_KEY": settings.model.anthropic_api_key,
    }
    for env_name, secret in key_map.items():
        if secret is not None:
            os.environ[env_name] = secret.get_secret_value()


async def build_ophelia_agent(
    settings: Settings,
    *,
    store: BaseStore | None = None,
    checkpointer: Checkpointer | None = None,
) -> CompiledStateGraph:
    _export_model_keys(settings)
    tools = [*build_memory_tools(settings), *await load_mcp_tools(settings)]
    return create_agent(
        model=settings.model.name,
        tools=tools,
        system_prompt=prompts.SYSTEM_PROMPT,
        store=store or build_memory_store(settings),
        checkpointer=checkpointer or build_checkpointer(),
        name=settings.app_name,
        debug=settings.debug,
    )


async def run_turn(agent: CompiledStateGraph, payload: AgentInput) -> str:
    result = await agent.ainvoke(
        {"messages": [{"role": "user", "content": payload.message}]},
        config={
            "configurable": {
                "thread_id": payload.context.thread_id,
                "user_id": payload.context.user_id,
            }
        },
    )
    return str(result["messages"][-1].content)
