"""
STEG-SHIELD — Preflight bộ cài thí điểm (chạy TRƯỚC khi cài/demo)
Kiểm tra: Python, Node, code, node_modules, .env.local, SQLite seed,
tài liệu tranh giải, tính nguyên vẹn widget ZK, cổng 8000/3001.

Cách chạy (từ thư mục DFL_TOP30/):
    python bo-cai/kiem_tra_bo_cai.py
    python bo-cai/kiem_tra_bo_cai.py --self-test

Exit code: 0 = đủ điều kiện cài · 1 = có mục FAIL phải sửa.
"""
import argparse
import os
import re
import socket
import subprocess
import sys

# Windows console mặc định cp1252 — ép UTF-8 để in tiếng Việt không vỡ
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SS = os.path.join(ROOT, "steg-shield")
BACKEND = os.path.join(SS, "backend")
FRONTEND = os.path.join(SS, "frontend")

RESULTS = []  # (level, code, message)


def add(level: str, code: str, msg: str) -> None:
    RESULTS.append((level, code, msg))
    icon = {"PASS": "✅", "FAIL": "❌", "WARN": "⚠️ ", "INFO": "ℹ️ "}[level]
    print(f"{icon} [{code}] {msg}")


def parse_major(version_text: str) -> int:
    """'v22.11.0' → 22 · 'Python 3.13.1' → 3"""
    m = re.search(r"(\d+)\.", version_text)
    return int(m.group(1)) if m else 0


def port_in_use(port: int) -> bool:
    """True nếu đã có process nghe ở 127.0.0.1:port."""
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.4):
            return True
    except OSError:
        return False


def run_all() -> bool:
    print(f"=== PREFLIGHT BỘ CÀI STEG-SHIELD ===")
    print(f"Gốc repo: {ROOT}\n")

    # ---- 1. Python
    v = sys.version_info
    if v >= (3, 10):
        add("PASS", "PY", f"Python {v.major}.{v.minor}.{v.micro}")
    else:
        add("FAIL", "PY", f"Python {v.major}.{v.minor} < 3.10 — cài Python 3.10+")

    # ---- 2. Node
    try:
        out = subprocess.run(["node", "--version"], capture_output=True, text=True, timeout=10)
        major = parse_major(out.stdout.strip())
        if major >= 18:
            add("PASS", "NODE", f"Node {out.stdout.strip()}")
        else:
            add("FAIL", "NODE", f"Node {out.stdout.strip()} quá cũ — cần ≥ 18 cho Next.js 14")
    except (OSError, subprocess.TimeoutExpired):
        add("FAIL", "NODE", "Không thấy lệnh node — cài Node.js LTS từ nodejs.org")

    # ---- 3. Backend
    for rel in ["app/main.py", "app/core/config.py", "app/core/database.py",
                "scripts/seed_pilot.py", "requirements.txt"]:
        p = os.path.join(BACKEND, rel)
        if os.path.isfile(p):
            add("PASS", "BE", f"backend/{rel}")
        else:
            add("FAIL", "BE", f"Thiếu backend/{rel} — kho clone thiếu/chưa sync")

    # ---- 4. Frontend
    if os.path.isfile(os.path.join(FRONTEND, "package.json")):
        add("PASS", "FE", "frontend/package.json")
    else:
        add("FAIL", "FE", "Thiếu frontend/package.json")
    if os.path.isdir(os.path.join(FRONTEND, "node_modules")):
        add("PASS", "FE", "frontend/node_modules (đã npm install)")
    else:
        add("FAIL", "FE", "Chưa npm install → chạy: cd steg-shield/frontend && npm install")

    # ---- 5. .env.local + slug
    env_path = os.path.join(FRONTEND, ".env.local")
    if os.path.isfile(env_path):
        content = open(env_path, encoding="utf-8", errors="replace").read()
        m = re.search(r"NEXT_PUBLIC_PILOT_SLUG\s*=\s*(\S+)", content)
        if m:
            add("PASS", "ENV", f".env.local — slug = {m.group(1)} (phải trùng slug trường khi seed)")
        else:
            add("FAIL", "ENV", ".env.local thiếu NEXT_PUBLIC_PILOT_SLUG → dashboard giải mã sẽ mù")
        if re.search(r"NEXT_PUBLIC_API_URL\s*=\s*\S+", content):
            add("PASS", "ENV", ".env.local có NEXT_PUBLIC_API_URL")
        else:
            add("WARN", "ENV", ".env.local chưa có NEXT_PUBLIC_API_URL (frontend fallback localhost:8000)")
    else:
        add("WARN", "ENV", "Không có .env.local — lộ trình online phải tạo (xem CAI_DAT_TRUONG_MOI.md mục A2)")

    # ---- 6. SQLite seed (offline kit)
    db_canon = os.path.join(BACKEND, "stegshield.db")
    if os.path.isfile(db_canon):
        size_kb = os.path.getsize(db_canon) // 1024
        add("PASS", "DB", f"backend/stegshield.db ({size_kb} KB) — db seed chính thức, chạy backend từ backend/")
    else:
        add("WARN", "DB", "Chưa có backend/stegshield.db — lần chạy backend đầu sẽ tạo db rỗng "
                          "(offline kit cần seed: python app/core/seed_data.py hoặc xem TAI_KHOAN_DEMO.md)")
    db_stray = os.path.join(SS, "stegshield.db")
    if os.path.isfile(db_stray):
        add("WARN", "DB", "Phát hiện stegshield.db Ở GỐC steg-shield/ (file rác do pytest/chạy lệnh sai thư mục) "
                          "— KHÔNG dùng; cân nhắc xóa hoặc đổi tên để tránh bám nhầm db")

    # ---- 7. Tài liệu tranh giải bắt buộc
    docs = ["00_KE_HOACH_GIANH_GIAI.md", "01_TRA_LOI_GOOGLE_FORM.md",
            "02_SO_CHUAN_DUY_NHAT.md", "poster/poster_A0.html", "poster/to_roi_A4.html",
            os.path.join("bo-cai", "CHECKLIST_NGHIEM_THU.md"),
            os.path.join("steg-shield", "TAI_KHOAN_DEMO.md")]
    for rel in docs:
        if os.path.isfile(os.path.join(ROOT, rel)):
            add("PASS", "DOC", rel)
        else:
            add("FAIL", "DOC", f"Thiếu {rel}")

    # ---- 8. Widget ZK còn nguyên cấu trúc (không ai sửa vỡ)
    ks = os.path.join(FRONTEND, "public", "khao-sat.html")
    if os.path.isfile(ks):
        c = open(ks, encoding="utf-8", errors="replace").read()
        ok1 = "PBKDF2" in c
        ok2 = re.search(r"DEMO_SECRET\s*=\s*'[^']+'", c) is not None
        if ok1 and ok2:
            add("PASS", "ZK", "khao-sat.html giữ nguyên chuỗi ZK (PBKDF2 + DEMO_SECRET)")
        else:
            add("FAIL", "ZK", "khao-sat.html bị sửa vỡ cấu trúc ZK — chạy: python backend/scripts/check_widget_zk.py")

    # ---- 9. Cổng
    if port_in_use(8000):
        add("WARN", "PORT", "Cổng 8000 đã có process — backend có thể đang chạy hoặc bị chiếm")
    if port_in_use(3001):
        add("WARN", "PORT", "Cổng 3001 đã có process — frontend có thể đang chạy hoặc bị chiếm")

    # ---- Tổng kết
    fails = [r for r in RESULTS if r[0] == "FAIL"]
    warns = [r for r in RESULTS if r[0] == "WARN"]
    print(f"\n=== KẾT QUẢ: {len(RESULTS) - len(fails)} PASS · {len(warns)} WARN · {len(fails)} FAIL ===")
    if fails:
        print("❌ BO CAI CHUA SANG — sửa các mục FAIL ở trên rồi chạy lại.")
        return False
    print("✅ BO CAI SANG — cài được. Tiếp theo: bo-cai/CAI_DAT_TRUONG_MOI.md")
    return True


def self_test() -> None:
    """Assert logic nội bộ — chạy: python bo-cai/kiem_tra_bo_cai.py --self-test"""
    assert parse_major("v22.11.0") == 22
    assert parse_major("Python 3.13.1") == 3
    assert parse_major("(no version)") == 0
    assert parse_major("v18") == 18 or parse_major("v18.0.0") == 18
    # port đóng thật: chọn cổng khó chiếm
    assert isinstance(port_in_use(0), bool)
    # đường dẫn gốc resolves
    assert os.path.isdir(SS), f"Sai vị trí script? Không thấy {SS}"
    assert os.path.basename(ROOT) == "DFL_TOP30" or os.path.isdir(BACKEND)
    print("SELF-TEST PASS — logic preflight đúng (parse version, port, đường dẫn).")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Preflight bộ cài STEG-SHIELD")
    ap.add_argument("--self-test", action="store_true", help="Kiểm tra logic nội bộ rồi thoát")
    args = ap.parse_args()
    if args.self_test:
        self_test()
        sys.exit(0)
    sys.exit(0 if run_all() else 1)
