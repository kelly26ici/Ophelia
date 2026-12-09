def test_health_and_info_public(client) -> None:
    assert client.get("/health").status_code == 200
    assert client.get("/info").status_code == 200


def test_protected_routes_require_bearer_token(client) -> None:
    assert client.post("/threads", json={}).status_code == 401
    assert client.post("/threads/search", json={}).status_code == 401
    assert client.get("/memories").status_code == 401
    assert client.get("/connections").status_code == 401


def test_invalid_or_expired_jwt_rejected(client, make_token) -> None:
    expired = make_token("user-a", "a@example.com", exp_offset=-60)
    res = client.get("/memories", headers={"Authorization": f"Bearer {expired}"})
    assert res.status_code == 401

    bad = client.get("/memories", headers={"Authorization": "Bearer not-a-jwt"})
    assert bad.status_code == 401


def test_security_headers_present(client) -> None:
    res = client.get("/health")
    assert res.headers["x-content-type-options"] == "nosniff"
    assert res.headers["x-frame-options"] == "DENY"
