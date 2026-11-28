"""
Test GET /api/v1/verify/{sha256} — trang công khai "chứng minh tồn tại
mà không lộ nội dung" (zero-knowledge existence proof).

Đảm bảo:
  - hash đúng → exists=True + chỉ metadata (KHÔNG có trường nội dung/URL ảnh)
  - hash lạ → exists=False, HTTP 200 (người nộp tự kiểm tra được)
  - hash sai định dạng → 400
  - công khai (không cần token)
"""
import hashlib

from conftest import make_png_bytes, stego_payload


def _submit_one(client) -> tuple[str, str]:
    png = make_png_bytes(seed=11)
    sha = hashlib.sha256(png).hexdigest()
    res = client.post("/api/v1/reports/submit", json=stego_payload(png, sha))
    assert res.status_code == 200, res.text
    return sha, res.json()["id"]


def test_verify_existing_hash_returns_metadata_only(client, fake_db):
    sha, _rid = _submit_one(client)
    res = client.get(f"/api/v1/verify/{sha}")
    assert res.status_code == 200, res.text
    data = res.json()
    assert data["exists"] is True
    assert data["submitted_at"]
    assert data["school_name"] == "THPT Test"
    assert "zero-knowledge" in data["message"]
    # CHỈ metadata — không có nội dung, không có đường dẫn kho, không có ai gửi
    assert set(data.keys()) == {"exists", "submitted_at", "level", "school_name", "message"}
    assert "signed_url" not in data
    assert "storage_path" not in data
    assert "messages" not in data
    assert "description" not in data


def test_verify_unknown_hash_returns_exists_false(client, fake_db):
    res = client.get("/api/v1/verify/" + "ab" * 32)
    assert res.status_code == 200
    data = res.json()
    assert data["exists"] is False
    assert "message" in data


def test_verify_rejects_malformed_hash(client, fake_db):
    for bad in ("nothex", "ab" * 31, "zz" * 32, "ABCD" * 16 + "GH"):
        res = client.get(f"/api/v1/verify/{bad}")
        assert res.status_code == 400, f"{bad} phải bị chặn 400"


def test_verify_is_public_no_token_needed(client, fake_db):
    sha, _rid = _submit_one(client)
    res = client.get(f"/api/v1/verify/{sha}")   # không Authorization
    assert res.status_code == 200
    assert res.json()["exists"] is True
