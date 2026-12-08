import asyncio

from ophelia.agents import AgentContext, AgentInput, build_ophelia_agent, run_turn
from ophelia.config import load_settings


async def run_cli() -> None:
    settings = load_settings()
    agent = await build_ophelia_agent(settings)
    context = AgentContext(user_id=settings.user.user_id, email=settings.user.email)
    while True:
        text = input("you> ").strip()
        if not text:
            continue
        if text in {"exit", "quit"}:
            break
        reply = await run_turn(agent, AgentInput(message=text, context=context))
        print(f"ophelia> {reply}")


def main() -> None:
    asyncio.run(run_cli())
