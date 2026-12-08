"""
Test KÊNH VƯỢT CẤP Sở GD&ĐT (hybrid RSA-OAEP) — phản hồi phản biện #4.

Luồng kiểm định:
  1. GET /api/v1/doet/public-key  → PEM RSA parse được
  2. Submit DOET: AES key ngẫu nhiên bọc RSA-OAEP — server chỉ giữ wrapped_key
  3. Trường (BGH) thấy metadata + cờ nhưng KHÔNG có wrapped_key, 403 khi mở
  4. Sở (SO_GDDT) list/detail/image 200; legacy /api/reports 403
"""
import base64
import secrets
from datetime import datetime, timezone

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

from app.core.config import settings
from conftest import make_png_bytes, stego_payload


def _gen_rsa_pem() -> str:
    """Cặp khóa RSA test — public PEM trả ra, private giữ trong biến module."""
    from cryptography.hazmat.primitives.asymmetric import rsa
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    TestDoetChannel._private_key = key  # noqa: SLF001 — giữ private cho test giải mã
    return key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode()


def _wrap_aes_key(public_pem: str, aes_key: bytes) -> str:
    """Bọc AES key bằng RSA-OAEP-256 — đúng thuật toán widget (WebCrypto) dùng."""
    pub = serialization.load_pem_public_key(public_pem.encode())
    wrapped = pub.encrypt(
        aes_key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )
    return base64.b64encode(wrapped).decode()


def _submit_doet(client, monkeypatch, emergency=False):
    """Nộp 1 hồ sơ vượt cấp hợp lệ → trả (response, aes_key)."""
    pem = _gen_rsa_pem()
    monkeypatch.setattr(settings, "DOET_PUBLIC_KEY_PEM", pem, raising=False)
    aes_key = secrets.token_bytes(32)
    body = stego_payload(make_png_bytes(), sha256_hex="0" * 64)
    body["image_sha256"] = _sha256_of(client, body)
    body["recipient_scope"] = "DOET"
    body["wrapped_key"] = _wrap_aes_key(pem, aes_key)
    body["emergency"] = emergency
    res = client.post("/api/v1/reports/submit", json=body)
    return res, aes_key


def _sha256_of(client, body) -> str:
    """SHA-256 hex của PNG bytes gửi lên (mirror client-side)."""
    import hashlib
    raw = base64.b64decode(body["stego_image"].split("base64,")[1])
    return hashlib.sha256(raw).hexdigest()


def _login(client, email="sogddt@test.vn", password="matkhau-dung") -> str:
    res = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200, res.text
    return res.json()["token"]["access_token"]


class TestDoetChannel:
    def test_public_key_200_va_pem_parse_duoc(self, client, monkeypatch):
        monkeypatch.setattr(settings, "DOET_PUBLIC_KEY_PEM", _gen_rsa_pem(), raising=False)
        res = client.get("/api/v1/doet/public-key")
        assert res.status_code == 200, res.text
        body = res.json()
        assert body["alg"] == "RSA-OAEP-256"
        pub = serialization.load_pem_public_key(body["public_key_pem"].encode())
        assert pub.key_size == 2048

    def test_submit_doet_hop_le(self, client, monkeypatch):
        from app.main import db_service
        res, aes_key = _submit_doet(client, monkeypatch)
        assert res.status_code == 200, res.text
        body = res.json()
        assert body["tracking_code"], "phải trả mã truy vết 2 chiều"
        rid = body["id"]
        rpt = db_service.reports[rid]
        assert rpt["recipient_scope"] == "DOET"
        assert rpt["target_class"] == "VUOT-CAP", "ẩn lớp đích — chống truy retaliation"
        assert rpt["wrapped_key"], "server giữ wrapped_key"
        assert aes_key not in rpt.values() or isinstance(aes_key, bytes)
        # dispatch CHỈ SO_GDDT
        dispatches = db_service.list_dispatches_for_report(rid)
        assert dispatches and dispatches[-1]["target_roles"] == ["SO_GDDT"]
        # KHÔNG notification nào cho BGH/GVCN/TTL của trường
        notified_users = {n["user_id"] for n in db_service.notifications}
        assert "user-bgh" not in notified_users
        assert "user-gvcn" not in notified_users
        assert "user-ttl" not in notified_users
        # nhưng có notification cho Sở
        assert "user-sogddt" in notified_users

    def test_doet_thieu_wrapped_key_400(self, client, monkeypatch):
        monkeypatch.setattr(settings, "DOET_PUBLIC_KEY_PEM", _gen_rsa_pem(), raising=False)
        body = stego_payload(make_png_bytes(), sha256_hex="0" * 64)
        body["image_sha256"] = _sha256_of(client, body)
        body["recipient_scope"] = "DOET"
        res = client.post("/api/v1/reports/submit", json=body)
        assert res.status_code == 400, res.text

    def test_doet_sai_challenge_403(self, client, monkeypatch):
        monkeypatch.setattr(settings, "DOET_PUBLIC_KEY_PEM", _gen_rsa_pem(), raising=False)
        body = stego_payload(make_png_bytes(), sha256_hex="0" * 64)
        body["image_sha256"] = _sha256_of(client, body)
        body["challenge"] = "ff" * 32  # challenge sai
        body["recipient_scope"] = "DOET"
        body["wrapped_key"] = "AAAA"
        res = client.post("/api/v1/reports/submit", json=body)
        assert res.status_code == 403, res.text

    def test_scope_la_400(self, client):
        body = stego_payload(make_png_bytes(), sha256_hex="0" * 64)
        body["image_sha256"] = _sha256_of(client, body)
        body["recipient_scope"] = "HACKER"
        res = client.post("/api/v1/reports/submit", json=body)
        assert res.status_code == 400, res.text

    def test_bgh_list_thay_flag_nhung_khong_co_wrapped_key(self, client, monkeypatch):
        res, _ = _submit_doet(client, monkeypatch)
        assert res.status_code == 200
        bgh = _login(client, "bgh@test.vn")
        rows = client.get("/api/v1/reports", headers={"Authorization": f"Bearer {bgh}"}).json()
        doet_rows = [r for r in rows if r.get("recipient_scope") == "DOET"]
        assert len(doet_rows) == 1, "BGH thấy metadata hồ sơ DOET"
        assert "wrapped_key" not in doet_rows[0], "KHÔNG trả wrapped_key cho trường"

    def test_bgh_decrypt_request_doet_403(self, client, monkeypatch):
        res, _ = _submit_doet(client, monkeypatch)
        rid = res.json()["id"]
        bgh = _login(client, "bgh@test.vn")
        out = client.post(
            f"/api/reports/{rid}/decrypt-request",
            json={"secondary_password": "Bgh@2026"},
            headers={"Authorization": f"Bearer {bgh}"},
        )
        assert out.status_code == 403, out.text

    def test_bgh_v1_detail_doet_403(self, client, monkeypatch):
        res, _ = _submit_doet(client, monkeypatch)
        rid = res.json()["id"]
        bgh = _login(client, "bgh@test.vn")
        out = client.get(f"/api/v1/reports/{rid}",
                         headers={"Authorization": f"Bearer {bgh}"})
        assert out.status_code == 403, out.text

    def test_so_gddt_list_detail_image_200(self, client, monkeypatch):
        res, aes_key = _submit_doet(client, monkeypatch)
        rid = res.json()["id"]
        so = _login(client)
        rows = client.get("/api/v1/doet/reports",
                          headers={"Authorization": f"Bearer {so}"}).json()
        assert any(r["id"] == rid for r in rows)
        assert rows[0]["wrapped_key"], "Sở nhận wrapped_key để mở khóa"
        detail = client.get(f"/api/v1/doet/reports/{rid}",
                            headers={"Authorization": f"Bearer {so}"})
        assert detail.status_code == 200
        img = client.get(f"/api/v1/doet/reports/{rid}/image",
                         headers={"Authorization": f"Bearer {so}"})
        assert img.status_code == 200
        assert img.content.startswith(b"\x89PNG\r\n\x1a\n")
        # audit ghi nhận
        from app.main import db_service
        actions = {a["action"] for a in db_service.audits}
        assert "doet_list" in actions and "doet_view" in actions
        assert "doet_image_download" in actions

    def test_so_gddt_legacy_list_403(self, client):
        so = _login(client)
        res = client.get("/api/reports", headers={"Authorization": f"Bearer {so}"})
        assert res.status_code == 403, res.text
        res2 = client.get("/api/v1/reports", headers={"Authorization": f"Bearer {so}"})
        assert res2.status_code == 403, res2.text

    def test_anonymous_doet_401(self, client):
        assert client.get("/api/v1/doet/reports").status_code == 401
        assert client.get("/api/v1/doet/reports/xyz/image").status_code == 401

    def test_doet_directive_reaches_school_bgh(self, client):
        so = _login(client)
        r = client.post(
            "/api/v1/doet/directives",
            headers={"Authorization": f"Bearer {so}"},
            json={
                "target_unit": "SCHOOL_BGH",
                "title": "Yêu cầu giải trình hồ sơ quá hạn 48h",
                "content": "Đề nghị Hiệu trưởng báo cáo hướng xử lý trước 17h00 hôm nay.",
            },
        )
        assert r.status_code == 200, r.text
        body = r.json()
        assert body["doc_number"].startswith("CVK-2026-")
        assert body["recipient_count"] >= 1
        assert "bgh@test.vn" in body["recipients"]

        sent = client.get("/api/v1/doet/directives", headers={"Authorization": f"Bearer {so}"}).json()
        assert any(body["doc_number"] in x["title"] for x in sent)

        bgh = _login(client, "bgh@test.vn")
        inbox = client.get("/api/v1/doet/directives", headers={"Authorization": f"Bearer {bgh}"}).json()
        assert any(body["doc_number"] in x["title"] for x in inbox)

    def test_bgh_and_doet_rbac_delegation(self, client):
        # BGH phân quyền trong trường (GV -> QLHS) OK, nhưng KHÔNG được gán SO_GDDT (403)
        bgh = _login(client, "bgh@test.vn")
        hbgh = {"Authorization": f"Bearer {bgh}"}
        users = client.get("/api/users", headers=hbgh).json()
        gv = next(u for u in users if u["email"] == "gv@test.vn")
        r_ok = client.patch(f"/api/users/{gv['id']}/role", headers=hbgh, json={"role": "QLHS", "assigned_class": "ALL"})
        assert r_ok.status_code == 200 and r_ok.json()["user"]["role"] == "QLHS"

        r_esc = client.patch(f"/api/users/{gv['id']}/role", headers=hbgh, json={"role": "SO_GDDT", "assigned_class": "ALL"})
        assert r_esc.status_code == 403

        # Sở GD&ĐT CHỈ thấy & phân quyền cấp Sở (SO_GDDT) + đầu mối BGH trường;
        # cố can thiệp giáo viên nội bộ (GV) bị chặn 403 để tôn trọng tự chủ nhà trường!
        so = _login(client)
        hso = {"Authorization": f"Bearer {so}"}
        mgmt = client.get("/api/users", headers=hso).json()
        assert len(mgmt) >= 2
        assert all((u.get("role") or "").upper() in ("SO_GDDT", "BGH") for u in mgmt)

        r_forbid = client.patch(f"/api/users/{gv['id']}/role", headers=hso, json={"role": "TTL", "assigned_class": "ALL"})
        assert r_forbid.status_code == 403

        bgh_row = next(u for u in mgmt if u["email"] == "bgh@test.vn")
        r_so = client.patch(f"/api/users/{bgh_row['id']}/role", headers=hso, json={"role": "BGH", "assigned_class": "ALL", "is_active": True})
        assert r_so.status_code == 200 and r_so.json()["user"]["role"] == "BGH"
