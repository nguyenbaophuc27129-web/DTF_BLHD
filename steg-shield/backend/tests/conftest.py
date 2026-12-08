"""
STEG-SHIELD — pytest fixtures.

- Chặn tải PhoBERT/torch thật (test chỉ cần rule-based logic)
- FakeDB thay thế Supabase (in-memory) — patch ở app.main và app.services.dispatcher
- TestClient với 1 trường + user mẫu
"""
import base64
import random
import struct
import sys
import zlib
from datetime import datetime, timezone
from unittest.mock import MagicMock

# Phải stub TRƯỚC khi import app.* — tránh tải model 500MB
sys.modules.setdefault("torch", MagicMock())
sys.modules.setdefault("transformers", MagicMock())

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.services.auth_service import hash_password  # noqa: E402

# Challenge hex biết trước — giống client: SHA-256 hex của AES key
KNOWN_CHALLENGE = "ab" * 32
SCHOOL_SLUG = "test-school"


class FakeDB:
    """In-memory Supabase — đủ API mà main.py/dispatcher dùng."""

    def __init__(self):
        self.schools = {}
        self.users = {}
        self.reports = {}
        self.posts = {}
        self.notifications = []
        self.dispatches = []
        self.audits = []
        self.feedback = []
        self.uploads = {}

    # schools
    def get_school_by_slug(self, slug):
        return self.schools.get(slug)

    def get_school_by_id(self, school_id):
        for s in self.schools.values():
            if s["id"] == school_id:
                return s
        return None

    def get_all_schools(self):
        return list(self.schools.values())

    def get_school_name(self, school_id):
        for s in self.schools.values():
            if s["id"] == school_id:
                return s["name"]
        return None

    # users
    def get_user(self, uid):
        return next((u for u in self.users.values() if u["id"] == uid), None)

    def get_user_by_email(self, email):
        return self.users.get(email.lower())

    def get_users_by_roles(self, school_id, roles):
        # Quy chuẩn vai qua alias — khớp canon_role của DatabaseService:
        # route dùng bộ chuẩn uppercase (BGH, TTL...), dữ liệu/test cũ dùng
        # bộ chữ lowercase (principal, psychologist...) — cả hai phải khớp nhau.
        canon = {
            "principal": "BGH", "psychologist": "TTL", "admin": "SUPER_ADMIN",
            "gvcn": "GVCN", "gv": "GV", "bgh": "BGH", "ttl": "TTL",
            "super_admin": "SUPER_ADMIN", "so_gddt": "SO_GDDT",
        }
        wanted = {canon.get(r.lower(), r.upper()) for r in roles}
        return [
            u for u in self.users.values()
            if u["school_id"] == school_id
            and canon.get(u["role"].lower(), u["role"].upper()) in wanted
            and u.get("is_active")
        ]

    def get_users_by_role_all(self, role):
        """Mọi user 1 vai trên toàn hệ thống (kênh vượt cấp — SO_GDDT)."""
        canon = {
            "principal": "BGH", "psychologist": "TTL", "admin": "SUPER_ADMIN",
            "gvcn": "GVCN", "gv": "GV", "bgh": "BGH", "ttl": "TTL",
            "super_admin": "SUPER_ADMIN", "so_gddt": "SO_GDDT",
        }
        wanted = canon.get((role or "").lower(), (role or "").upper())
        return [
            u for u in self.users.values()
            if canon.get(u["role"].lower(), u["role"].upper()) == wanted
            and u.get("is_active")
        ]

    def get_users_by_school(self, school_id):
        return [u for u in self.users.values() if u.get("school_id") == school_id]

    def list_management_users_all(self):
        return [
            {**u, "school_name": "THPT Test"}
            for u in self.users.values()
            if (u.get("role") or "").upper() in ("SO_GDDT", "BGH")
        ]

    def update_user_role(self, user_id, new_role, assigned_class=None, is_active=None):
        for u in self.users.values():
            if u["id"] == user_id:
                u["role"] = new_role
                if assigned_class is not None:
                    u["assigned_class"] = assigned_class
                if is_active is not None:
                    u["is_active"] = bool(is_active)
                return dict(u)
        return None

    def create_doet_unit_and_head(
        self,
        unit_name,
        account_email,
        password,
        head_name,
        head_title="Hiệu trưởng",
        head_phone="",
        unit_code="",
        address="",
        role="BGH",
        school_secret="MA-BAO-MAT-2026",
    ):
        from app.services.auth_service import hash_password
        email_norm = account_email.strip().lower()
        if email_norm in self.users:
            raise ValueError(f"Tài khoản đơn vị '{email_norm}' đã tồn tại trong hệ thống.")
        sid = f"school-{len(self.schools)+1}"
        slug = unit_name.lower().replace(" ", "-")
        sc = {
            "id": sid,
            "name": unit_name.strip(),
            "slug": slug,
            "unit_code": unit_code or "79-UNIT",
            "address": address,
            "head_name": head_name,
            "head_title": head_title,
            "head_phone": head_phone,
            "is_active": True,
        }
        self.schools[slug] = sc
        uid = f"user-{len(self.users)+1}"
        u = {
            "id": uid,
            "email": email_norm,
            "full_name": f"{head_name} ({head_title})",
            "role": role.upper(),
            "school_id": sid,
            "school_name": sc["name"],
            "assigned_class": "ALL",
            "password_hash": hash_password(password),
            "is_active": True,
            "created_at": datetime.utcnow().isoformat(),
        }
        self.users[email_norm] = u
        return {"school": sc, "user": u}

    def upsert_pccc_device(self, fields):
        if not hasattr(self, "pccc_devices"):
            self.pccc_devices = {}
        row = {
            "id": f"DEV-{len(self.pccc_devices)+1:04d}",
            **fields,
            "is_active": True,
            "last_seen_at": datetime.utcnow().isoformat(),
        }
        self.pccc_devices[fields["device_key"]] = row
        return row

    def list_pccc_devices(self, school_id=None):
        devs = list(getattr(self, "pccc_devices", {}).values())
        if school_id:
            devs = [d for d in devs if d.get("school_id") == school_id]
        return devs

    # reports
    def create_report(self, fields):
        fields = {**fields, "created_at": datetime.utcnow().isoformat()}
        self.reports[fields["id"]] = fields
        return fields

    def get_report(self, rid):
        return self.reports.get(rid)

    def get_report_by_sha256(self, sha256_hex):
        hex_norm = (sha256_hex or "").lower()
        return next(
            (r for r in self.reports.values()
             if (r.get("image_sha256") or "").lower() == hex_norm),
            None,
        )

    def get_report_by_tracking_code(self, code):
        norm = (code or "").upper().strip()
        return next(
            (r for r in self.reports.values()
             if (r.get("tracking_code") or "").upper() == norm),
            None,
        )

    def list_reports(self, school_id, target_class=None, role="BGH",
                     status=None, level=None, limit=100):
        # Quy chuẩn vai — khớp canon_role của DatabaseService (bộ uppercase
        # chuẩn + bộ chữ cũ lowercase trong dữ liệu cũ).
        canon = {
            "principal": "BGH", "psychologist": "TTL", "admin": "SUPER_ADMIN",
            "gvcn": "GVCN", "gv": "GV", "bgh": "BGH", "ttl": "TTL",
            "super_admin": "SUPER_ADMIN", "so_gddt": "SO_GDDT",
        }
        role_canon = canon.get((role or "").lower(), (role or "").upper())
        out = [r for r in self.reports.values() if r["school_id"] == school_id]
        if role_canon == "GVCN" and target_class and target_class != "ALL":
            out = [r for r in out if r.get("target_class") == target_class]
        if status:
            out = [r for r in out if r["status"] == status]
        if level:
            out = [r for r in out if r["level"] == level]
        return out[:limit]

    def update_report(self, rid, fields):
        if rid in self.reports:
            self.reports[rid].update(fields)

    def list_doet_reports(self, limit=200):
        """Hồ sơ vượt cấp (scope DOET) — metadata + wrapped_key cho Thanh tra Sở."""
        rows = [
            r for r in self.reports.values()
            if (r.get("recipient_scope") or "SCHOOL") == "DOET"
        ]
        rows.sort(key=lambda r: r.get("created_at") or "", reverse=True)
        return rows[:limit]

    def read_evidence_png(self, storage_path):
        return self.uploads.get(storage_path)

    def list_sla_breached(self, now=None):
        """Phiếu quá SLA chưa resolved/false_alarm, chưa escalated (ISO string so được)."""
        now = now or datetime.utcnow().isoformat()
        out = []
        for r in self.reports.values():
            due = r.get("sla_due_at")
            if not due or r.get("sla_escalated"):
                continue
            if (r.get("status") or "").lower() in ("resolved", "false_alarm"):
                continue
            if str(due) < str(now):
                out.append(r)
        return out

    def supervisor_stats(self):
        """Tổng hợp LIÊN TRƯỜNG metadata-only — Sở GD&ĐT giám sát nhiều trường."""
        now = datetime.utcnow().isoformat()
        school_names = {s["id"]: s["name"] for s in self.schools.values()}
        by_level = {str(i): 0 for i in range(1, 5)}
        by_status = {}
        per_school = {}
        breached = 0
        for r in self.reports.values():
            lvl = str(r.get("level") or 1)
            by_level[lvl] = by_level.get(lvl, 0) + 1
            st = r.get("status") or "pending"
            by_status[st] = by_status.get(st, 0) + 1
            entry = per_school.setdefault(r["school_id"], {
                "school_id": r["school_id"],
                "name": school_names.get(r["school_id"], "—"),
                "total": 0,
                "by_level": {str(i): 0 for i in range(1, 5)},
                "sla_escalated": 0,
                "sla_overdue": 0,
            })
            entry["total"] += 1
            entry["by_level"][lvl] = entry["by_level"].get(lvl, 0) + 1
            overdue = (
                r.get("sla_due_at")
                and str(r["sla_due_at"]) < str(now)
                and (r.get("status") or "").lower() not in ("resolved", "false_alarm")
            )
            if r.get("sla_escalated"):
                entry["sla_escalated"] += 1
            if overdue:
                entry["sla_overdue"] += 1
            if r.get("sla_escalated") or overdue:
                breached += 1
        return {
            "total": len(self.reports),
            "by_level": by_level,
            "by_status": by_status,
            "sla_breached": breached,
            "schools": list(per_school.values()),
        }

    # posts (cổng học tập) — chữ ký khớp DatabaseService.
    # LƯU Ý CỐ Ý: role nhận vào KHÔNG được normalize ở đây — endpoint (app.main)
    # phải .upper() trước khi truyền. Test role lowercase trong seed bắt lỗi quên normalize.
    def create_post(self, fields):
        post = {**fields}
        post.setdefault("id", f"PST-{len(self.posts) + 1:04d}")
        if not post.get("created_at"):
            post["created_at"] = datetime.utcnow().isoformat()
        post.setdefault("updated_at", post["created_at"])
        self.posts[post["id"]] = post
        return post

    def get_post(self, post_id):
        return self.posts.get(post_id)

    def list_posts(self, school_id, viewer_class=None, viewer_role="STUDENT",
                   post_type=None, target_class=None, limit=200):
        role = viewer_role  # so khớp CHÍNH XÁC — endpoint phải .upper() trước
        out = [p for p in self.posts.values() if p["school_id"] == school_id]
        if role == "STUDENT":
            out = [p for p in out if p["target_class"] in ("ALL", viewer_class)]
        elif role == "PHU_HUYNH":
            out = [p for p in out
                   if p["post_type"] == "THONG_BAO"
                   and p["target_class"] in ("ALL", viewer_class)]
        if post_type:
            out = [p for p in out if p["post_type"] == post_type.upper()]
        if target_class:
            out = [p for p in out if p["target_class"] == target_class]
        out.sort(key=lambda p: p.get("created_at") or "", reverse=True)
        return out[:limit]

    def update_post(self, post_id, fields):
        if post_id in self.posts:
            self.posts[post_id].update(fields)
            return self.posts[post_id]
        return None

    def delete_post(self, post_id):
        return self.posts.pop(post_id, None) is not None

    # dispatch / notification / audit
    def create_dispatch(self, report_id, level, target_roles):
        self.dispatches.append({
            "report_id": report_id, "level": level, "target_roles": target_roles,
        })

    def list_dispatches_for_report(self, report_id):
        return [d for d in self.dispatches if d["report_id"] == report_id]

    def create_notification(self, user_id, report_id, type_, title, content):
        self.notifications.append({
            "id": f"n{len(self.notifications)}", "user_id": user_id,
            "report_id": report_id, "type": type_, "title": title,
            "content": content, "is_read": False,
        })

    def list_notifications(self, user_id):
        return [n for n in self.notifications if n["user_id"] == user_id]

    def mark_notification_read(self, notification_id, user_id):
        for n in self.notifications:
            if n["id"] == notification_id and n["user_id"] == user_id:
                n["is_read"] = True

    def audit(self, action, user_id=None, report_id=None, detail=None, ip=None):
        self.audits.append({"action": action, "user_id": user_id,
                            "report_id": report_id, "detail": detail})

    def create_audit_log(self, fields):
        row = {**fields, "id": f"aud{len(self.audits)}"}
        self.audits.append(row)
        return row

    def get_audit_logs(self, school_id=None, limit=50):
        rows = list(self.audits)
        if school_id:
            rows = [a for a in rows if a.get("school_id") == school_id]
        return rows[:limit]

    # feedback
    def create_feedback(self, report_id, user_id, is_correct,
                        suggested_level=None, comment=None, sample_text=None):
        row = {
            "id": f"fb{len(self.feedback)}", "report_id": report_id,
            "user_id": user_id, "is_correct": is_correct,
            "suggested_level": suggested_level, "comment": comment,
            "sample_text": sample_text,
        }
        self.feedback.append(row)
        return row

    # storage
    def upload_evidence_png(self, storage_path, png_bytes):
        self.uploads[storage_path] = png_bytes

    def create_signed_url(self, storage_path, expires_in=600):
        return f"https://fake-supabase.test/storage/v1/object/sign/evidence-images/{storage_path}?token=x"


def seed_fake_db() -> FakeDB:
    db = FakeDB()
    db.schools[SCHOOL_SLUG] = {
        "id": "school-1",
        "slug": SCHOOL_SLUG,
        "name": "THPT Test",
        "key_version": 1,
        "kdf_salt": base64.b64encode(b"0123456789abcdef").decode(),
        "secret_challenge_hash": hash_password(KNOWN_CHALLENGE),
        "is_active": True,
    }
    for i, role in enumerate(["gvcn", "psychologist", "principal", "admin"]):
        db.users[f"{role}@test.vn"] = {
            "id": f"user-{role}",
            "school_id": "school-1",
            "email": f"{role}@test.vn",
            "password_hash": hash_password("matkhau-dung"),
            "full_name": role.upper(),
            "role": role,
            "is_active": True,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
    db.users["gvcn@test.vn"]["assigned_class"] = "11A3"
    # Tổ Tư vấn Tâm lý (vai chuẩn TTL) — nhận điều phối Cấp 2/3
    db.users["ttl@test.vn"] = {
        "id": "user-ttl", "school_id": "school-1", "email": "ttl@test.vn",
        "password_hash": hash_password("matkhau-dung"),
        "full_name": "TTL TEST", "role": "TTL", "assigned_class": "ALL",
        "is_active": True,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    # Tài khoản dùng cho test posts (cổng học tập)
    db.users["bgh@test.vn"] = {
        "id": "user-bgh", "school_id": "school-1", "email": "bgh@test.vn",
        "password_hash": hash_password("matkhau-dung"), "full_name": "BGH TEST",
        "role": "BGH", "assigned_class": "ALL", "is_active": True,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    db.users["gv@test.vn"] = {
        "id": "user-gv", "school_id": "school-1", "email": "gv@test.vn",
        "password_hash": hash_password("matkhau-dung"), "full_name": "GV TEST",
        "role": "GV", "assigned_class": "ALL", "is_active": True,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    # role lowercase CỐ Ý — endpoint phải .upper() để visibility/403 chạy đúng
    db.users["hs@test.vn"] = {
        "id": "user-hs", "school_id": "school-1", "email": "hs@test.vn",
        "password_hash": hash_password("matkhau-dung"), "full_name": "HS TEST",
        "role": "student", "assigned_class": "11A3", "username": "hs11a3",
        "is_active": True,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    # Thanh tra Sở GD&ĐT — kênh vượt cấp (ngoài trường, get_users_by_role_all bắt)
    db.users["sogddt@test.vn"] = {
        "id": "user-sogddt", "school_id": "school-1", "email": "sogddt@test.vn",
        "password_hash": hash_password("matkhau-dung"), "full_name": "SO GD&DT TEST",
        "role": "SO_GDDT", "assigned_class": "ALL", "is_active": True,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    return db


@pytest.fixture()
def fake_db(monkeypatch):
    db = seed_fake_db()
    for module in (
        "app.main",
        "app.services.dispatcher",
        "app.services.auth_service",
    ):
        monkeypatch.setattr(f"{module}.db_service", db)
    return db


@pytest.fixture(autouse=True)
def _reset_rate_limiters():
    """Limiter và trust_manager là state toàn cục — reset mỗi test để không nhiễm chéo."""
    from app.services.ratelimit import (
        challenge_limiter, daily_limiter, submit_limiter, track_limiter, verify_limiter,
    )
    from app.services.trust import trust_manager
    submit_limiter.reset()
    daily_limiter.reset()
    challenge_limiter.reset()
    verify_limiter.reset()
    track_limiter.reset()
    trust_manager.reset()
    yield
    submit_limiter.reset()
    daily_limiter.reset()
    challenge_limiter.reset()
    verify_limiter.reset()
    track_limiter.reset()
    trust_manager.reset()


@pytest.fixture()
def client(fake_db):
    from app.main import app
    with TestClient(app) as c:
        yield c


def make_png_bytes(width=80, height=60, seed=7) -> bytes:
    """PNG RGB 8-bit tối giản, pixel nhiễu (đủ để nhúng LSB sau này)."""
    def chunk(tag: bytes, data: bytes) -> bytes:
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    rng = random.Random(seed)
    raw = bytearray()
    for _ in range(height):
        raw.append(0)  # filter none
        for _ in range(width):
            raw += bytes((rng.randrange(256), rng.randrange(256), rng.randrange(256)))
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(bytes(raw)))
        + chunk(b"IEND", b"")
    )


def stego_payload(png_bytes: bytes, sha256_hex: str) -> dict:
    """Body /reports/submit đúng hợp đồng ZK."""
    return {
        "school_slug": SCHOOL_SLUG,
        "stego_image": "data:image/png;base64," + base64.b64encode(png_bytes).decode(),
        "image_sha256": sha256_hex,
        "challenge": KNOWN_CHALLENGE,
        "pre_level": 4,
        "evidence_count": 2,
        "client_meta": {"capacity_bytes": 404992, "payload_bytes": 1234},
    }


def login_token(client: TestClient, email="principal@test.vn", password="matkhau-dung") -> str:
    res = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200, res.text
    return res.json()["token"]["access_token"]
