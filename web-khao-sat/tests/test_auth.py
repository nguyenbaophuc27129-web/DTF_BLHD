# -*- coding: utf-8 -*-
"""
Test auth admin: login đúng/sai, JWT decode (sub + exp 24h),
hết hạn → 401, admin endpoint không token → 401.
"""
import jwt as pyjwt
import pytest

from backend.security import SECRET_KEY, create_access_token, decode_access_token

from conftest import ADMIN_EMAIL, ADMIN_PASSWORD, auth_headers, hs_payload


def test_login_dung_thanh_cong(client):
    r = client.post("/api/auth/login",
                    json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
    assert r.status_code == 200
    d = r.json()
    assert d["token_type"] == "bearer"
    assert d["expires_in"] == 86400
    assert d["admin_email"] == ADMIN_EMAIL
    assert isinstance(d["access_token"], str) and len(d["access_token"]) > 20


def test_login_sai_mat_khau_401(client):
    r = client.post("/api/auth/login",
                    json={"email": ADMIN_EMAIL, "password": "sai-roi"})
    assert r.status_code == 401
    assert r.json()["detail"]["code"] == "BAD_CREDENTIALS"


def test_login_email_khong_ton_tai_401(client):
    r = client.post("/api/auth/login",
                    json={"email": "nguoi-la@test.local", "password": ADMIN_PASSWORD})
    assert r.status_code == 401


def test_token_decode_sub_va_exp_24h():
    token = create_access_token("admin@test.local")
    payload = pyjwt.decode(token, SECRET_KEY, algorithms=["HS256"])
    assert payload["sub"] == "admin@test.local"
    assert payload["exp"] - payload["iat"] == 86400  # 24h
    assert decode_access_token(token) is not None


def test_token_het_han_401(client):
    """Token exp trong quá khứ → 401 TOKEN_INVALID (kể cả chữ ký đúng)."""
    import time as _time
    expired = pyjwt.encode(
        {"sub": ADMIN_EMAIL, "iat": int(_time.time()) - 90000,
         "exp": int(_time.time()) - 3600},
        SECRET_KEY, algorithm="HS256")
    r = client.get("/api/admin/stats", headers={"Authorization": f"Bearer {expired}"})
    assert r.status_code == 401
    assert r.json()["detail"]["code"] == "TOKEN_INVALID"


def test_stats_khong_token_401(client):
    assert client.get("/api/admin/stats").status_code == 401


def test_stats_co_token_200(client):
    client.post("/api/survey/submit", json=hs_payload())
    r = client.get("/api/admin/stats", headers=auth_headers(client))
    assert r.status_code == 200
    d = r.json()
    assert d["n_total"] == 1 and d["n_hs"] == 1 and d["n_gv"] == 0


def test_export_khong_token_401(client):
    for kind in ("sav", "csv", "codebook", "r", "sps"):
        assert client.get(f"/api/admin/export/{kind}").status_code == 401, kind


def test_export_kind_l_404(client):
    r = client.get("/api/admin/export/xlsx", headers=auth_headers(client))
    assert r.status_code == 404


def test_public_summary_khong_can_token(client):
    client.post("/api/survey/submit", json=hs_payload())
    r = client.get("/api/public/summary")
    assert r.status_code == 200
    d = r.json()
    assert d["n_hs"] == 1 and d["n_total"] == 1


def test_questions_endpoint_public(client):
    for role, so_cau in (("hs", 11), ("gv", 10)):
        r = client.get(f"/api/survey/questions?role={role}")
        assert r.status_code == 200
        assert len(r.json()["questions"]) == so_cau
    assert client.get("/api/survey/questions?role=x").status_code == 422
