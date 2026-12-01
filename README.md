# DFL_TOP30 — KHO DỰ ÁN STEG-SHIELD (Data for Life 2026 — TOP 30)

> Kho chính thức từ 29/11/2026: code + tài liệu thi + bằng chứng đo lường, đẩy lên
> **github.com/nguyenbaophuc27129-web/DTF_BLHD**. Từ nay MỌI sửa code làm tại đây
> (thư mục `../steg-shield` cũ chỉ là kho lưu trữ, không sửa nữa).

## Cây thư mục

```
DFL_TOP30/
├── README.md                      ← bạn đang đọc
├── 00_KE_HOACH_GIANH_GIAI.md      ← chiến lược 4 cửa giải + ngân sách + timeline + phân công
├── 01_TRA_LOI_GOOGLE_FORM.md      ← vũ khí chốt: trả lời đòn "vì sao không Google Form"
├── 02_SO_CHUAN_DUY_NHAT.md        ← BIA SỐ CHUẨN — mọi số nói với BGK phải khớp file này
├── steg-shield/                   ← CODE (backend FastAPI + frontend Next.js + docs)
├── poster/                        ← poster A0 + tờ rơi A4 (HTML in được) + nội dung chuẩn
├── khao-sat/                      ← 5 thang đo + script tổng hợp khảo sát (self-test PASS)
├── slide/                         ← kịch bản booth 5 phút + ngân hàng 16 câu Q&A
├── video/                         ← kịch bản clip demo 3 phút
├── bo-cai/                        ← BỘ CÀI THÍ ĐIỂM đóng gói: quy trình trường mới + checklist nghiệm thu + preflight
└── tools/                         ← bench số liệu (đã chạy 29/11) + script sync từ thư mục cũ
```

## Chạy demo (offline kit cho gian hàng)

```bash
# Cửa sổ 1 — Backend (port 8000)
cd steg-shield/backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000

# Cửa sổ 2 — Frontend (port 3001)
cd steg-shield/frontend
npm install        # lần đầu tiên ở vị trí mới
npm run dev
```

- Tài khoản demo: `steg-shield/TAI_KHOAN_DEMO.md` (6 vai + ~120 tài khoản HS/GV, SQLite đã seed).
- Widget HS + giải mã GV: `backend/scripts/check_widget_zk.py` (10/10 PASS) và
  `backend/scripts/check_teacher_decode.py` (11/11 PASS) — chạy cho BGK xem bằng chứng.
- Wi-Fi chết: dùng hotspot của laptop cho 2 điện thoại demo. PhoBERT API lỗi: hệ thống tự
  chạy rule-based (dual-engine có sẵn khi `HF_MODEL_ID` rỗng).

## Quy tắc làm việc

1. **Số**: mọi con số trong poster/slide/lời nói phải khớp `02_SO_CHUAN_DUY_NHAT.md`.
   Đo mới → chạy `tools/bench_zk.py` → cập nhật file đó → mới được nói.
2. **Commit thường xuyên** — lịch sử commit là bằng chứng hành trình thật trước BGK.
3. **Không sửa thư mục `../steg-shield` cũ.** Nếu lỡ sửa, chạy `bash tools/sync_tu_thu_muc_cu.sh`
   để kéo về đây (chỉ dùng trong giai đoạn chuyển đổi).
4. Kiểm tra trước khi push: `git status`, không commit file mật khẩu/key (chỉ có `.env.example`).

## Push lên GitHub (lần đầu)

Repo đích: https://github.com/nguyenbaophuc27129-web/DTF_BLHD
1. Trên github.com, tạo repo rỗng tên `DTF_BLHD` (Public), KHÔNG tick README/LICENSE.
2. Chạy trong thư mục DFL_TOP30:
   ```bash
   git remote add origin https://github.com/nguyenbaophuc27129-web/DTF_BLHD.git
   git push -u origin main
   ```
   (Windows sẽ hiện cửa sổ đăng nhập GitHub — dùng tài khoản `nguyenbaophuc27129-web`.)
3. Lần sau chỉ cần `git push`.

## Trạng thái ngày 29/11

- pytest **59/59** xanh trong vị trí mới (đã chạy lại sau khi chuyển kho).
- Bench ZK đã đo: gói tin ~3 KB · PBKDF2 150k = 103 ms · AES 2 ms · trích ngược 2,2 ms (`tools/so_lieu_bench.md`).
- Poster + tờ rơi: mở `poster/poster_A0.html` và `poster/to_roi_A4.html` bằng Chrome → Ctrl+P in.
- Kịch bản: `slide/KICHBAN_BOOTH_VA_QA.md` (pitch 5 phút + 16 Q&A) · `video/KICHBAN_CLIP_DEMO.md`.
- Việc còn mở: xem `00_KE_HOACH_GIANH_GIAI.md` mục 4 (P0/P1).
