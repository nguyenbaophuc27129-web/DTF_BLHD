"""
Test rate limit — kịch bản kiểm chứng #7: 11 submit/phút → 429,
dò challenge > 5 lần/phút → 429.
"""
from conftest import SCHOOL_SLUG, make_png_bytes, stego_payload


def test_submit_11th_in_a_minute_gets_429(client, fake_db):
    body = stego_payload(make_png_bytes(seed=1), "0" * 64)  # hash sai cũng ổn: chặn trước hash

    codes = []
    for i in range(11):
        body["image_sha256"] = f"{i:064x}"  # mỗi lần khác nhau
        res = client.post("/api/v1/reports/submit", json=body)
        codes.append(res.status_code)

    assert all(c == 400 for c in codes[:10])   # 10 lần đầu: chặn ở bước hash (không phải 429)
    assert codes[10] == 429                    # lần 11: bị rate limit


def test_verify_challenge_6th_in_a_minute_gets_429(client, fake_db):
    codes = []
    for i in range(6):
        res = client.post(
            f"/api/v1/schools/{SCHOOL_SLUG}/verify-challenge",
            json={"challenge": "ff" * 32},  # mã sai
        )
        codes.append(res.status_code)

    assert codes.count(403) == 5   # 5 lần đầu: sai mã 403
    assert codes[5] == 429         # lần 6: rate limit


def test_different_ips_have_separate_limits(client, fake_db, monkeypatch):
    from app.services import ratelimit

    body = stego_payload(make_png_bytes(seed=2), "0" * 64)
    for i in range(10):
        body["image_sha256"] = f"{i:064x}"
        res = client.post("/api/v1/reports/submit", json=body)
        assert res.status_code == 400

    # Đổi IP "thật" qua X-Forwarded-For → được tính bù riêng
    res = client.post(
        "/api/v1/reports/submit",
        json=body,
        headers={"X-Forwarded-For": "203.0.113.9"},
    )
    assert res.status_code == 400  # không 429

    # Kiểm tra trực tiếp hàm chọn IP
    req = type("R", (), {"headers": {"x-forwarded-for": "1.2.3.4, 5.6.7.8"},
                         "client": None})()
    assert ratelimit.client_ip(req) == "1.2.3.4"
