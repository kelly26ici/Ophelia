def test_thread_ownership_isolation(client, make_token) -> None:
    headers_a = {"Authorization": f"Bearer {make_token('user-a', 'a@example.com')}"}
    headers_b = {"Authorization": f"Bearer {make_token('user-b', 'b@example.com')}"}

    created = client.post("/threads", json={"thread_id": "t-1"}, headers=headers_a)
    assert created.status_code == 200
    assert created.json()["thread_id"] == "t-1"

    assert client.get("/threads/t-1", headers=headers_a).status_code == 200
    assert client.get("/threads/t-1", headers=headers_b).status_code == 404
    assert client.delete("/threads/t-1", headers=headers_b).status_code == 404
    assert client.post("/threads", json={"thread_id": "t-1"}, headers=headers_b).status_code == 403

    search_a = client.post("/threads/search", json={}, headers=headers_a).json()
    search_b = client.post("/threads/search", json={}, headers=headers_b).json()
    assert [t["thread_id"] for t in search_a] == ["t-1"]
    assert search_b == []


def test_memory_namespace_isolation(client, make_token) -> None:
    headers_a = {"Authorization": f"Bearer {make_token('user-a', 'a@example.com')}"}
    headers_b = {"Authorization": f"Bearer {make_token('user-b', 'b@example.com')}"}

    own = client.get("/memories", headers=headers_a)
    assert own.status_code == 200
    assert len(own.json()) == 1
    assert own.json()[0]["namespace"] == ["memories", "user-a"]

    cross = client.get("/memories/user-a", headers=headers_b)
    assert cross.status_code == 403

    own_b = client.get("/memories", headers=headers_b)
    assert own_b.status_code == 200
    assert own_b.json() == []
