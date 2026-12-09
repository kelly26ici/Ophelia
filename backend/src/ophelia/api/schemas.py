from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


class AssistantSchema(BaseModel):
    assistant_id: str
    graph_id: str
    name: str
    description: str | None = None
    config: dict[str, Any] = Field(default_factory=dict)
    context: dict[str, Any] = Field(default_factory=dict)
    metadata: dict[str, Any] = Field(default_factory=dict)
    version: int = 1
    created_at: datetime
    updated_at: datetime


class AssistantSearchRequest(BaseModel):
    graph_id: str | None = None
    limit: int = Field(default=10, ge=1, le=100)
    offset: int = Field(default=0, ge=0)


class ThreadCreateRequest(BaseModel):
    thread_id: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
    if_exists: Literal["raise", "do_nothing"] = "do_nothing"


class ThreadSearchRequest(BaseModel):
    metadata: dict[str, Any] | None = None
    limit: int = Field(default=100, ge=1, le=1000)
    offset: int = Field(default=0, ge=0)


class ThreadHistoryRequest(BaseModel):
    limit: int = Field(default=10, ge=1, le=100)


class ThreadSchema(BaseModel):
    thread_id: str
    created_at: datetime
    updated_at: datetime
    metadata: dict[str, Any] = Field(default_factory=dict)
    status: Literal["idle", "busy", "interrupted", "error"] = "idle"
    values: dict[str, Any] = Field(default_factory=dict)
    interrupts: dict[str, list[dict[str, Any]]] = Field(default_factory=dict)


class CheckpointRef(BaseModel):
    thread_id: str
    checkpoint_ns: str = ""
    checkpoint_id: str | None = None


class ThreadStateSchema(BaseModel):
    values: dict[str, Any] = Field(default_factory=dict)
    next: list[str] = Field(default_factory=list)
    checkpoint: CheckpointRef
    metadata: dict[str, Any] = Field(default_factory=dict)
    created_at: str | None = None
    parent_checkpoint: CheckpointRef | None = None
    tasks: list[dict[str, Any]] = Field(default_factory=list)
    interrupts: list[dict[str, Any]] = Field(default_factory=list)


class RunStreamRequest(BaseModel):
    assistant_id: str = "ophelia"
    input: dict[str, Any] | None = None
    command: dict[str, Any] | None = None
    config: dict[str, Any] = Field(default_factory=dict)
    metadata: dict[str, Any] = Field(default_factory=dict)
    stream_mode: list[str] | str = Field(default_factory=lambda: ["values", "messages"])
    if_not_exists: Literal["create", "reject"] = "create"


class MemoryItemSchema(BaseModel):
    namespace: tuple[str, ...]
    key: str
    value: dict[str, Any]
    created_at: datetime
    updated_at: datetime


class ToolkitConnectionSchema(BaseModel):
    slug: str
    name: str
    is_connected: bool
    is_no_auth: bool = False
    logo: str | None = None


class AuthorizeRequest(BaseModel):
    callback_url: str | None = None


class AuthorizeResponseSchema(BaseModel):
    toolkit: str
    connection_id: str
    redirect_url: str | None = None
