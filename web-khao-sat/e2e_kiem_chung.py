# -*- coding: utf-8 -*-
"""
Kiểm chứng e2e web-khao-sat (chạy khi server đang mở port 8050, DB tạm).

Dùng: python e2e_kiem_chung.py
Server phải chạy với DATABASE_URL=sqlite:///./_e2e_tmp.db để không bẩn DB thật:
    set DATABASE_URL=sqlite:///./_e2e_tmp.db && python -m uvicorn backend.main:app --port 8050
"""
import io
import json
import sys
import zipfile

import httpx

BASE = "http://127.0.0.1:8050"
ADMIN_EMAIL = "admin@stegshield.vn"
ADMIN_PASSWORD = "steg-shield-2026"

HS = {
    "HS01_KHOI": "Khối 11", "HS02_CONG": "Vài lần một tuần", "HS03_CHUNG": "1–2 lần",
    "HS04_FORM": "Cân nhắc", "HS05_KENH": "Tôi sẽ gửi ngay",
    "HS06_TIN": "Đồng ý", "HS07_SO": "Sợ nội dung bị lộ", "HS08_LO": "Không lo gì",
    "HS09_PANIC": "Cần thiết", "HS10_MAM": "Sẵn sàng", "HS11_GOPY": "thêm mã QR lớp",
}
GV = {
    "GV01_VITRI": "Giáo viên bộ môn", "GV02_TINHIEU": "Không nhận được tín hiệu nào",
    "GV03_KENH": ["Bạn học kể lại", "Phụ huynh phản ánh"],
    "GV04_KHO": "Thiếu thời gian trong chương trình dạy học", "GV05_THOIGIAN": "Hơn 1 tuần",
    "GV06_TINAI": "Tin", "GV07_READY": "Sẵn sàng (nếu có quy trình rõ ràng kèm theo)",
    "GV08_LONGAI": "Không có lo ngại đáng kể", "GV09_CAN": "Cần", "GV10_GOPY": "",
}

passed, failed = 0, 0


def check(name, cond, detail=""):
    global passed, failed
    mark = "PASS" if cond else "FAIL"
    if cond:
        passed += 1
    else:
        failed += 1
    print(f"[{mark}] {name}" + (f" — {detail}" if detail and not cond else ""))


def main():
    c = httpx.Client(timeout=30)

    # 1. Landing + static
    r = c.get(BASE + "/")
    check("landing 200 + có hero", r.status_code == 200 and "Ẩn danh bằng toán học" in r.text)
    check("site.css phục vụ", c.get(BASE + "/assets/site.css").status_code == 200)
    chart = c.get(BASE + "/assets/chart.umd.min.js")
    check("chart.umd.min.js phục vụ (vendored)", chart.status_code == 200 and len(chart.content) > 100000)

    # 2. Khảo sát: câu hỏi public
    for role, n in (("hs", 11), ("gv", 10)):
        r = c.get(BASE + f"/api/survey/questions?role={role}")
        check(f"câu hỏi {role} = {n} câu", r.status_code == 200 and len(r.json()["questions"]) == n)

    # 3. Nộp 1 HS + 1 GV — message hotline 111 nguyên văn
    r = c.post(BASE + "/api/survey/submit", json={"role": "hs", "answers": HS})
    check("nộp HS 200", r.status_code == 200)
    check("HS message có hotline 111", "Tổng đài Quốc gia Bảo vệ Trẻ em 111" in r.json().get("confirm_message", ""))
    r = c.post(BASE + "/api/survey/submit", json={"role": "gv", "answers": GV})
    check("nộp GV 200 + hotline", r.status_code == 200 and "111" in r.json().get("confirm_message", ""))

    # 4. Âm bản rate limit: đã nộp 2 → quota còn 3; nộp thêm 4 lần thì lượt thứ
    #    3 (tức lượt #5 tổng) vẫn 200, lượt #6 tổng → 429
    codes = [c.post(BASE + "/api/survey/submit", json={"role": "hs", "answers": HS}).status_code
             for i in range(4)]
    r = c.post(BASE + "/api/survey/submit", json={"role": "hs", "answers": HS})
    check("lượt 6 trong phút → 429 RATE_LIMITED",
          codes == [200, 200, 200, 429] and r.status_code == 429
          and r.json()["detail"]["code"] == "RATE_LIMITED")

    # 5. Landing counter thấy số (4 HS thành công + 1 GV)
    r = c.get(BASE + "/api/public/summary")
    s = r.json()
    check("summary n_total=5 (4 HS + 1 GV)",
          s.get("n_total") == 5 and s.get("n_hs") == 4 and s.get("n_gv") == 1, json.dumps(s))

    # 6. Admin: login sai → 401, đúng → token
    check("login sai mật khẩu → 401",
          c.post(BASE + "/api/auth/login", json={"email": ADMIN_EMAIL, "password": "sai"}).status_code == 401)
    r = c.post(BASE + "/api/auth/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
    check("login đúng → 200", r.status_code == 200)
    tok = r.json()["access_token"]
    h = {"Authorization": "Bearer " + tok}

    # 7. Dashboard stats realtime
    s = c.get(BASE + "/api/admin/stats", headers=h).json()
    check("stats n_hs=4 n_gv=1", s["n_hs"] == 4 and s["n_gv"] == 1, json.dumps(s.get("willing")))
    w = s["willing"]
    # seed: 4 HS Cân nhắc (willing) + 1 HS ban đầu? — HS nộp lần đầu Cân nhắc (willing)
    # 5 HS + lần lặp: mỗi lặp đều HS04=Cân nhắc (willing) → p1 = 5/5 = 100; HS05 gửi ngay → p2 = 100
    check("willing p1=p2=100 delta=0", w["p1"] == 100.0 and w["p2"] == 100.0 and w["delta"] == 0.0, json.dumps(w))
    check("GV zero_tin_hieu_pct=100", s["gv_headlines"]["zero_tin_hieu_pct"] == 100.0)
    check("crosstab có Khối 11 n=4", any(r["khoi"] == "Khối 11" and r["n"] == 4 for r in s["crosstab_khoi"]))
    check("timeline có bucket", len(s["timeline"]) >= 1)

    # 8. Xuất đủ 5 file — tên ASCII, nội dung đúng
    expects = {"csv": (b"\xef\xbb\xbf", 500), "codebook": ("CODEBOOK".encode(), 500),
               "r": (b"prop.test(", 10**9), "sps": (b"FIRSTCASE=2", 10**9)}
    for kind, (marker, limit) in expects.items():
        r = c.get(BASE + f"/api/admin/export/{kind}", headers=h)
        ok = r.status_code == 200 and marker in r.content[:limit]
        check(f"export {kind} 200 + marker", ok)
    r = c.get(BASE + "/api/admin/export/sav", headers=h)
    check("export .sav → 503 (không pyreadstat) trỏ sang .sps",
          r.status_code == 503 and ".sps" in r.json()["detail"]["message"])

    # CSV: parse lại đủ 5 dòng + GV03 one-hot + freetext có dấu
    import csv as _csv
    text = c.get(BASE + "/api/admin/export/csv", headers=h).content.decode("utf-8-sig")
    rows = list(_csv.reader(io.StringIO(text)))
    check("CSV 6 dòng (header + 5 phiếu)", len(rows) == 6)
    hdr = rows[0]
    i_kenh = [j for j, name in enumerate(hdr) if name.startswith("GV03_")]
    check("CSV GV03 one-hot 6 cột", len(i_kenh) == 6)
    check("CSV freetext tiếng Việt giữ nguyên",
          any("thêm mã QR lớp" == row[hdr.index("HS11_GOPY")] for row in rows[1:] if row[hdr.index("role")] == "1"))

    # 9. Export không token → 401
    check("export không token → 401", c.get(BASE + "/api/admin/export/csv").status_code == 401)

    c.close()
    print(f"\n=== E2E: {passed} PASS / {failed} FAIL ===")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
