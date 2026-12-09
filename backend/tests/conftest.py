from datetime import UTC, datetime
from types import SimpleNamespace
from typing import Any

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from fastapi import FastAPI
from fastapi.testclient import TestClient

from ophelia.api.app import create_app
from ophelia.api.auth import TokenVerifier
from ophelia.config import Settings


class FakeStore:
    def __init__(self) -> None:
        self.items: dict[tuple[str, ...], list[Any]] = {}

    async def asearch(self, namespace: tuple[str, ...], limit: int = 50) -> list[Any]:
        return self.items.get(namespace, [])[:limit]


class FakeSession:
    def __init__(self, user_id: str) -> None:
        self.user_id = user_id

    async def toolkits(self, *, toolkits: list[str] | None = None) -> Any:
        items = [
            SimpleNamespace(
                slug=slug,
                name=slug.title(),
                is_no_auth=False,
                connection=SimpleNamespace(is_active=(slug == "gmail" and self.user_id == "user-a")),
                logo=None,
            )
            for slug in (toolkits or [])
        ]
        return SimpleNamespace(items=items, total_pages=1, next_cursor=None)

    async def authorize(self, toolkit: str, *, callback_url: str | None = None) -> Any:
        return SimpleNamespace(
            id=f"conn-{self.user_id}-{toolkit}",
            redirect_url=f"https://app.composio.dev/connect/{self.user_id}/{toolkit}",
        )


@pytest.fixture
def ed25519_keys() -> tuple[Ed25519PrivateKey, Any]:
    private_key = Ed25519PrivateKey.generate()
    return private_key, private_key.public_key()


@pytest.fixture
def settings() -> Settings:
    return Settings(
        _env_file=None,
        auth={"jwks_url": "https://example.com/api/auth/jwks"},
        nvidia={"api_key": "nvapi-test"},
        database={"url": "postgresql://user:pass@localhost:5432/ophelia"},
        composio={"api_key": "ak-test"},
        maps={"api_key": "maps-test"},
    )


@pytest.fixture
def make_token(ed25519_keys: tuple[Ed25519PrivateKey, Any]):
    private_key, _ = ed25519_keys

    def _make(user_id: str, email: str, exp_offset: int = 300) -> str:
        now = int(datetime.now(UTC).timestamp())
        payload = {
            "sub": user_id,
            "email": email,
            "name": user_id,
            "iat": now,
            "exp": now + exp_offset,
        }
        return jwt.encode(payload, private_key, algorithm="EdDSA", headers={"kid": "k1"})

    return _make


@pytest.fixture
def client(
    monkeypatch: pytest.MonkeyPatch,
    settings: Settings,
    ed25519_keys: tuple[Ed25519PrivateKey, Any],
) -> TestClient:
    _, public_key = ed25519_keys
    threads_db: dict[str, dict[str, Any]] = {}
    store = FakeStore()
    now = datetime.now(UTC)
    store.items[("memories", "user-a")] = [
        SimpleNamespace(
            namespace=("memories", "user-a"),
            key="pref-1",
            value={"content": "User A secret"},
            created_at=now,
            updated_at=now,
        )
    ]

    async def fake_create_thread(pool: Any, *, thread_id: str, user_id: str, assistant_id: str, metadata: dict[str, Any]) -> dict[str, Any]:
        if thread_id in threads_db and threads_db[thread_id]["user_id"] != user_id:
            raise PermissionError("Thread belongs to another user")
        row = {
            "thread_id": thread_id,
            "user_id": user_id,
            "assistant_id": assistant_id,
            "graph_id": assistant_id,
            "status": "idle",
            "metadata": metadata,
            "values": {},
            "interrupts": {},
            "created_at": datetime.now(UTC),
            "updated_at": datetime.now(UTC),
        }
        threads_db[thread_id] = row
        return row

    async def fake_get_thread(pool: Any, thread_id: str, *, user_id: str) -> dict[str, Any] | None:
        row = threads_db.get(thread_id)
        if row is None or row["user_id"] != user_id:
            return None
        return row

    async def fake_search_threads(pool: Any, *, user_id: str, metadata: dict[str, Any] | None = None, limit: int = 100, offset: int = 0) -> list[dict[str, Any]]:
        rows = [r for r in threads_db.values() if r["user_id"] == user_id]
        return rows[offset : offset + limit]

    async def fake_delete_thread(pool: Any, thread_id: str, *, user_id: str) -> bool:
        row = threads_db.get(thread_id)
        if row is None or row["user_id"] != user_id:
            return False
        del threads_db[thread_id]
        return True

    import ophelia.api.routes.threads as threads_route
    import ophelia.api.routes.connections as connections_route

    monkeypatch.setattr(threads_route, "create_thread", fake_create_thread)
    monkeypatch.setattr(threads_route, "get_thread", fake_get_thread)
    monkeypatch.setattr(threads_route, "search_threads", fake_search_threads)
    monkeypatch.setattr(threads_route, "delete_thread", fake_delete_thread)

    async def fake_get_user_session(app_obj: FastAPI, user_id: str) -> FakeSession:
        return FakeSession(user_id)

    monkeypatch.setattr(connections_route, "get_user_session", fake_get_user_session)

    app = create_app(settings)
    verifier = TokenVerifier(settings)
    monkeypatch.setattr(verifier._jwks, "get_signing_key_from_jwt", lambda _t: SimpleNamespace(key=public_key))
    app.state.settings = settings
    app.state.pool = object()
    app.state.store = store
    app.state.verifier = verifier
    app.state.user_sessions = {}
    app.state.user_agents = {}
    app.state.user_locks = {}
    return TestClient(app)
