"""Authentication tests."""

REGISTER = "/api/v1/auth/register"
LOGIN = "/api/v1/auth/login"


def test_register_and_login(client):
    r = client.post(REGISTER, json={
        "email": "reviewer@example.com",
        "password": "Str0ngPass!",
        "role": "reviewer",
    })
    assert r.status_code == 201, r.text
    assert r.json()["email"] == "reviewer@example.com"

    # duplicate registration rejected
    r2 = client.post(REGISTER, json={
        "email": "reviewer@example.com",
        "password": "Str0ngPass!",
        "role": "reviewer",
    })
    assert r2.status_code == 400

    r = client.post(LOGIN, data={
        "username": "reviewer@example.com",
        "password": "Str0ngPass!",
    })
    assert r.status_code == 200, r.text
    assert "access_token" in r.json()

    r = client.post(LOGIN, data={
        "username": "reviewer@example.com",
        "password": "WrongPass",
    })
    assert r.status_code == 401
