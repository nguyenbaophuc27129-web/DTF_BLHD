"""
Test POST /reports/submit — hợp đồng Zero-Knowledge.

Server KHÔNG giải mã: chỉ xác minh challenge + hash, upload ảnh stego,
lưu metadata và điều phối theo pre_level.
"""
import base64
import hashlib

from conftest import KNOWN_CHALLENGE, make_png_bytes, stego_payload


def _submit_valid(client, fake_db, pre_level=4):
    png = make_png_bytes()
    body = stego_payload(png, hashlib.sha256(png).hexdigest())
    body["pre_level"] = pre_level
    res = client.post("/api/v1/reports/submit", json=body)
    return res, png, body


def test_submit_ok_dispatches_and_stores(client, fake_db):
    res, png, body = _submit_valid(client, fake_db, pre_level=4)
    assert res.status_code == 200, res.text
    data = res.json()
    assert data["status"] == "dispatched"
    assert data["level"] == 4
    # L4 → BGH + SUPER_ADMIN (báo động đỏ đa điểm nhận kiểu PCCC)
    assert set(data["dispatched_to"]) == {"BGH", "SUPER_ADMIN"}

    # Ảnh stego đã lên bucket riêng tư (fake), DB chỉ có metadata
    assert len(fake_db.uploads) == 1
    stored = list(fake_db.uploads.values())[0]
    assert stored.startswith(b"\x89PNG")
    report = list(fake_db.reports.values())[0]
    assert report["image_sha256"] == hashlib.sha256(png).hexdigest()
    assert report["pre_level"] == 4
    assert report["tracking_code"]  # biên nhận có mã truy vết 2 chiều
    assert report["sla_due_at"]     # Cấp 4 → SLA 2h (điều phối tức thời < 15s)
    # KHÔNG có cột plaintext nào trong DB
    assert "messages" not in report and "evidence" not in report

    # Dispatch record + notification cho TẤT CẢ user vai BGH/SUPER_ADMIN:
    # seed có principal(canon BGH) + admin(canon SUPER_ADMIN) + bgh(BGH) = 3
    assert len(fake_db.dispatches) == 1
    notified = fake_db.get_users_by_roles("school-1", ["principal", "admin"])
    assert {u["id"] for u in notified} == {"user-principal", "user-admin", "user-bgh"}
    assert len(fake_db.notifications) == 3
    assert fake_db.notifications[0]["type"] == "emergency_alert"

    # Audit ghi nhận submit
    assert any(a["action"] == "submit" for a in fake_db.audits)


def test_submit_l3_emails_queued(client, fake_db):
    """L3 → BGH + GVCN + TTL (góp ý Phó Hiệu trưởng: BGH chủ trì, TTL đồng hành).
    Seed khớp theo canon: principal+bgh (BGH) + gvcn (GVCN) + psychologist+ttl
    (TTL) = 5 user cùng nhận — không phụ thuộc 1 người."""
    res, _, _ = _submit_valid(client, fake_db, pre_level=3)
    assert res.status_code == 200
    assert set(res.json()["dispatched_to"]) == {"BGH", "GVCN", "TTL"}
    assert len(fake_db.notifications) == 5


def test_submit_wrong_challenge_403(client, fake_db):
    png = make_png_bytes()
    body = stego_payload(png, hashlib.sha256(png).hexdigest())
    body["challenge"] = "ff" * 32  # sai mã
    res = client.post("/api/v1/reports/submit", json=body)
    assert res.status_code == 403
    assert "Mã bảo mật không đúng" in res.json()["detail"]
    assert not fake_db.reports  # không lưu gì cả


def test_submit_hash_mismatch_400(client, fake_db):
    png = make_png_bytes()
    body = stego_payload(png, "0" * 64)  # hash sai
    res = client.post("/api/v1/reports/submit", json=body)
    assert res.status_code == 400


def test_submit_not_png_400(client, fake_db):
    body = stego_payload(b"not a png at all", hashlib.sha256(b"not a png at all").hexdigest())
    res = client.post("/api/v1/reports/submit", json=body)
    assert res.status_code == 400


def test_submit_unknown_school_404(client, fake_db):
    png = make_png_bytes()
    body = stego_payload(png, hashlib.sha256(png).hexdigest())
    body["school_slug"] = "khong-ton-tai"
    res = client.post("/api/v1/reports/submit", json=body)
    assert res.status_code == 404


def test_get_report_returns_signed_url(client, fake_db):
    res, png, _ = _submit_valid(client, fake_db, pre_level=2)
    report_id = res.json()["id"]

    # Không token → 401
    assert client.get(f"/api/v1/reports/{report_id}").status_code == 401

    # Có token → metadata + signed URL, KHÔNG có plaintext
    token = client.post(
        "/api/v1/auth/login",
        json={"email": "psychologist@test.vn", "password": "matkhau-dung"},
    ).json()["token"]["access_token"]
    res2 = client.get(f"/api/v1/reports/{report_id}", headers={"Authorization": f"Bearer {token}"})
    assert res2.status_code == 200
    detail = res2.json()
    assert detail["signed_url"].startswith("https://")
    assert "messages" not in detail and "evidence" not in detail
    # Mỗi lần xem được ghi audit
    assert any(a["action"] == "view" for a in fake_db.audits)
