"""
Test PATCH /reports/{id}/status — QUY_TRINH_XU_LY_AN_TOAN_NAN_NHAN.md mục 4.1/4.2.

4.1 "Chỉ ghi nhận – theo dõi" (monitoring):
  - chấp nhận trạng thái monitoring
  - đếm mẫu hình lặp: số báo cáo CÙNG CẤP trong 30 ngày (metadata-only)
  - pattern_repeat=True khi đếm >= 3 (đủ điều kiện cân nhắc biện pháp độ lộ 0–1)
4.2: nhãn trung tính nằm ở frontend (labels.test.ts) — test backend bảo đảm
  response KHÔNG trả về bất kỳ text nội dung nào (chỉ metadata).
"""
import hashlib

from conftest import make_png_bytes, stego_payload, login_token


def _submit(client, pre_level: int, rid: str) -> str:
    png = make_png_bytes(seed=abs(hash(rid)) % 1000)
    body = stego_payload(png, hashlib.sha256(png).hexdigest())
    body["pre_level"] = pre_level
    res = client.post("/api/v1/reports/submit", json=body)
    assert res.status_code == 200, res.text
    return res.json()["id"]


def test_monitoring_accepted_and_counts_pattern(client, fake_db):
    """2 báo cáo cùng cấp 3 → PATCH monitoring → pattern_count=2, chưa đạt ngưỡng."""
    r1 = _submit(client, pre_level=3, rid="a")
    r2 = _submit(client, pre_level=1, rid="b")  # khác cấp → không đếm
    _ = r2
    token = login_token(client, "gvcn@test.vn")

    res = client.patch(
        f"/api/v1/reports/{r1}/status",
        json={"status": "monitoring"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200, res.text
    data = res.json()
    assert data["ok"] is True
    assert data["status"] == "monitoring"
    assert data["pattern_count"] == 1          # chỉ đếm chính nó (cùng cấp 3)
    assert data["pattern_repeat"] is False
    # trạng thái đã lưu
    assert fake_db.reports[r1]["status"] == "monitoring"


def test_monitoring_pattern_repeat_at_threshold(client, fake_db):
    """3 báo cáo cùng cấp 4 → báo cáo mới nhất chuyển monitoring → repeat=True."""
    ids = [_submit(client, pre_level=4, rid=s) for s in ("x", "y", "z")]
    token = login_token(client, "principal@test.vn")
    res = client.patch(
        f"/api/v1/reports/{ids[-1]}/status",
        json={"status": "monitoring"},
        headers={"Authorization": f"Bearer {token}"},
    )
    data = res.json()
    assert res.status_code == 200, res.text
    assert data["pattern_count"] == 3
    assert data["pattern_repeat"] is True


def test_monitoring_counts_only_last_30_days(client, fake_db):
    """Báo cáo cùng cấp cũ hơn 30 ngày KHÔNG được đếm (metadata-only theo cửa sổ)."""
    from datetime import datetime, timedelta
    r_old = _submit(client, pre_level=2, rid="old")
    fake_db.reports[r_old]["created_at"] = (
        datetime.utcnow() - timedelta(days=45)
    ).isoformat()
    r_new = _submit(client, pre_level=2, rid="new")

    token = login_token(client, "gvcn@test.vn")
    res = client.patch(
        f"/api/v1/reports/{r_new}/status",
        json={"status": "monitoring"},
        headers={"Authorization": f"Bearer {token}"},
    )
    data = res.json()
    assert res.status_code == 200, res.text
    assert data["pattern_count"] == 1
    assert data["pattern_repeat"] is False


def test_status_rejects_unknown_value(client, fake_db):
    rid = _submit(client, pre_level=1, rid="s")
    token = login_token(client, "gvcn@test.vn")
    res = client.patch(
        f"/api/v1/reports/{rid}/status",
        json={"status": "cong_bo_danh_tinh"},   # không hợp lệ
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 400
    assert "monitoring" in res.json()["detail"]


def test_status_requires_auth(client, fake_db):
    rid = _submit(client, pre_level=1, rid="noauth")
    res = client.patch(f"/api/v1/reports/{rid}/status", json={"status": "monitoring"})
    assert res.status_code == 401


def test_status_forbidden_for_other_school(client, fake_db):
    """Báo cáo của trường khác → 403 (trường chỉ thấy vụ của mình)."""
    rid = _submit(client, pre_level=1, rid="other")
    fake_db.reports[rid]["school_id"] = "school-2"

    token = login_token(client, "principal@test.vn")
    res = client.patch(
        f"/api/v1/reports/{rid}/status",
        json={"status": "monitoring"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 403


def test_monitoring_response_has_no_content_fields(client, fake_db):
    """4.2: response chỉ metadata — không có trường nội dung bằng chứng."""
    rid = _submit(client, pre_level=2, rid="meta")
    token = login_token(client, "gvcn@test.vn")
    res = client.patch(
        f"/api/v1/reports/{rid}/status",
        json={"status": "monitoring"},
        headers={"Authorization": f"Bearer {token}"},
    )
    keys = set(res.json().keys())
    assert keys == {"ok", "status", "pattern_count", "pattern_repeat"}
