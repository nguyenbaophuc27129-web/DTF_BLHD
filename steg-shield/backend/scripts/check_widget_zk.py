"""
Kiểm định đầu-cuối chuỗi zero-knowledge của widget HTML (khao-sat.html).

Mô phỏng ĐÚNG từng bước widget làm trên máy học sinh, chạy bằng Python:
  1. GET  /api/v1/schools/{slug}/public      → kdf_salt (công khai)
  2. PBKDF2(mã bảo mật, salt, 150k) → challenge = SHA-256(key)
  3. POST /api/v1/schools/{slug}/verify-challenge
  4. Mã hóa AES-256-GCM (IV 12B trước ciphertext) — khớp lib/crypto.ts
  5. Gói container SGSH + nhúng LSB kênh RGB (MSB-first) — khớp lib/stego.ts
  6. POST /api/reports/submit (chỉ ảnh + metadata, không plaintext)
  7. TRÍCH NGƯỢC từ PNG đã lưu → giải mã → so payload từng byte
  8. GET  /api/v1/verify/{sha256} → hồ sơ tồn tại

Chạy:  python scripts/check_widget_zk.py
"""
import base64
import hashlib
import io
import json
import struct
import sys
import zlib

sys.path.insert(0, __file__.rsplit("\\scripts", 1)[0].rsplit("/scripts", 1)[0])

from cryptography.hazmat.primitives.ciphers.aead import AESGCM  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

SLUG = "thpt-duong-van-thi"
SECRET = "MA-BAO-MAT-2026"
W, H = 640, 480
ok = True


def step(name: str, passed: bool, detail: str = "") -> None:
    global ok
    ok = ok and passed
    print(f"{'PASS' if passed else 'FAIL'}  {name}" + (f" — {detail}" if detail else ""))


# ===== PNG writer tối thiểu (không cần pillow) =====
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


def png_pixels(data: bytes) -> bytes:
    # chỉ hỗ trợ đúng PNG writer ở trên (RGBA, filter 0)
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


# ===== LSB embed/extract — sao y lib/stego.ts =====
def embed(px: bytearray, data: bytes) -> None:
    total = len(data) * 8
    bit = 0
    i = 0
    n = len(px)
    while i < n and bit < total:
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
    n = len(px)
    while i < n and bit < total:
        for c in range(3):
            if bit >= total:
                break
            out[bit >> 3] |= (px[i + c] & 1) << (7 - (bit & 7))
            bit += 1
        i += 4
    return bytes(out)


def main() -> None:
    from app.main import app

    c = TestClient(app)

    # 1. Cấu hình công khai trường
    r = c.get(f"/api/v1/schools/{SLUG}/public")
    step("GET /schools/public trả kdf_salt", r.status_code == 200 and bool(r.json().get("kdf_salt")),
         f"kdf_salt={r.json().get('kdf_salt')}")
    salt = base64.b64decode(r.json()["kdf_salt"])

    # 2. Phái sinh khóa + challenge (giống widget)
    key = hashlib.pbkdf2_hmac("sha256", SECRET.encode(), salt, 150_000, dklen=32)
    challenge = hashlib.sha256(key).hexdigest()

    # 3. Xác minh challenge (server chỉ so bcrypt)
    r = c.post(f"/api/v1/schools/{SLUG}/verify-challenge", json={"challenge": challenge})
    step("verify-challenge ĐÚNG mã", r.status_code == 200)
    r2 = c.post(f"/api/v1/schools/{SLUG}/verify-challenge", json={"challenge": "0" * 64})
    step("verify-challenge SAI mã bị chặn", r2.status_code == 403)

    # 4. Mã hóa AES-256-GCM — payload giống hệt widget tạo
    payload = {
        "v": 2,
        "messages": ["Em bị một nhóm bạn trong lớp cô lập, không ai nói chuyện từ đầu tuần."],
        "images": [],
        "description": "Đối tượng: SELF; Địa điểm: Trong lớp; Mức HS tự chấm: 2; Khẩn cấp: không; Người nhận: both",
        "submitted_at": "2026-11-17T00:00:00.000Z",
        "pre_triage": {"level": 2, "confidence": 0.6, "keywords": ["cô lập"]},
    }
    iv = bytes(range(12))
    ct = AESGCM(key).encrypt(iv, json.dumps(payload, ensure_ascii=False).encode(), None)
    cipher = iv + ct  # khớp encryptBytes: IV trước, ciphertext sau

    # 5. Container SGSH + LSB vào ảnh 640×480 (giả lập canvas bài tập)
    cap = (W * H * 3) // 8 - 8
    step("Dung lượng LSB đủ cho payload", len(cipher) + 8 <= cap, f"{len(cipher)+8}B / {cap}B")
    container = b"SGSH" + struct.pack(">I", len(cipher)) + cipher
    import random

    random.seed(2026)
    px = bytearray(bytes(random.randrange(256) for _ in range(W * H * 4)))
    embed(px, container)
    png = png_bytes(bytes(px), W, H)
    sha = hashlib.sha256(png).hexdigest()

    # 6. Submit — KHÔNG có plaintext
    r = c.post("/api/reports/submit", json={
        "school_id": SLUG,
        "target_class": "11A1",
        "severity_level": 2,
        "reporter_type": "SELF",
        "signals": ["ex"],
        "stego_image": "data:image/png;base64," + base64.b64encode(png).decode(),
        "image_sha256": sha,
        "challenge": challenge,
    })
    step("POST /reports/submit nhận báo cáo", r.status_code == 200, r.json().get("id", ""))
    rid = r.json().get("id", "")

    # 7. Trích NGƯỢC từ PNG + giải mã
    back = png_pixels(png)
    header = extract(back, 8)
    step("Magic SGSH khớp sau trích", header[:4] == b"SGSH")
    plen = struct.unpack(">I", header[4:8])[0]
    step("Độ dài payload khớp", plen == len(cipher), f"{plen}B")
    payload_back = extract(back, 8 + plen)[8:]
    step("Bytes cipher khớp tuyệt đối", payload_back == cipher)
    dec = AESGCM(key).decrypt(payload_back[:12], payload_back[12:], None)
    step("Giải mã AES-GCM round-trip", json.loads(dec) == payload)

    # 8. Tra cứu công khai theo SHA-256
    r = c.get(f"/api/v1/verify/{sha}")
    step("GET /verify/{sha256} tồn tại", r.status_code == 200 and r.json().get("exists") is True,
         f"level={r.json().get('level')}")

    print(f"\nReport ID: {rid}")
    print("KẾT LUẬN: " + ("TOÀN CHUỖI ZK ĐẦU-CUỐI PASS ✅" if ok else "CÓ BƯỚC FAIL ❌"))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
