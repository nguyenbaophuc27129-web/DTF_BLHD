"""
STEG-SHIELD Database Accessor
Lớp truy cập Supabase: bảng (PostgREST) + Storage (ảnh bằng chứng).

Toàn bộ truy cập dùng service-role key → bỏ qua RLS.
Key này CHỈ tồn tại phía backend, không bao giờ gửi cho frontend.

Zero-knowledge: bảng `reports` chỉ chứa ảnh stego + hash + metadata,
không có plaintext.
"""
from typing import Any, Dict, List, Optional

import httpx
from supabase import Client, create_client

from app.core.config import settings


class DatabaseService:
    EVIDENCE_BUCKET = "evidence-images"

    def __init__(self):
        self._client: Optional[Client] = None

    @property
    def client(self) -> Client:
        if self._client is None:
            if not settings.SUPABASE_URL or not settings.SUPABASE_KEY:
                raise RuntimeError(
                    "SUPABASE_URL / SUPABASE_KEY chưa cấu hình trong .env"
                )
            self._client = create_client(
                settings.SUPABASE_URL, settings.SUPABASE_KEY
            )
        return self._client

    # ===================== SCHOOLS =====================

    def get_school_by_slug(self, slug: str) -> Optional[Dict[str, Any]]:
        res = (
            self.client.table("schools")
            .select("*")
            .eq("slug", slug)
            .limit(1)
            .execute()
        )
        return res.data[0] if res.data else None

    def get_school_name(self, school_id: str) -> Optional[str]:
        res = (
            self.client.table("schools")
            .select("name")
            .eq("id", school_id)
            .limit(1)
            .execute()
        )
        return res.data[0]["name"] if res.data else None

    # ===================== USERS =====================

    def get_user(self, user_id: str) -> Optional[Dict[str, Any]]:
        res = (
            self.client.table("users")
            .select("*")
            .eq("id", user_id)
            .limit(1)
            .execute()
        )
        return res.data[0] if res.data else None

    def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        res = (
            self.client.table("users")
            .select("*")
            .eq("email", email.lower())
            .limit(1)
            .execute()
        )
        return res.data[0] if res.data else None

    def get_users_by_roles(
        self, school_id: str, roles: List[str]
    ) -> List[Dict[str, Any]]:
        res = (
            self.client.table("users")
            .select("*")
            .eq("school_id", school_id)
            .in_("role", roles)
            .eq("is_active", True)
            .execute()
        )
        return res.data or []

    # ===================== REPORTS =====================

    def create_report(self, fields: Dict[str, Any]) -> Dict[str, Any]:
        res = self.client.table("reports").insert(fields).execute()
        return res.data[0]

    def get_report(self, report_id: str) -> Optional[Dict[str, Any]]:
        res = (
            self.client.table("reports")
            .select("*")
            .eq("id", report_id)
            .limit(1)
            .execute()
        )
        return res.data[0] if res.data else None

    def get_report_by_sha256(self, sha256_hex: str) -> Optional[Dict[str, Any]]:
        """Tra báo cáo theo SHA-256 của ảnh — cho trang /verify công khai
        (chứng minh tồn tại mà không lộ nội dung: server vốn không có plaintext)."""
        res = (
            self.client.table("reports")
            .select("*")
            .eq("image_sha256", sha256_hex.lower())
            .limit(1)
            .execute()
        )
        return res.data[0] if res.data else None

    def list_reports(
        self,
        school_id: str,
        status: Optional[str] = None,
        level: Optional[int] = None,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        q = (
            self.client.table("reports")
            .select("*")
            .eq("school_id", school_id)
            .order("created_at", desc=True)
            .limit(limit)
        )
        if status:
            q = q.eq("status", status)
        if level:
            q = q.eq("level", level)
        res = q.execute()
        return res.data or []

    def update_report(self, report_id: str, fields: Dict[str, Any]) -> None:
        self.client.table("reports").update(fields).eq("id", report_id).execute()

    # ===================== DISPATCHES =====================

    def create_dispatch(
        self, report_id: str, level: int, target_roles: List[str]
    ) -> None:
        self.client.table("dispatches").insert(
            {
                "report_id": report_id,
                "level": level,
                "target_roles": target_roles,
            }
        ).execute()

    def list_dispatches_for_report(self, report_id: str) -> List[Dict[str, Any]]:
        res = (
            self.client.table("dispatches")
            .select("*")
            .eq("report_id", report_id)
            .order("created_at", desc=False)
            .execute()
        )
        return res.data or []

    # ===================== NOTIFICATIONS =====================

    def create_notification(
        self,
        user_id: str,
        report_id: Optional[str],
        type_: str,
        title: str,
        content: str,
    ) -> None:
        self.client.table("notifications").insert(
            {
                "user_id": user_id,
                "report_id": report_id,
                "type": type_,
                "title": title,
                "content": content,
            }
        ).execute()

    def list_notifications(self, user_id: str) -> List[Dict[str, Any]]:
        res = (
            self.client.table("notifications")
            .select("*")
            .eq("user_id", user_id)
            .order("created_at", desc=True)
            .limit(100)
            .execute()
        )
        return res.data or []

    def mark_notification_read(self, notification_id: str, user_id: str) -> None:
        self.client.table("notifications").update({"is_read": True}).eq(
            "id", notification_id
        ).eq("user_id", user_id).execute()

    # ===================== FEEDBACK (retrain loop) =====================

    def create_feedback(
        self,
        report_id: str,
        user_id: str,
        is_correct: bool,
        suggested_level: Optional[int] = None,
        comment: Optional[str] = None,
        sample_text: Optional[str] = None,
    ) -> Dict[str, Any]:
        res = self.client.table("feedback").insert(
            {
                "report_id": report_id,
                "user_id": user_id,
                "is_correct": is_correct,
                "suggested_level": suggested_level,
                "comment": comment,
                "sample_text": sample_text,
            }
        ).execute()
        return res.data[0]

    def list_feedback_for_export(self, limit: int = 5000) -> List[Dict[str, Any]]:
        """Toàn bộ feedback kèm cấp độ AI của báo cáo — cho script xuất CSV."""
        res = (
            self.client.table("feedback")
            .select("is_correct, suggested_level, sample_text, created_at, reports(level)")
            .order("created_at", desc=False)
            .limit(limit)
            .execute()
        )
        return res.data or []

    # ===================== AUDIT LOGS =====================

    def audit(
        self,
        action: str,
        user_id: Optional[str] = None,
        report_id: Optional[str] = None,
        detail: Optional[Dict[str, Any]] = None,
        ip: Optional[str] = None,
    ) -> None:
        try:
            self.client.table("audit_logs").insert(
                {
                    "user_id": user_id,
                    "report_id": report_id,
                    "action": action,
                    "detail": detail or {},
                    "ip": ip,
                }
            ).execute()
        except Exception as e:  # audit không được làm rơi request
            print(f"[audit] Ghi log thất bại: {e}")

    # ===================== STORAGE =====================

    def upload_evidence_png(self, storage_path: str, png_bytes: bytes) -> None:
        """Upload ảnh stego lên bucket riêng tư qua Storage REST API."""
        url = f"{settings.SUPABASE_URL}/storage/v1/object/{self.EVIDENCE_BUCKET}/{storage_path}"
        resp = httpx.post(
            url,
            headers={
                "Authorization": f"Bearer {settings.SUPABASE_KEY}",
                "Content-Type": "image/png",
                "x-upsert": "true",
            },
            content=png_bytes,
            timeout=60,
        )
        if resp.status_code not in (200, 201):
            raise RuntimeError(f"Upload storage thất bại: {resp.status_code} {resp.text}")

    def create_signed_url(self, storage_path: str, expires_in: int = 600) -> str:
        """Tạo signed URL (mặc định 10 phút) cho ảnh trong bucket riêng tư."""
        url = (
            f"{settings.SUPABASE_URL}/storage/v1/object/sign/"
            f"{self.EVIDENCE_BUCKET}/{storage_path}"
        )
        resp = httpx.post(
            url,
            headers={"Authorization": f"Bearer {settings.SUPABASE_KEY}"},
            json={"expiresIn": expires_in},
            timeout=30,
        )
        if resp.status_code != 200:
            raise RuntimeError(f"Tạo signed URL thất bại: {resp.status_code} {resp.text}")
        signed = resp.json().get("signedURL") or resp.json().get("signedUrl")
        return f"{settings.SUPABASE_URL}/storage/v1{signed}"


# Singleton
db_service = DatabaseService()
