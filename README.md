# Ophelia

Minimal LangChain `create_agent` + `langmem` app wired to Composio WhatsApp MCP, Google Workspace MCPs, and Google Maps MCP.

## Layout

```text
src/ophelia/
├── config/
│   ├── settings.py      # pydantic-settings + EmailStr
│   ├── constants/       # agent, memory, mcp URLs
│   └── prompts/         # system & memory prompts
├── tools/
│   ├── memory.py        # langmem manage/search tools
│   └── mcp/             # composio, workspace, maps, loader
├── agents/
│   ├── schemas.py       # Pydantic input/context models
│   ├── memory.py        # InMemoryStore & InMemorySaver
│   └── ophelia.py       # create_agent builder
└── main.py              # CLI loop
```

## Setup

```bash
cp .env.example .env
uv sync
uv run ophelia
```
