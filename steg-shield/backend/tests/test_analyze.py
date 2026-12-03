"""
Test POST /reports/{id}/analyze — AI tinh chỉnh + tái điều phối khi nâng cấp.
(kịch bản kiểm chứng #4: pre_level=1 → AI ra L3 → dispatch thứ 2 + thông báo BGH)
"""
import hashlib

from conftest import make_png_bytes, stego_payload


def _create_report(client, fake_db, pre_level=1):
    png = make_png_bytes()
    body = stego_payload(png, hashlib.sha256(png).hexdigest())
    body["pre_level"] = pre_level
    res = client.post("/api/v1/reports/submit", json=body)
    assert res.status_code == 200, res.text
    return res.json()["id"]


def _login(client, email="gvcn@test.vn"):
    res = client.post(
        "/api/v1/auth/login", json={"email": email, "password": "matkhau-dung"}
    )
    return res.json()["token"]["access_token"]


def test_analyze_escalates_and_redispatches(client, fake_db):
    report_id = _create_report(client, fake_db, pre_level=1)
    token = _login(client)
    n_notifications_before = len(fake_db.notifications)

    res = client.post(
        f"/api/v1/reports/{report_id}/analyze",
        headers={"Authorization": f"Bearer {token}"},
        json={"messages": ["Chúng nó đe dọa tống tiền và dọa bêu rếu clip"], "description": ""},
    )
    assert res.status_code == 200, res.text
    data = res.json()
    # Rule-based AI phân loại câu L3
    assert data["level"] == "3"
    assert data["outcome"]["escalated"] is True
    # Ma trận điều phối mới (góp ý Phó Hiệu trưởng): L3 → BGH + GVCN + TTL
    assert set(data["outcome"]["dispatched_to"]) == {"BGH", "GVCN", "TTL"}

    # DB: level đã nâng cấp
    report = fake_db.reports[report_id]
    assert report["level"] == 3
    assert report["analysis"]["level"] == "3"

    # Dispatch thứ 2 đã ghi + thông báo mới cho BGH
    assert len(fake_db.dispatches) == 2
    assert fake_db.dispatches[1]["level"] == 3
    assert len(fake_db.notifications) > n_notifications_before
    assert any(a["action"] == "analyze" for a in fake_db.audits)


def test_analyze_no_downgrade_keeps_level(client, fake_db):
    """AI thấp hơn cấp hiện tại → không giáng cấp, không dispatch lại."""
    report_id = _create_report(client, fake_db, pre_level=4)
    token = _login(client)

    res = client.post(
        f"/api/v1/reports/{report_id}/analyze",
        headers={"Authorization": f"Bearer {token}"},
        json={"messages": ["hai đứa cãi nhau nhỏ"], "description": ""},
    )
    assert res.status_code == 200
    assert res.json()["outcome"]["escalated"] is False
    assert fake_db.reports[report_id]["level"] == 4  # giữ nguyên L4
    assert len(fake_db.dispatches) == 1  # không dispatch thêm


def test_analyze_requires_auth(client, fake_db):
    report_id = _create_report(client, fake_db)
    res = client.post(
        f"/api/v1/reports/{report_id}/analyze",
        json={"messages": ["x"]},
    )
    assert res.status_code == 401


def test_update_status_workflow(client, fake_db):
    report_id = _create_report(client, fake_db)
    token = _login(client)
    res = client.patch(
        f"/api/v1/reports/{report_id}/status",
        headers={"Authorization": f"Bearer {token}"},
        json={"status": "resolved"},
    )
    assert res.status_code == 200
    assert fake_db.reports[report_id]["status"] == "resolved"

    # Trạng thái lạ → 400
    res2 = client.patch(
        f"/api/v1/reports/{report_id}/status",
        headers={"Authorization": f"Bearer {token}"},
        json={"status": "khong-hople"},
    )
    assert res2.status_code == 400
