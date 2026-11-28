"""
STEG-SHIELD — Seed dữ liệu pilot
Tạo 1 trường + 4 user (gvcn, psychologist, principal, admin).

Cách chạy (từ thư mục backend/):
    python scripts/seed_pilot.py \
        --slug dvt-pilot \
        --name "THPT Dương Văn Dì (Pilot)" \
        --secret-code "MA-BAO-MAT-2026" \
        --domain duongvanthi.edu.vn

Script in ra mật khẩu ngẫu nhiên của 4 user — LƯU NGAY, chỉ hiện 1 lần.

Zero-knowledge: server chỉ lưu bcrypt( SHA-256(PBKDF2(mã, salt)) ),
không bao giờ lưu mã bảo mật thô.
"""
import argparse
import base64
import hashlib
import os
import secrets
import sys

# Cho phép chạy trực tiếp: python scripts/seed_pilot.py
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.config import settings  # noqa: E402
from app.core.database import db_service  # noqa: E402
from app.services.auth_service import hash_password  # noqa: E402

PBKDF2_ITERATIONS = settings.KDF_ITERATIONS  # phải khớp frontend/lib/crypto.ts
ROLES = ["gvcn", "psychologist", "principal", "admin"]


def compute_challenge(secret_code: str, salt_b64: str) -> str:
    """Challenge = SHA-256 hex của AES key (PBKDF2) — khớp frontend crypto.ts."""
    salt = base64.b64decode(salt_b64)
    key = hashlib.pbkdf2_hmac(
        "sha256", secret_code.encode("utf-8"), salt, PBKDF2_ITERATIONS, dklen=32
    )
    return hashlib.sha256(key).hexdigest()


def main():
    parser = argparse.ArgumentParser(description="Seed pilot STEG-SHIELD")
    parser.add_argument("--slug", default="dvt-pilot")
    parser.add_argument("--name", default="THPT Dương Văn Dì (Pilot)")
    parser.add_argument("--secret-code", required=True,
                        help="Mã bảo mật trường (học sinh + giáo viên nhập)")
    parser.add_argument("--domain", default="pilot.stegshield.vn",
                        help="Domain để sinh email user")
    args = parser.parse_args()

    if not (settings.SUPABASE_URL and settings.SUPABASE_KEY):
        print("❌ SUPABASE_URL / SUPABASE_KEY chưa cấu hình (.env)")
        sys.exit(1)

    if db_service.get_school_by_slug(args.slug):
        print(f"❌ Trường slug='{args.slug}' đã tồn tại. Dùng slug khác hoặc đổi trên Supabase.")
        sys.exit(1)

    kdf_salt = base64.b64encode(os.urandom(16)).decode()
    challenge = compute_challenge(args.secret_code, kdf_salt)

    school = db_service.client.table("schools").insert({
        "slug": args.slug,
        "name": args.name,
        "key_version": 1,
        "kdf_salt": kdf_salt,
        "secret_challenge_hash": hash_password(challenge),
    }).execute().data[0]
    print(f"✅ Đã tạo trường: {args.name} (id={school['id']})")
    print(f"   kdf_salt (công khai): {kdf_salt}")

    print("\n=== TÀI KHOẢN (LƯU NGAY — chỉ hiện 1 lần) ===")
    for role in ROLES:
        password = secrets.token_urlsafe(9)
        email = f"{role}@{args.domain}"
        user = db_service.client.table("users").insert({
            "school_id": school["id"],
            "email": email,
            "password_hash": hash_password(password),
            "full_name": {
                "gvcn": "GVCN (Pilot)",
                "psychologist": "Tổ tư vấn tâm lý (Pilot)",
                "principal": "Ban giám hiệu (Pilot)",
                "admin": "Quản trị hệ thống (Pilot)",
            }[role],
            "role": role,
        }).execute().data[0]
        print(f"  {role:<13} {email:<40} mật khẩu: {password}")

    print(f"\n🔐 Mã bảo mật trường (phổ biến cho học sinh + GV): {args.secret_code}")
    print("   (server chỉ giữ bcrypt của challenge — không ai đọc lại được)")


if __name__ == "__main__":
    main()
