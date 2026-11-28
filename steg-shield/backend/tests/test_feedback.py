"""Test 4.1 — POST /reports/{id}/feedback (giáo viên chấm lại AI)."""
from conftest import make_png_bytes, stego_payload


def _login(client, email="gvcn@test.vn"):
    res = client.post(
        "/api/v1/auth/login", json={"email": email, "password": "matkhau-dung"}
    )
    return res.json()["token"]["access_token"]


def _create_report(client):
    png = make_png_bytes()
    body = stego_payload(png, __import__("hashlib").sha256(png).hexdigest())
    res = client.post("/api/v1/reports/submit", json=body)
    return res.json()["id"]


def test_feedback_correct_and_wrong(client, fake_db):
    rid = _create_report(client)
    token = _login(client)
    h = {"Authorization": f"Bearer {token}"}

    # AI đúng + đóng góp sample_text
    res = client.post(f"/api/v1/reports/{rid}/feedback", headers=h, json={
        "is_correct": True,
        "sample_text": "nó dọa tống tiền t mỗi tuần",
        "contribute_text": True,
    })
    assert res.status_code == 200, res.text

    # AI sai → phải có suggested_level
    res2 = client.post(f"/api/v1/reports/{rid}/feedback", headers=h, json={
        "is_correct": False, "suggested_level": 4,
    })
    assert res2.status_code == 200

    # AI sai mà không có cấp → 400
    res3 = client.post(f"/api/v1/reports/{rid}/feedback", headers=h, json={
        "is_correct": False,
    })
    assert res3.status_code == 400

    assert len(fake_db.feedback) == 2
    assert fake_db.feedback[0]["sample_text"] == "nó dọa tống tiền t mỗi tuần"
    assert fake_db.feedback[1]["suggested_level"] == 4


def test_feedback_text_not_saved_without_consent(client, fake_db):
    rid = _create_report(client)
    token = _login(client)
    res = client.post(f"/api/v1/reports/{rid}/feedback",
                      headers={"Authorization": f"Bearer {token}"},
                      json={"is_correct": True, "sample_text": "nhạy cảm", "contribute_text": False})
    assert res.status_code == 200
    assert fake_db.feedback[0]["sample_text"] is None  # không lưu khi không tick


def test_feedback_requires_auth(client, fake_db):
    rid = _create_report(client)
    res = client.post(f"/api/v1/reports/{rid}/feedback", json={"is_correct": True})
    assert res.status_code == 401


def test_feedback_requires_same_school(client, fake_db, monkeypatch):
    """User trường khác → 403."""
    rid = _create_report(client)
    fake_db.users["khac@test.vn"] = {
        **fake_db.users["gvcn@test.vn"],
        "id": "user-other-school", "school_id": "school-2", "email": "khac@test.vn",
    }
    token_res = client.post(
        "/api/v1/auth/login", json={"email": "khac@test.vn", "password": "matkhau-dung"}
    )
    token = token_res.json()["token"]["access_token"]
    res = client.post(f"/api/v1/reports/{rid}/feedback",
                      headers={"Authorization": f"Bearer {token}"},
                      json={"is_correct": True})
    assert res.status_code == 403
