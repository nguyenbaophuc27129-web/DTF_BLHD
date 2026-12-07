"""
Kiểm định đầu-cuối LUỒNG GIẢI MÃ CỦA DASHBOARD GIÁO VIÊN (giao-vien.html).

Mô phỏng ĐÚNG từng bước dashboard làm sau khi sửa (chạy bằng Python):
  1. Học sinh gửi báo cáo widget (AES-256-GCM + SGSH + LSB) — như check_widget_zk.py
  2. POST /api/auth/login BGH                              → JWT
  3. GET  /api/reports (Bearer)                            → danh sách, KHÔNG plaintext
  4. POST /api/reports/{id}/decrypt-request (BGH@2026)     → 200 + image_url + audit log
  5. POST decrypt-request SAI mật khẩu cấp 2               → 403
  6. POST decrypt-request bằng GVCN (sai vai trò)          → 403
  7. GET  ảnh stego → trích LSB container SGSH → AES-256-GCM giải mã → khớp payload
  8. Quét TOÀN BỘ response server: không có câu khai báo gốc ở bất kỳ đâu

Chạy:  python scripts/check_teacher_decode.py
"""
import base64
import hashlib
import json
import random
import struct
import sys
import zlib

sys.path.insert(0, __file__.rsplit("\\scripts", 1)[0].rsplit("/scripts", 1)[0])

from cryptography.hazmat.primitives.ciphers.aead import AESGCM  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

SLUG = "thpt-duong-van-thi"
SECRET = "MA-BAO-MAT-2026"          # mã bảo mật trường (khóa ZK phía học sinh/BGH)
SECRET_MESSAGE = "Bị đè lái môn Toán bởi một nhóm bạn, mong cô kiểm tra giờ ra chơi."
BGH_EMAIL = "bgh@duongvanthi.edu.vn"
BGH_PASSWORD = "Bgh@2026"
BGH_PASS2 = "BGH@2026"
GVCN_EMAIL = "gv10a1@duongvanthi.edu.vn"
GVCN_PASSWORD = "Gvcn@2026"
W, H = 640, 480
ok = True


def step(name: str, passed: bool, detail: str = "") -> None:
    global ok
    ok = ok and passed
    print(f"{'PASS' if passed else 'FAIL'}  {name}" + (f" — {detail}" if detail else ""))


# ===== PNG writer + LSB — sao y lib/stego.ts (như check_widget_zk.py) =====
def png_bytes(px: bytes, w: int, h: int) -> bytes:
    def chunk(tag: bytes, data: bytes) -> bytes:
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    raw = b"".join(b"\x00" + px[y * w * 4 : (y + 1) * w * 4] for y in range(h))
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(raw, 9))
        + chunk(b"IEND", b"")
    )


def embed(px: bytearray, data: bytes) -> None:
    total = len(data) * 8
    bit = 0
    i = 0
    while i < len(px) and bit < total:
        for c in range(3):
            if bit >= total:
                break
            px[i + c] = (px[i + c] & 0xFE) | ((data[bit >> 3] >> (7 - (bit & 7))) & 1)
            bit += 1
        i += 4


def extract(px: bytes, count: int) -> bytes:
    out = bytearray(count)
    total = count * 8
    bit = 0
    i = 0
    while i < len(px) and bit < total:
        for c in range(3):
            if bit >= total:
                break
            out[bit >> 3] |= (px[i + c] & 1) << (7 - (bit & 7))
            bit += 1
        i += 4
    return bytes(out)


def png_pixels(data: bytes) -> bytes:
    pos, idat = 8, b""
    while pos < len(data):
        ln = struct.unpack(">I", data[pos : pos + 4])[0]
        tag = data[pos + 4 : pos + 8]
        if tag == b"IDAT":
            idat += data[pos + 8 : pos + 8 + ln]
        pos += 12 + ln
    raw = zlib.decompress(idat)
    stride = W * 4
    return b"".join(raw[y * (stride + 1) + 1 : (y + 1) * (stride + 1)] for y in range(H))


def main() -> None:
    from app.main import app

    c = TestClient(app)
    responses_no_leak = {}  # tên bước → text response, quét rò rỉ ở bước cuối

    # ===== 1. Học sinh gửi báo cáo widget (giống hệt khao-sat.html) =====
    r = c.get(f"/api/v1/schools/{SLUG}/public")
    salt = base64.b64decode(r.json()["kdf_salt"])
    key = hashlib.pbkdf2_hmac("sha256", SECRET.encode(), salt, 150_000, dklen=32)
    challenge = hashlib.sha256(key).hexdigest()

    payload = {
        "v": 2,
        "messages": [SECRET_MESSAGE],
        "images": [],
        "description": "Đối tượng: OTHERS; Địa điểm: Trong lớp; Mức HS tự chấm: 3; Khẩn cấp: không; Người nhận: both",
        "submitted_at": "2026-11-17T08:30:00.000Z",
        "pre_triage": {"level": 3, "confidence": 0.7, "keywords": ["đè lái"]},
    }
    iv = bytes(range(12))
    cipher = iv + AESGCM(key).encrypt(iv, json.dumps(payload, ensure_ascii=False).encode(), None)
    container = b"SGSH" + struct.pack(">I", len(cipher)) + cipher

    random.seed(2026)
    px = bytearray(bytes(random.randrange(256) for _ in range(W * H * 4)))
    embed(px, container)
    png = png_bytes(bytes(px), W, H)
    sha = hashlib.sha256(png).hexdigest()

    r = c.post("/api/reports/submit", json={
        "school_id": SLUG,
        "target_class": "10A1",
        "severity_level": 3,
        "reporter_type": "SELF",
        "signals": ["ex"],
        "stego_image": "data:image/png;base64," + base64.b64encode(png).decode(),
        "image_sha256": sha,
        "challenge": challenge,
    })
    step("1. Widget gửi báo cáo (chỉ ảnh + metadata)", r.status_code == 200, r.json().get("id", ""))
    rid = r.json().get("id", "")

    # ===== 2. BGH đăng nhập =====
    r = c.post("/api/auth/login", json={"username": BGH_EMAIL, "password": BGH_PASSWORD})
    step("2. Đăng nhập BGH", r.status_code == 200, r.json().get("user", {}).get("role", ""))
    tok = r.json()["access_token"]
    h = {"Authorization": f"Bearer {tok}"}

    # ===== 3. Danh sách báo cáo — KHÔNG plaintext =====
    r = c.get("/api/reports", headers=h)
    step("3. GET /api/reports trả hồ sơ vừa gửi", r.status_code == 200 and any(x["id"] == rid for x in r.json()))
    mine = next(x for x in r.json() if x["id"] == rid)
    step("3b. Danh sách có stego_image_path", bool(mine.get("stego_image_path")), mine.get("stego_image_path", ""))
    responses_no_leak["GET /api/reports"] = r.text

    # ===== 4. Mở khóa thẩm quyền bằng mật khẩu cấp 2 =====
    r = c.post(f"/api/reports/{rid}/decrypt-request", headers=h, json={"secondary_password": BGH_PASS2})
    ok4 = r.status_code == 200 and bool(r.json().get("image_url"))
    step("4. decrypt-request ĐÚNG mật khẩu cấp 2 → image_url", ok4, r.json().get("image_url", ""))
    image_url = r.json().get("image_url", "")
    responses_no_leak["decrypt-request (đúng)"] = r.text

    # ===== 5. Sai mật khẩu cấp 2 bị chặn =====
    r2 = c.post(f"/api/reports/{rid}/decrypt-request", headers=h, json={"secondary_password": "sai-roi"})
    step("5. decrypt-request SAI mật khẩu cấp 2 → 403", r2.status_code == 403)
    responses_no_leak["decrypt-request (sai MK)"] = r2.text

    # ===== 6. GVCN không có thẩm quyền mở khóa =====
    rg = c.post("/api/auth/login", json={"username": GVCN_EMAIL, "password": GVCN_PASSWORD})
    if rg.status_code == 200:
        hg = {"Authorization": f"Bearer {rg.json()['access_token']}"}
        r3 = c.post(f"/api/reports/{rid}/decrypt-request", headers=hg, json={"secondary_password": BGH_PASS2})
        step("6. GVCN gọi decrypt-request → 403 (chỉ BGH)", r3.status_code == 403)
        responses_no_leak["decrypt-request (GVCN)"] = r3.text
    else:
        step("6. GVCN gọi decrypt-request → 403 (chỉ BGH)", False, f"login GVCN lỗi {rg.status_code}")

    # ===== 7. Giải mã ZK tại máy BGH — y hệt zkDecodeReport() trong giao-vien.html =====
    r = c.get(image_url)
    step("7a. Tải ảnh stego từ server", r.status_code == 200, f"{len(r.content)}B")
    back = png_pixels(r.content)
    header = extract(back, 8)
    step("7b. Magic SGSH sau trích LSB", header[:4] == b"SGSH")
    plen = struct.unpack(">I", header[4:8])[0]
    cipher_back = extract(back, 8 + plen)[8:]
    dec = AESGCM(key).decrypt(cipher_back[:12], cipher_back[12:], None)
    step("7c. AES-256-GCM giải mã bằng MÃ BẢO MẬT TRƯỜNG → payload khớp", json.loads(dec) == payload)
    responses_no_leak["GET ảnh stego (binary→b64)"] = base64.b64encode(r.content).decode()

    # ===== 8. Quét rò rỉ: câu khai báo gốc KHÔNG xuất hiện ở bất kỳ response nào =====
    leak = [name for name, text in responses_no_leak.items() if SECRET_MESSAGE in text]
    step("8. Không rò rỉ plaintext trong MỌI response server", not leak, f"rò tại: {leak}" if leak else "sạch")

    print("\nReport ID: " + rid)
    print("KẾT LUẬN: " + ("LUỒNG GIẢI MÃ DASHBOARD GIÁO VIÊN PASS ✅" if ok else "CÓ BƯỚC FAIL ❌"))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
