"""
Test hardening endpoint legacy POST /api/reports/submit — phản hồi phản biện #1.

Kiểm định:
  1. Challenge hợp lệ (KNOWN_CHALLENGE) → 200 + audit log
  2. Thiếu challenge → 403 + audit log (chặn trước khi lưu)
  3. Sai challenge → 403 + audit log
  4. Rate-limit phút: submit thứ 11 trong phút → 429
  5. Rate-limit ngày: submit thứ 31 trong ngày → 429 (kể cả qua cửa sổ phút)
  6. emergency: true → dispatch level 4 + SLA 2h
  7. Body có evidence_text (field đã xóa) → bị bỏ, không plaintext nào được lưu
"""
import base64
import hashlib
from datetime import datetime, timedelta

from app.services.ratelimit import submit_limiter
from conftest import KNOWN_CHALLENGE, SCHOOL_SLUG, make_png_bytes


def _legacy_body(**overrides):
    png = make_png_bytes()
    data_url = "data:image/png;base64," + base64.b64encode(png).decode("ascii")
    sha = hashlib.sha256(png).hexdigest()
    body = {
        "school_id": SCHOOL_SLUG,
        "target_class": "10A1",
        "severity_level": 2,
        "reporter_type": "SELF",
        "signals": ["ex"],
        "stego_image": data_url,
        "image_sha256": sha,
        "challenge": KNOWN_CHALLENGE,
    }
    body.update(overrides)
    return body


def test_legacy_submit_valid_challenge_ok(client, fake_db):
    r = client.post("/api/reports/submit", json=_legacy_body())
    assert r.status_code == 200, r.text
    data = r.json()
    assert data["id"].startswith("RPT-2026-")
    assert data["emergency"] is False
    assert any(a.get("report_id") == data["id"] for a in fake_db.audits)


def test_legacy_submit_missing_challenge_403(client, fake_db):
    body = _legacy_body()
    body.pop("challenge")
    r = client.post("/api/reports/submit", json=body)
    assert r.status_code == 403
    assert len(fake_db.reports) == 0
    assert any("Từ chối nộp hồ sơ" in (a.get("action") or "") for a in fake_db.audits)


def test_legacy_submit_wrong_challenge_403(client, fake_db):
    r = client.post("/api/reports/submit", json=_legacy_body(challenge="0" * 64))
    assert r.status_code == 403
    assert len(fake_db.reports) == 0
    assert any("Từ chối nộp hồ sơ" in (a.get("action") or "") for a in fake_db.audits)


def test_legacy_submit_minute_rate_limit_429(client, fake_db):
    for i in range(10):
        r = client.post("/api/reports/submit", json=_legacy_body())
        assert r.status_code == 200, f"request {i + 1} failed: {r.text}"
    r11 = client.post("/api/reports/submit", json=_legacy_body())
    assert r11.status_code == 429


def test_legacy_submit_daily_rate_limit_429(client, fake_db):
    # Mô phỏng 3 đợt x 10 lần trong cùng ngày (reset submit_limiter mỗi 10 lần, giữ daily_limiter)
    for batch in range(3):
        submit_limiter.reset()
        for i in range(10):
            r = client.post("/api/reports/submit", json=_legacy_body())
            assert r.status_code == 200, f"batch {batch} req {i + 1} failed: {r.text}"
    submit_limiter.reset()
    r31 = client.post("/api/reports/submit", json=_legacy_body())
    assert r31.status_code == 429


def test_legacy_submit_emergency_dispatches_level4_and_sla_2h(client, fake_db):
    before = datetime.utcnow()
    r = client.post("/api/reports/submit", json=_legacy_body(severity_level=2, emergency=True))
    assert r.status_code == 200, r.text
    rid = r.json()["id"]
    assert r.json()["emergency"] is True

    rpt = fake_db.reports[rid]
    assert rpt["emergency"] is True
    assert rpt["sla_due_at"] is not None
    due = rpt["sla_due_at"] if isinstance(rpt["sla_due_at"], datetime) else datetime.fromisoformat(rpt["sla_due_at"])
    # SLA khẩn cấp = 2 giờ (cho phép lệch nhỏ do thời gian chạy)
    assert timedelta(hours=1, minutes=55) <= (due - before) <= timedelta(hours=2, minutes=5)

    # Dispatch phải lên thẳng L4
    dispatches = [d for d in fake_db.dispatches if d["report_id"] == rid]
    assert len(dispatches) == 1
    assert dispatches[0]["level"] == 4


def test_legacy_submit_drops_evidence_text_plaintext(client, fake_db):
    secret_plain = "CANH_BAO_RO_RI_PLAINTEXT_NGUYEN_VAN_A_10A1"
    r = client.post("/api/reports/submit", json=_legacy_body(evidence_text=secret_plain))
    assert r.status_code == 200, r.text
    rid = r.json()["id"]
    rpt = fake_db.reports[rid]
    assert secret_plain not in (rpt.get("sanitized_summary") or "")
    assert secret_plain not in str(rpt)


def test_sos_3s_location_and_bgh_three_tier_routing(client, fake_db):
    r = client.post(
        "/api/reports/submit",
        json=_legacy_body(severity_level=4, emergency=True, location="Nhà vệ sinh khu B"),
    )
    assert r.status_code == 200, r.text
    rid = r.json()["id"]
    assert "NHÀ VỆ SINH KHU B" in fake_db.reports[rid]["sanitized_summary"]
    assert fake_db.reports[rid]["sanitized_location"] == "Nhà vệ sinh khu B"

    # BGH đăng nhập → phân luồng 3 cấp (ON_SCENE, QLHS, TTL)
    bgh = client.post(
        "/api/auth/login",
        json={"username": "bgh@test.vn", "password": "matkhau-dung"},
    ).json()["access_token"]
    h = {"Authorization": f"Bearer {bgh}"}
    for target in ("ON_SCENE", "QLHS", "TTL"):
        rr = client.post(f"/api/reports/{rid}/route", headers=h, json={"target": target})
        assert rr.status_code == 200, rr.text
        assert rr.json()["target"] == target


def test_pccc_sos_instant_and_prelogin_live_alerts(client, fake_db):
    r = client.post(
        "/api/v1/pccc/sos-instant",
        json={"school_slug": SCHOOL_SLUG, "location": "Cầu thang lầu 3", "trigger": "TRIPLE_TAP"},
    )
    assert r.status_code == 200, r.text
    rid = r.json()["id"]
    assert rid.startswith("SOS-2026-")

    # Không cần token đăng nhập vẫn nhận được tín hiệu chuông PCCC (chỉ tọa độ, không nội dung)
    live = client.get(f"/api/v1/pccc/live-alerts?school_slug={SCHOOL_SLUG}")
    assert live.status_code == 200, live.text
    alerts = live.json()["alerts"]
    mine = next((a for a in alerts if a["id"] == rid), None)
    assert mine is not None
    assert mine["location"] == "Cầu thang lầu 3"
    assert "encrypted_payload" not in mine and "stego_image_path" not in mine


def test_doet_create_unit_and_pccc_device_registration(client, fake_db):
    # 1. Sở GD&ĐT tạo mới đơn vị trường học + thông tin người đứng đầu + tài khoản đơn vị
    doet_token = client.post(
        "/api/auth/login",
        json={"username": "sogddt@test.vn", "password": "matkhau-dung"},
    ).json()["access_token"]
    r = client.post(
        "/api/v1/doet/units",
        headers={"Authorization": f"Bearer {doet_token}"},
        json={
            "unit_name": "THPT Nguyễn Hữu Huân",
            "unit_code": "79-THPT-NHH",
            "address": "11 Đoàn Kết, P. Bình Thọ, TP. Thủ Đức",
            "head_name": "Nguyễn Thị Lan",
            "head_title": "Hiệu trưởng",
            "head_phone": "028 3896 1234",
            "account_email": "bgh@nguyenhuuhuan.edu.vn",
            "password": "Nhh@2026",
            "role": "BGH",
        },
    )
    assert r.status_code == 200, r.text
    data = r.json()
    assert data["school"]["name"] == "THPT Nguyễn Hữu Huân"
    assert data["user"]["email"] == "bgh@nguyenhuuhuan.edu.vn"
    assert data["user"]["role"] == "BGH"

    # 2. BGH được phân quyền tự động lưu thiết bị khi bấm 'Cài app PCCC (1 chạm)'
    bgh_token = client.post(
        "/api/auth/login",
        json={"username": "bgh@test.vn", "password": "matkhau-dung"},
    ).json()["access_token"]
    reg = client.post(
        "/api/v1/pccc/devices/register",
        headers={"Authorization": f"Bearer {bgh_token}"},
        json={
            "device_key": "iphone-bgh-001",
            "device_label": "iPhone 15 Pro — Safari PWA",
            "platform": "iOS",
            "permission_state": "granted",
        },
    )
    assert reg.status_code == 200, reg.text
    assert reg.json()["total_devices"] >= 1
    devs = client.get(
        "/api/v1/pccc/devices",
        headers={"Authorization": f"Bearer {bgh_token}"},
    )
    assert devs.status_code == 200
    assert any(d["device_label"] == "iPhone 15 Pro — Safari PWA" for d in devs.json()["devices"])
