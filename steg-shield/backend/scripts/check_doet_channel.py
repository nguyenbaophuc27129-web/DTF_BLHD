"""
Kiểm định đầu-cuối KÊNH VƯỢT CẤP SỞ GD&ĐT (hybrid RSA-OAEP-256 + AES-256-GCM + LSB SGSH).

Tự sinh cặp khóa RSA-2048 tạm thời và gán env DOET_PUBLIC_KEY_PEM TRƯỚC khi import app
(không phụ thuộc file khóa ngoài, chạy độc lập sạch).

Các bước kiểm định:
  1. GET /api/v1/doet/public-key                     → 200 + PEM khớp khóa vừa sinh
  2. Học sinh mã hóa hồ sơ tố cáo BGH bằng AES key NGẪU NHIÊN + bọc RSA-OAEP(SHA-256)
     → giấu SGSH LSB → POST /api/v1/reports/submit (recipient_scope="DOET") → 200 + tracking_code
  3. BGH đăng nhập → GET /api/reports thấy hàng DOET (metadata) NHƯNG KHÔNG có wrapped_key
  4. BGH gọi POST /api/reports/{id}/decrypt-request  → 403 (trường không mở được)
  5. BGH gọi GET  /api/v1/reports/{id}               → 403 (trường không xem chi tiết DOET)
  6. BGH gọi GET  /api/v1/doet/reports               → 403 (chỉ Thanh tra Sở)
  7. Sở GD&ĐT đăng nhập → gọi legacy GET /api/reports → 403 (chấm dứt mâu thuẫn metadata-only)
  8. Sở gọi GET /api/v1/doet/reports + detail + image → 200 + PNG hợp lệ
  9. Sở trích LSB container SGSH → RSA-OAEP(SHA-256) unwrap AES key → AES-256-GCM giải mã → khớp payload 100%
 10. Quét TOÀN BỘ response server: không rò rỉ plaintext câu tố cáo ở bất kỳ đâu

Chạy:  python scripts/check_doet_channel.py
"""
import base64
import hashlib
import json
import os
import random
import struct
import sys
import zlib

sys.path.insert(0, __file__.rsplit("\\scripts", 1)[0].rsplit("/scripts", 1)[0])

from cryptography.hazmat.primitives import hashes, serialization  # noqa: E402
from cryptography.hazmat.primitives.asymmetric import padding, rsa  # noqa: E402
from cryptography.hazmat.primitives.ciphers.aead import AESGCM  # noqa: E402

# Sinh cặp khóa RSA-2048 tạm thời và gán env TRƯỚC khi import app (settings đọc env 1 lần)
_priv = rsa.generate_private_key(public_exponent=65537, key_size=2048)
_pub_pem = _priv.public_key().public_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PublicFormat.SubjectPublicKeyInfo,
).decode("utf-8")
os.environ["DOET_PUBLIC_KEY_PEM"] = _pub_pem

from fastapi.testclient import TestClient  # noqa: E402

SLUG = "thpt-duong-van-thi"
SECRET = "MA-BAO-MAT-2026"
DOET_SECRET_MSG = "Tố cáo cán bộ quản lý bao che vụ đánh hội đồng tại hành lang dãy B — đề nghị Thanh tra Sở xác minh độc lập."
BGH_EMAIL = "bgh@duongvanthi.edu.vn"
BGH_PASSWORD = "Bgh@2026"
BGH_PASS2 = "BGH@2026"
DOET_EMAIL = "sogddt@hcm.edu.vn"
DOET_PASSWORD = "SoGDDT@2026"
W, H = 640, 480
ok = True


def step(name: str, passed: bool, detail: str = "") -> None:
    global ok
    ok = ok and passed
    print(f"{'PASS' if passed else 'FAIL'}  {name}" + (f" — {detail}" if detail else ""))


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
    responses_no_leak = {}

    # 1. Lấy public key Sở
    r = c.get("/api/v1/doet/public-key")
    pk_data = r.json() if r.status_code == 200 else {}
    step(
        "1. GET /api/v1/doet/public-key trả PEM RSA-OAEP-256",
        r.status_code == 200 and pk_data.get("public_key_pem", "").strip() == _pub_pem.strip(),
        pk_data.get("key_id", ""),
    )

    # 2. Học sinh mã hóa bằng AES key ngẫu nhiên + bọc RSA-OAEP → nộp DOET
    pub_school = c.get(f"/api/v1/schools/{SLUG}/public").json()
    salt = base64.b64decode(pub_school["kdf_salt"])
    school_key = hashlib.pbkdf2_hmac("sha256", SECRET.encode(), salt, 150_000, dklen=32)
    challenge = hashlib.sha256(school_key).hexdigest()

    aes_key = os.urandom(32)  # KHÔNG phái sinh từ mã trường!
    payload = {
        "v": 2,
        "messages": [DOET_SECRET_MSG],
        "images": [],
        "description": "Kênh vượt cấp Sở GD&ĐT — tố cáo cán bộ quản lý",
        "submitted_at": "2026-12-07T15:00:00.000Z",
        "pre_triage": {"level": 4, "confidence": 0.92, "keywords": ["đánh hội đồng"]},
    }
    iv = os.urandom(12)
    cipher = iv + AESGCM(aes_key).encrypt(iv, json.dumps(payload, ensure_ascii=False).encode("utf-8"), None)
    container = b"SGSH" + struct.pack(">I", len(cipher)) + cipher

    pub_obj = serialization.load_pem_public_key(pk_data["public_key_pem"].encode("utf-8"))
    wrapped = pub_obj.encrypt(
        aes_key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )
    wrapped_b64 = base64.b64encode(wrapped).decode("ascii")

    random.seed(7122026)
    px = bytearray(bytes(random.randrange(256) for _ in range(W * H * 4)))
    embed(px, container)
    png = png_bytes(bytes(px), W, H)
    sha = hashlib.sha256(png).hexdigest()

    r = c.post(
        "/api/v1/reports/submit",
        json={
            "school_slug": SLUG,
            "stego_image": "data:image/png;base64," + base64.b64encode(png).decode(),
            "image_sha256": sha,
            "challenge": challenge,
            "pre_level": 4,
            "evidence_count": 1,
            "client_meta": {"cover": "template", "channel": "doet"},
            "recipient_scope": "DOET",
            "wrapped_key": wrapped_b64,
            "emergency": True,
        },
    )
    sub = r.json() if r.status_code == 200 else {}
    rid = sub.get("id", "")
    step(
        "2. POST /api/v1/reports/submit (scope DOET) → 200 + tracking_code",
        r.status_code == 200 and bool(rid) and bool(sub.get("tracking_code")),
        f"id={rid}, tracking={sub.get('tracking_code')}",
    )
    responses_no_leak["v1 submit DOET"] = r.text

    # 3-6. Kiểm tra BGH bị khóa chặt
    rbgh = c.post("/api/auth/login", json={"username": BGH_EMAIL, "password": BGH_PASSWORD})
    hbgh = {"Authorization": f"Bearer {rbgh.json()['access_token']}"}

    rlist = c.get("/api/reports", headers=hbgh)
    row_bgh = next((x for x in rlist.json() if x["id"] == rid), None)
    step(
        "3. BGH list thấy row DOET (VUOT-CAP) nhưng KHÔNG có wrapped_key",
        row_bgh is not None
        and row_bgh.get("recipient_scope") == "DOET"
        and row_bgh.get("target_class") == "VUOT-CAP"
        and "wrapped_key" not in row_bgh,
    )
    responses_no_leak["BGH GET /api/reports"] = rlist.text

    rdec = c.post(f"/api/reports/{rid}/decrypt-request", headers=hbgh, json={"secondary_password": BGH_PASS2})
    step("4. BGH gọi decrypt-request hồ sơ DOET → 403", rdec.status_code == 403)
    responses_no_leak["BGH decrypt-request"] = rdec.text

    rv1 = c.get(f"/api/v1/reports/{rid}", headers=hbgh)
    step("5. BGH gọi GET /api/v1/reports/{id} hồ sơ DOET → 403", rv1.status_code == 403)

    rdoet_bgh = c.get("/api/v1/doet/reports", headers=hbgh)
    step("6. BGH gọi GET /api/v1/doet/reports → 403", rdoet_bgh.status_code == 403)

    # 7. Sở đăng nhập → legacy list 403
    rso = c.post("/api/auth/login", json={"username": DOET_EMAIL, "password": DOET_PASSWORD})
    step("7a. Đăng nhập Thanh tra Sở GD&ĐT", rso.status_code == 200, rso.json().get("user", {}).get("role", ""))
    hso = {"Authorization": f"Bearer {rso.json()['access_token']}"}

    rleg = c.get("/api/reports", headers=hso)
    step("7b. Sở gọi legacy GET /api/reports → 403 (chỉ metadata-only)", rleg.status_code == 403)

    # 8. Sở list / detail / image → 200
    rl = c.get("/api/v1/doet/reports", headers=hso)
    rd = c.get(f"/api/v1/doet/reports/{rid}", headers=hso)
    ri = c.get(f"/api/v1/doet/reports/{rid}/image", headers=hso)
    step(
        "8. Sở list + detail + image → 200",
        rl.status_code == 200
        and any(x["id"] == rid for x in rl.json())
        and rd.status_code == 200
        and bool(rd.json().get("wrapped_key"))
        and ri.status_code == 200
        and ri.content[:8] == b"\x89PNG\r\n\x1a\n",
        f"{len(ri.content)}B PNG",
    )
    responses_no_leak["DOET list"] = rl.text
    responses_no_leak["DOET detail"] = rd.text
    responses_no_leak["DOET image b64"] = base64.b64encode(ri.content).decode()

    # 9. Sở trích LSB SGSH + unwrap RSA-OAEP + decrypt AES-GCM → khớp payload
    back_px = png_pixels(ri.content)
    hdr = extract(back_px, 8)
    plen = struct.unpack(">I", hdr[4:8])[0]
    iv_ct = extract(back_px, 8 + plen)[8:]
    wk = base64.b64decode(rd.json()["wrapped_key"])
    unwrapped_aes = _priv.decrypt(
        wk,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )
    plain = AESGCM(unwrapped_aes).decrypt(iv_ct[:12], iv_ct[12:], None)
    step(
        "9. Sở giải mã RSA-OAEP + AES-GCM từ ảnh stego → payload khớp 100%",
        hdr[:4] == b"SGSH" and json.loads(plain.decode("utf-8")) == payload,
    )

    # 10. Quét rò rỉ plaintext
    leaks = [k for k, v in responses_no_leak.items() if DOET_SECRET_MSG in v]
    step("10. Không rò rỉ plaintext trong MỌI response server", not leaks, f"rò tại: {leaks}" if leaks else "sạch")

    print("\nReport ID: " + rid)
    print("KẾT LUẬN: " + ("KÊNH VƯỢT CẤP SỞ GD&ĐT (HYBRID RSA-OAEP) PASS ✅" if ok else "CÓ BƯỚC FAIL ❌"))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
