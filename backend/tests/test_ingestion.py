"""Reddit ingestion tests (demo mode)."""

INGESTION_RUN = "/api/v1/ingestion/run"


def _admin_token(client):
    client.post("/api/v1/auth/register", json={
        "email": "admin@example.com",
        "password": "Str0ngPass!",
        "role": "admin",
    })
    r = client.post("/api/v1/auth/login", data={
        "username": "admin@example.com",
        "password": "Str0ngPass!",
    })
    assert r.status_code == 200
    return r.json()["access_token"]


def test_ingestion_creates_posts(client):
    token = _admin_token(client)
    r = client.post(INGESTION_RUN, headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200, r.text
    body = r.json()["data"]
    assert "inserted" in body
    assert body["demo_mode"] is True

    # second run is idempotent: inserts 0
    r2 = client.post(INGESTION_RUN, headers={"Authorization": f"Bearer {token}"})
    assert r2.status_code == 200
    assert r2.json()["data"]["inserted"] == 0


def test_ingestion_requires_admin(client):
    client.post("/api/v1/auth/register", json={
        "email": "reviewer@example.com",
        "password": "Str0ngPass!",
        "role": "reviewer",
    })
    r = client.post("/api/v1/auth/login", data={
        "username": "reviewer@example.com",
        "password": "Str0ngPass!",
    })
    token = r.json()["access_token"]
    r = client.post(INGESTION_RUN, headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 403
