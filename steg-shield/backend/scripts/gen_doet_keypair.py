"""
Sinh cặp khóa RSA-2048 cho KÊNH VƯỢT CẤP Sở GD&ĐT (hybrid RSA-OAEP).

- Khóa CÔNG KHAI  → app/keys/doet_public.pem  (commit lên git — server Render
  đọc được qua các lần reset SQLite; key phải ổn định lâu dài)
- Khóa RIÊNG      → demo-kit/doet_private.pem (KHÔNG commit — chỉ máy Thanh tra
  Sở giữ; nằm NGOÀI rootDir Render `backend/` nên không bao giờ ship cloud)

Cách dùng:
    python scripts/gen_doet_keypair.py
    python scripts/gen_doet_keypair.py --public-out app/keys/doet_public.pem \
                                       --private-out ../demo-kit/doet_private.pem
"""
import argparse
import os
import sys

sys.path.insert(0, __file__.rsplit("\\scripts", 1)[0].rsplit("/scripts", 1)[0])

from cryptography.hazmat.primitives import serialization  # noqa: E402
from cryptography.hazmat.primitives.asymmetric import rsa  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Sinh cặp khóa RSA cho kênh vượt cấp Sở GD&ĐT")
    parser.add_argument("--public-out", default="app/keys/doet_public.pem",
                        help="Đường dẫn khóa công khai (SPKI PEM)")
    parser.add_argument("--private-out", default="../demo-kit/doet_private.pem",
                        help="Đường dẫn khóa riêng (PKCS8 PEM) — KHÔNG commit")
    args = parser.parse_args()

    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)

    public_pem = key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    private_pem = key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )

    os.makedirs(os.path.dirname(os.path.abspath(args.public_out)), exist_ok=True)
    os.makedirs(os.path.dirname(os.path.abspath(args.private_out)), exist_ok=True)
    with open(args.public_out, "wb") as f:
        f.write(public_pem)
    with open(args.private_out, "wb") as f:
        f.write(private_pem)

    print("ĐÃ SINH CẶP KHÓA RSA-2048 (kênh vượt cấp Sở GD&ĐT):")
    print(f"  PUBLIC  → {os.path.abspath(args.public_out)}  (commit lên git)")
    print(f"  PRIVATE → {os.path.abspath(args.private_out)}")
    print()
    print("!! CẢNH BÁO: KHÓA RIÊNG KHÔNG ĐƯỢC COMMIT / KHÔNG SHIP LÊN CLOUD !!")
    print("!! Ai giữ khóa riêng này đọc được TOÀN BỘ hồ sơ vượt cấp.        !!")


if __name__ == "__main__":
    main()
