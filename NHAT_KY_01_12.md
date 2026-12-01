# NHẬT KÝ 30/11 → 01/12/2026 — ĐÓNG GÓI BỘ CÀI THÍ ĐIỂM

## Làm gì hôm nay

### 1. Bộ cài thí điểm `bo-cai/` (yêu cầu chốt của user: "đóng gói 1 bộ sp + quy trình cài rõ ràng")
- `bo-cai/README.md` — tổng quan, chọn lộ trình A (online cho trường thật) / B (offline kit), quy tắc an toàn.
- `bo-cai/CAI_DAT_TRUONG_MOI.md` — quy trình cài 1 trường mới theo format "Kết quả cần đạt →
  Các bước → Thế nào là XONG → Vì sao": **bảng địa phương hóa 8 chỗ** (file + chuỗi tìm + thay gì),
  lệnh `seed_pilot.py`, QR `?school=<slug>`, mẫu biên bản cài đặt, bảng sự cố 6 dòng.
- `bo-cai/CHECKLIST_NGHIEM_THU.md` — **30 mục tick [P0]**: BM (ZK/gỡ hint demo) · NV (L4<60s,
  "Chỉ ghi nhận", tô đỏ, rule-based fallback) · AT (panic 3 ngón, offline queue, 429, /verify) ·
  HT (preflight, pytest 59, tsc, QR, khảo sát, backup) · HS (biên bản, ảnh, trực 14 ngày, thu hồi).
- `bo-cai/kiem_tra_bo_cai.py` — preflight: Python/Node/code/node_modules/.env.local/SQLite/docs/
  cấu trúc ZK/cổng 8000-3001; `--self-test` PASS; exit code chuẩn.
- `bo-cai/chay_demo_offline.bat` + `.sh` — bật 2 server từ 1 cú double-click (start /D tránh
  lỗi quote đường dẫn tiếng Việt có dấu cách).

### 2. Phát hiện + xử lý
- **`frontend/node_modules` CHƯA CÓ ở kho mới** (clone 29/11 nhưng chưa npm install) → đã chạy
  `npm install` xong (package-lock +37 dòng metadata, giữ nguyên).
- **Phát hiện 2 file SQLite**: `backend/stegshield.db` (588 KB — seed chính thức) và
  `steg-shield/stegshield.db` (164 KB ở GỐC repo — file rác do pytest/chạy sai thư mục).
  Preflight cảnh báo file rác. Chưa xóa (chờ user quyết).
- `.gitignore` thêm `*.db` → `git status` sạch db.

### 3. Trạng thái cuối phiên
- Preflight: **21 PASS · 1 WARN (db rác gốc repo) · 0 FAIL**.
- Câu hỏi user "không kịp mua miền → deploy ở đâu": trả lời = không cần mua domain;
  gian hàng dùng offline kit (chính) + URL free `*.vercel.app` / `*.up.railway.app` (dự phòng);
  chi tiết trong mục KEEP-ALIVE của 00_KE_HOACH.

## Việc còn mở (không làm trong phiên này)
- Xóa/đổi tên `steg-shield/stegshield.db` (rác) — user quyết.
- Commit + push bộ `bo-cai/`.
- Powerpoint deck thật (hiện chỉ có kịch bản 5 phút dạng text) + quay clip theo `video/KICHBAN_CLIP_DEMO.md`.
- HF token nạp Railway (P0 từ BAO_CAO_KIEM_DINH) · kappa · khảo sát thu phiếu.
