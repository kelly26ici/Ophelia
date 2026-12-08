from langchain_core.tools import BaseTool
from langmem import create_manage_memory_tool, create_search_memory_tool

from ophelia.config import Settings, prompts


def build_memory_tools(settings: Settings) -> list[BaseTool]:
    namespace = (settings.memory.namespace_prefix, "{user_id}")
    return [
        create_manage_memory_tool(
            namespace=namespace,
            instructions=prompts.MANAGE_MEMORY_INSTRUCTIONS,
        ),
        create_search_memory_tool(
            namespace=namespace,
            instructions=prompts.SEARCH_MEMORY_INSTRUCTIONS,
        ),
    ]
