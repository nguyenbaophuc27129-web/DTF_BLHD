# -*- coding: utf-8 -*-
"""
Deploy STEG-SHIELD API lên Hugging Face Space (miễn phí cpu-basic, không cần thẻ).

Cách dùng (chạy từ thư mục backend/):
    python deploy_hf/deploy_hf.py --token-file <đường_dẫn_file_chứa_token> \
        [--repo <user_hf>/<ten_space>] [--frontend-url <link web.app>]

An toàn bí mật:
- Token HF đọc từ FILE (argv), KHÔNG in ra màn hình, KHÔNG lưu vào repo.
- SECRET_KEY / ENCRYPTION_KEY sinh ngẫu nhiên rồi đẩy thẳng vào Space Secrets
  qua API — không in giá trị, không ghi đĩa.
"""
import argparse
import base64
import os
import secrets as pysecrets
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
BACKEND = HERE.parent


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--token-file", required=True, help="File chứa HF token (write)")
    ap.add_argument("--repo", default=None, help="user_hf/ten_space (mặc định: <user>/steg-shield-api)")
    ap.add_argument("--frontend-url", default=None, help="URL frontend (web.app) để set secret FRONTEND_URL")
    args = ap.parse_args()

    token = Path(args.token_file).read_text(encoding="utf-8").strip()
    if not token:
        print("LOI: file token rong")
        return 1

    try:
        from huggingface_hub import HfApi
    except ImportError:
        print("LOI: thieu huggingface_hub — chay: pip install huggingface_hub")
        return 1

    api = HfApi(token=token)
    me = api.whoami()
    username = me.get("name") or me.get("fullname") or ""
    print(f"Da dang nhap HF voi tai khoan: {username}")

    repo_id = args.repo or f"{username}/steg-shield-api"

    # ---- Đóng gói staging (nằm ngoài repo, không dính git) ----
    stage = Path(tempfile.mkdtemp(prefix="stegshield_hf_"))
    shutil.copytree(BACKEND / "app", stage / "app",
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    for fname in ("Dockerfile", "requirements.txt", "README.md"):
        shutil.copy2(HERE / fname, stage / fname)
    print(f"Staging: {stage} (app/ + Dockerfile + requirements.txt + README.md)")

    # ---- Tạo Space + upload ----
    api.create_repo(repo_id=repo_id, repo_type="space", space_sdk="docker",
                    private=False, exist_ok=True)
    api.upload_folder(
        folder_path=str(stage),
        repo_id=repo_id,
        repo_type="space",
        commit_message="steg-shield api: backend cho demo giam khao",
    )
    print(f"Upload xong → https://huggingface.co/spaces/{repo_id}")

    # ---- Secrets (sinh + đẩy thẳng, không in giá trị) ----
    def set_secret(key: str, value: str) -> None:
        try:
            api.add_space_secret(repo_id=repo_id, key=key, value=value)
            print(f"  Secret da dat: {key}")
        except Exception as e:  # bản hub cũ không có add_space_secret
            print(f"  CANH BAO: khong set duoc {key} qua API ({type(e).__name__}) "
                  f"→ them thu cong trong Settings > Variables and secrets")

    set_secret("SECRET_KEY", pysecrets.token_hex(32))
    set_secret("ENCRYPTION_KEY", base64.b64encode(os.urandom(32)).decode())
    if args.frontend_url:
        set_secret("FRONTEND_URL", args.frontend_url)

    # URL runtime: tên space chuẩn hoá ( '.' '_' '-' → '-', chữ thường )
    owner, name = repo_id.split("/", 1)
    slug = f"{owner}-{name}".lower().replace(".", "-").replace("_", "-")
    print(f"Runtime API (sau khi build xong ~15-25 phut): https://{slug}.hf.space")
    print("Smoke: mo  <runtime>/  → JSON status healthy")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
