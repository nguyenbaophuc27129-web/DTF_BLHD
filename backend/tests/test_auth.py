"""Test auth: login JWT + protected routes (401/403)."""
import hashlib

from conftest import login_token


def test_login_ok_returns_jwt(client, fake_db):
    res = client.post(
        "/api/v1/auth/login",
        json={"email": "principal@test.vn", "password": "matkhau-dung"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["token"]["access_token"]
    assert data["token"]["token_type"] == "bearer"
    assert data["user"]["role"] == "principal"


def test_login_wrong_password_401(client, fake_db):
    res = client.post(
        "/api/v1/auth/login",
        json={"email": "principal@test.vn", "password": "sai"},
    )
    assert res.status_code == 401


def test_login_unknown_email_401(client, fake_db):
    res = client.post(
        "/api/v1/auth/login",
        json={"email": "ghost@test.vn", "password": "x"},
    )
    assert res.status_code == 401


def test_me_without_token_401(client, fake_db):
    res = client.get("/api/v1/auth/me")
    assert res.status_code == 401


def test_me_with_token_200(client, fake_db):
    token = login_token(client)
    res = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200
    assert res.json()["role"] == "principal"


def test_reports_without_token_401(client, fake_db):
    res = client.get("/api/v1/reports")
    assert res.status_code == 401


def test_school_public_hides_hash(client, fake_db):
    res = client.get("/api/v1/schools/test-school/public")
    assert res.status_code == 200
    body = res.json()
    assert body["kdf_salt"]
    assert "secret_challenge_hash" not in body


def test_verify_challenge_ok(client, fake_db):
    res = client.post(
        "/api/v1/schools/test-school/verify-challenge",
        json={"challenge": "ab" * 32},
    )
    assert res.status_code == 200
    assert res.json()["ok"] is True


def test_verify_challenge_wrong_403(client, fake_db):
    res = client.post(
        "/api/v1/schools/test-school/verify-challenge",
        json={"challenge": hashlib.sha256(b"wrong").hexdigest()},
    )
    assert res.status_code == 403
