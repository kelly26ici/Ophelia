from typing import Any

from langgraph.types import StateSnapshot

from ophelia.api.schemas import CheckpointRef, ThreadStateSchema


def serialize_values(values: dict[str, Any]) -> dict[str, Any]:
    out = dict(values)
    if "messages" in out and isinstance(out["messages"], list):
        out["messages"] = [
            msg.model_dump() if hasattr(msg, "model_dump") else msg
            for msg in out["messages"]
        ]
    return out


def _checkpoint_ref(config: dict[str, Any] | None, thread_id: str) -> CheckpointRef | None:
    if not config:
        return None
    cfg = config.get("configurable", {})
    return CheckpointRef(
        thread_id=cfg.get("thread_id", thread_id),
        checkpoint_ns=cfg.get("checkpoint_ns", ""),
        checkpoint_id=cfg.get("checkpoint_id"),
    )


def snapshot_to_thread_state(snapshot: StateSnapshot, thread_id: str) -> ThreadStateSchema:
    checkpoint = _checkpoint_ref(snapshot.config, thread_id) or CheckpointRef(thread_id=thread_id)
    parent = _checkpoint_ref(snapshot.parent_config, thread_id)
    interrupts = [
        {"id": item.id, "value": item.value}
        for item in (snapshot.interrupts or ())
    ]
    tasks = [
        {
            "id": task.id,
            "name": task.name,
            "error": str(task.error) if task.error else None,
            "interrupts": [{"id": i.id, "value": i.value} for i in (task.interrupts or ())],
            "checkpoint": None,
            "state": None,
            "result": None,
        }
        for task in (snapshot.tasks or ())
    ]
    return ThreadStateSchema(
        values=serialize_values(snapshot.values if isinstance(snapshot.values, dict) else {}),
        next=list(snapshot.next),
        checkpoint=checkpoint,
        metadata=dict(snapshot.metadata or {}),
        created_at=snapshot.created_at,
        parent_checkpoint=parent,
        tasks=tasks,
        interrupts=interrupts,
    )
