"""
Cầu truy vết 2 chiều + SLA Time-Lock Escrow + Giám sát Sở GD&ĐT.

Mọi số assert đều giải thích được từ dữ liệu seed (conftest):
- submit tạo phiếu với tracking_code 6 ký tự + sla_due_at theo SLA_XU_LY_GIO
  (Cấp 4 → SLA 2h — pre_level mặc định của stego_payload là 4)
- FakeDB tạo report trực tiếp qua db.create_report (không qua HTTP) khi cần
  kiểm soát chính xác sla_due_at quá hạn
"""
import base64
import hashlib
from datetime import datetime, timedelta, timezone

import pytest

from conftest import make_png_bytes, stego_payload

PNG = make_png_bytes(seed=42)
SHA = hashlib.sha256(PNG).hexdigest()


def _submit(client):
    res = client.post("/api/v1/reports/submit", json=stego_payload(PNG, SHA))
    assert res.status_code == 200, res.text
    return res.json()


# ===================== MÃ TRUY VẾT 2 CHIỀU =====================

class TestTrackingCode:
    def test_submit_tra_ma_truy_vet_dung_dinh_dang(self, client):
        """stego_payload pre_level=4 → submit phải trả mã 6 ký tự dạng XXX-XXX,
        ký tự thuộc bảng 31 (không 0/O/1/I/L) — dễ đọc qua điện thoại."""
        data = _submit(client)
        code = data["tracking_code"]
        assert code is not None and len(code) == 7 and code[3] == "-"
        allowed = set("23456789ABCDEFGHJKMNPQRSTUVWXYZ")
        assert set(code.replace("-", "")) <= allowed

    def test_track_hop_le_tra_trang_thai_trung_tinh(self, client):
        data = _submit(client)
        res = client.get(f"/api/v1/track/{data['tracking_code']}")
        assert res.status_code == 200, res.text
        body = res.json()
        assert body["exists"] is True
        assert body["status"] == "dispatched"
        # Nhãn trung tính — không chứa chữ "bạo lực" (anti-leak labels.ts)
        assert "bạo lực" not in body["status_label"]
        assert body["level"] == 4  # stego_payload gửi pre_level=4
        assert body["evidence_count"] == 2  # stego_payload evidence_count=2
        assert body["sla_due_at"] is not None  # Cấp 4 → deadline SLA 2h
        assert body["sla_overdue"] is False  # vừa nộp, còn xa hạn

    def test_track_chap_nhan_ma_khong_gach_ngang(self, client):
        """Học sinh gõ mã không dấu gạch (K7R4XZ) vẫn tra được — normalize."""
        data = _submit(client)
        flat = data["tracking_code"].replace("-", "")
        res = client.get(f"/api/v1/track/{flat}")
        assert res.status_code == 200
        assert res.json()["exists"] is True

    def test_track_sai_ma_tra_exists_false(self, client):
        _submit(client)
        res = client.get("/api/v1/track/999-999")  # '9' nằm trong bảng 31 → regex OK
        assert res.status_code == 200
        assert res.json()["exists"] is False

    def test_track_ma_loi_dinh_dang_bi_400(self, client):
        for bad in ("AAA-1111", "IIO-OOP", "abc", "AA1-222"):
            res = client.get(f"/api/v1/track/{bad}")
            assert res.status_code == 400, bad

    def test_bo_sung_bang_chung_khong_mat_an_danh(self, client):
        """Có MÃ + SHA-256 biên nhận gốc → nộp thêm 1 ảnh stego mới, count 2→3.
        Server không biết ai gửi (không có trường định danh nào trong request)."""
        data = _submit(client)
        png2 = make_png_bytes(seed=99)
        res = client.post(
            f"/api/v1/track/{data['tracking_code']}/evidence",
            json={
                "image_sha256": SHA,
                "stego_image": "data:image/png;base64,"
                + base64.b64encode(png2).decode(),
            },
        )
        assert res.status_code == 200, res.text
        body = res.json()
        assert body["ok"] is True
        assert body["evidence_count"] == 3  # 2 ban đầu (stego_payload) + 1

    def test_bo_sung_sai_sha_bien_nhan_bi_403(self, client):
        """Có mã nhưng không có biên nhận gốc (SHA khác) → chặn: người lạ
        chỉ nhìn cướp được mã vẫn không thể bẩn phiếu."""
        data = _submit(client)
        png2 = make_png_bytes(seed=7)
        res = client.post(
            f"/api/v1/track/{data['tracking_code']}/evidence",
            json={
                "image_sha256": "ff" * 32,
                "stego_image": "data:image/png;base64,"
                + base64.b64encode(png2).decode(),
            },
        )
        assert res.status_code == 403


# ===================== SLA TIME-LOCK ESCROW =====================

def _seed_breached(client, level=3, hours_over=2):
    """Tạo phiếu quá hạn SLA 2 giờ (chưa resolved) trực tiếp qua FakeDB."""
    from app.main import db_service
    overdue = datetime.utcnow() - timedelta(hours=hours_over)
    return db_service.create_report({
        "id": "RPT-SLA-001",
        "school_id": "school-1",
        "level": level,
        "pre_level": level,
        "status": "dispatched",
        "image_sha256": "ab" * 32,
        "tracking_code": "TTT-001",
        "sla_due_at": overdue.isoformat(),
        "created_at": (datetime.utcnow() - timedelta(hours=26)).isoformat(),
    })


class TestSlaEscrow:
    def test_sweep_tu_escalate_phieu_qua_han(self, client):
        from app.main import db_service
        principal = client.post("/api/v1/auth/login",
                                json={"email": "principal@test.vn",
                                      "password": "matkhau-dung"}).json()["token"]["access_token"]
        _seed_breached(client, level=3)
        res = client.post("/api/v1/sla/sweep",
                          headers={"Authorization": f"Bearer {principal}"})
        assert res.status_code == 200, res.text
        assert res.json() == {"checked": 1, "escalated": 1}

        # Sau sweep: phiếu đã đánh dấu escalated + BGH nhận thông báo cảnh báo
        # (principal = bộ chữ cũ → canon BGH, vẫn nhận đúng)
        assert db_service.get_report("RPT-SLA-001")["sla_escalated"] is True
        notifs = [n for n in db_service.list_notifications("user-principal")
                  if "QUÁ HẠN SLA" in n["title"]]
        assert len(notifs) == 1
        # Dispatch record lên cấp giám sát SO_GDDT (chống ém nhẹm)
        dispatches = db_service.list_dispatches_for_report("RPT-SLA-001")
        assert any(d["target_roles"] == ["SO_GDDT"] for d in dispatches)

    def test_phieu_da_resolved_khong_bao_escalate(self, client):
        from app.main import db_service
        principal = client.post("/api/v1/auth/login",
                                json={"email": "principal@test.vn",
                                      "password": "matkhau-dung"}).json()["token"]["access_token"]
        r = _seed_breached(client, level=3)
        db_service.update_report(r["id"], {"status": "resolved"})
        res = client.post("/api/v1/sla/sweep",
                          headers={"Authorization": f"Bearer {principal}"})
        assert res.json() == {"checked": 0, "escalated": 0}

    def test_sweep_gvcn_khong_du_quyen_403(self, client):
        gvcn = client.post("/api/v1/auth/login",
                           json={"email": "gvcn@test.vn",
                                 "password": "matkhau-dung"}).json()["token"]["access_token"]
        res = client.post("/api/v1/sla/sweep",
                          headers={"Authorization": f"Bearer {gvcn}"})
        assert res.status_code == 403

    def test_stats_co_sla_overdue_va_escalated(self, client):
        """1 phiếu quá hạn chưa escalate → sweep tự chạy khi đọc stats:
        sla_overdue=1 và sau sweep sla_escalated=1 (phiếu được cập nhật cờ)."""
        principal = client.post("/api/v1/auth/login",
                                json={"email": "principal@test.vn",
                                      "password": "matkhau-dung"}).json()["token"]["access_token"]
        _seed_breached(client, level=2)
        res = client.get("/api/v1/reports/stats",
                         headers={"Authorization": f"Bearer {principal}"})
        assert res.status_code == 200
        body = res.json()
        assert body["sla_overdue"] == 1
        assert body["sla_escalated"] == 1  # sweep chạy trước rồi mới tổng hợp


# ===================== GIÁM SÁT SỞ GD&ĐT =====================

class TestSupervisor:
    def test_supa_admin_xem_bang_giam_sat_lien_truong(self, client):
        _submit(client)  # 1 phiếu qua HTTP (school-1)
        # admin@test.vn = bộ chữ cũ "admin" → canon SUPER_ADMIN (được xem bảng giám sát)
        so = client.post("/api/v1/auth/login",
                         json={"email": "admin@test.vn",
                               "password": "matkhau-dung"}).json()["token"]["access_token"]
        res = client.get("/api/v1/supervisor/stats",
                         headers={"Authorization": f"Bearer {so}"})
        assert res.status_code == 200, res.text
        body = res.json()
        assert body["total"] == 1
        assert body["by_level"]["4"] == 1  # stego_payload pre_level=4
        school = body["schools"][0]
        assert school["total"] == 1
        assert school["name"] == "THPT Test"

    def test_gvcn_khong_vao_bang_giam_sat_403(self, client):
        gvcn = client.post("/api/v1/auth/login",
                           json={"email": "gvcn@test.vn",
                                 "password": "matkhau-dung"}).json()["token"]["access_token"]
        res = client.get("/api/v1/supervisor/stats",
                         headers={"Authorization": f"Bearer {gvcn}"})
        assert res.status_code == 403

    def test_so_gddt_khong_xem_danh_sach_phieu_403(self, client):
        """Sở không xem list phiếu từng trường — chỉ xem bảng tổng hợp,
        phản hồi góp ý 'Sở giám sát, hạn chế ém nhẹm nhưng vẫn zero-knowledge'."""
        from app.main import db_service
        from app.services.auth_service import hash_password
        db_service.users["sogddt@test.vn"] = {
            "id": "user-so", "school_id": "school-1", "email": "sogddt@test.vn",
            "password_hash": hash_password("mk"),
            "full_name": "SỞ TEST", "role": "SO_GDDT", "assigned_class": "ALL",
            "is_active": True,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        so = client.post("/api/v1/auth/login",
                         json={"email": "sogddt@test.vn",
                               "password": "mk"}).json()["token"]["access_token"]
        res = client.get("/api/v1/reports", headers={"Authorization": f"Bearer {so}"})
        assert res.status_code == 403
