"""Test GET /reports/stats — thống kê theo cấp/trạng thái + xu hướng 14 ngày."""
from conftest import make_png_bytes, stego_payload


def _create(client, fake_db, pre_level, report_id="r-stats"):
    png = make_png_bytes(seed=len(report_id))
    body = stego_payload(png, __import__("hashlib").sha256(png).hexdigest())
    body["pre_level"] = pre_level
    res = client.post("/api/v1/reports/submit", json=body)
    assert res.status_code == 200, res.text
    rid = res.json()["id"]
    if report_id != "r-stats":  # đổi trạng thái nếu muốn
        fake_db.reports[rid]["status"] = report_id
    return rid


def test_stats_matches_db(client, fake_db):
    _create(client, fake_db, pre_level=4)                    # L4
    _create(client, fake_db, pre_level=1)                    # L1
    rid3 = _create(client, fake_db, pre_level=1)
    fake_db.reports[rid3]["level"] = 3                        # mô phỏng AI nâng cấp 1→3
    fake_db.reports[rid3]["status"] = "resolved"

    token_res = client.post(
        "/api/v1/auth/login",
        json={"email": "gvcn@test.vn", "password": "matkhau-dung"},
    )
    token = token_res.json()["token"]["access_token"]

    res = client.get(
        "/api/v1/reports/stats", headers={"Authorization": f"Bearer {token}"}
    )
    assert res.status_code == 200, res.text
    data = res.json()

    assert data["total"] == 3
    assert data["by_level"]["1"] == 1
    assert data["by_level"]["3"] == 1
    assert data["by_level"]["4"] == 1
    assert data["by_status"]["dispatched"] == 2
    assert data["by_status"]["resolved"] == 1
    assert data["escalated_count"] == 1                       # 1 → 3

    # Xu hướng 14 ngày: hôm nay = 3 báo cáo, đủ 14 phần tử
    assert len(data["trend"]) == 14
    assert data["trend"][-1]["count"] == 3


def test_stats_requires_auth(client, fake_db):
    res = client.get("/api/v1/reports/stats")
    assert res.status_code == 401
