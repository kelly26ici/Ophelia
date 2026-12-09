def test_connections_scoped_per_user(client, make_token) -> None:
    headers_a = {"Authorization": f"Bearer {make_token('user-a', 'a@example.com')}"}
    headers_b = {"Authorization": f"Bearer {make_token('user-b', 'b@example.com')}"}

    res_a = client.get("/connections", headers=headers_a)
    assert res_a.status_code == 200
    by_slug_a = {item["slug"]: item["is_connected"] for item in res_a.json()}
    assert by_slug_a["gmail"] is True

    res_b = client.get("/connections", headers=headers_b)
    assert res_b.status_code == 200
    by_slug_b = {item["slug"]: item["is_connected"] for item in res_b.json()}
    assert by_slug_b["gmail"] is False


def test_authorize_toolkit_validates_and_returns_connect_link(client, make_token) -> None:
    headers_b = {"Authorization": f"Bearer {make_token('user-b', 'b@example.com')}"}

    ok = client.post("/connections/gmail/authorize", json={}, headers=headers_b)
    assert ok.status_code == 200
    assert ok.json()["redirect_url"].endswith("/user-b/gmail")

    bad = client.post("/connections/unknown_app/authorize", json={}, headers=headers_b)
    assert bad.status_code == 400
