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

## Phần 2 — chiều 01/12: audit góp ý + thực nghiệm đối chứng + PowerPoint

### Commit ab2a3ab (thực nghiệm + audit)
- **`tools/bench_steganalysis.py`** — PSNR/SSIM (LSB sao y bench_zk): cover bài tập 74,22 dB /
  SSIM 0,999991; nhiễu 74,23 dB / 1,000000; gradient 74,16 dB; **đầy 100% dung lượng: 51,15 dB /
  0,996** (khớp trần lý thuyết LSB 51,14 dB). → bia số mục 2.1. Bài học: kết luận đầu ghi
  "SSIM >0,999 mọi trường hợp" là SAI — phải sửa thành 2 số trung thực (0,99999 thật / 0,996 đầy).
- **`tools/bench_ai_doi_chung.py`** — rule-based (engine thật ai_engine.py, HF_MODEL_ID trống)
  trên đúng 166 câu test: macro-F1 **0,1541** vs PhoBERT run3 **0,7453** (+59 điểm); nhị phân
  R=100%/P=69,9%; rule 23 ms/câu. **Kiểm chứng quan trọng:** engine nạp PhoBERT local lúc init
  nhưng nhánh sentiment trả về rule-based (ai_engine.py:242-244) → bảng đo ĐÚNG = rule thuần.
  → bia số mục 2.2.
- **`02_SO_CHUAN`** thêm 2.1/2.2/2.3 (QĐ 3442/QĐ-SGDĐT 16/10/2023 — 18 tiêu chí, Sở tinh gọn
  còn 9, nguồn Thanh Niên 09/2026 — đã WebSearch xác minh) + 3 dòng CẤM DÙNG mới.
- **`03_AUDIT_GOP_Y_CHOT_01_12.md`** — phán định từng góp ý: LỖ HỔNG 1 (ZK vs PhoBERT) =
  **SAI với code** (preTriage.ts client-side + main.py:901-983 submit không plaintext + AI chỉ
  sau khi BGH decode client-side); LỖ HỔNG 2 (school_id→khóa) = **SAI hoàn toàn** (khóa =
  PBKDF2(mã trường, salt), slug chỉ định tuyến); LỖ HỔNG 3 (LSB video) = đúng hệ trọng, đã có
  guard stego.ts:54-56 + chặn 3MB; LỖ HỔNG 4a SHILED = 0 kết quả trong repo mới; 4b hộp thư
  2 chiều = gap thật, nền /verify + SHA-256 có sẵn → V3.
- **Q&A +8 đòn (Q17-Q24)** + 4 mục danh sách đỏ (attention map, SSIM tuyệt đối, "server AI đọc
  nội dung", tuyệt đối an toàn).

### Commit bd20240 (PowerPoint)
- **`slide/tao_ppt.py`** → `slide/BO_TRINH_BAY_STEGSHIELD.pptx` — 16 slide 16:9 navy #0B4F8A /
  cam #F97316, 4 bảng (Google Form, PSNR/SSIM, bo-cai, bộ số thuộc lòng), 2 hình bằng chứng
  (hinh_1 3-run, hinh_3 ma trận nhầm) copy vào `slide/assets/` để repo tự túc. Bài học gõ code:
  tuple gach() 4 phần tử (chu,đậm,màu,cỡ) phải xử lý riêng; quên 1 giá trị trong tuple gán
  font (Pt(16), TRANG thiếu True) → ValueError chạy mới thấy.

### Còn mở sau phiên
- Việc người N1-N8 xem `03_AUDIT_GOP_Y_CHOT_01_12.md` mục 2 (biên bản BGH, khảo sát pre/post,
  HF token, clip, in ấn, Android stress, thuộc lòng bộ số, kappa).
- hinh_6 đã copy vào assets nhưng chưa dùng trong deck (dự phòng khi sửa slide kiến trúc).
- Freeze 18h 02/12: sau commit này KHÔNG sửa code nữa.

## Phần 3 — tối 01/12: kiểm định green + bộ hồ sơ trình BGH

### Kiểm định toàn diện (task #7 — tất cả GREEN, bằng chứng cho buổi họp)
- **pytest 59/59 PASS** (185,94s, chạy lại tại kho mới).
- Chuỗi ZK `check_widget_zk.py && check_teacher_decode.py` — exit 0, kết luận
  `LUỒNG GIẢI MÃ DASHBOARD GIÁO VIÊN PASS ✅` (đoạn SQL IntegrityError trong log là
  noise idempotent-seed vô hại — `A && B` exit 0 nghĩa widget check đã qua).
- **tsc 0 lỗi** (exit 0; file output chỉ còn biến `$` rơi — lỗi môi trường đã biết).
- **Smoke test live PASS**: uvicorn từ `steg-shield/backend` → `/` healthy
  (steganography + ai_engine online) + `/api/v1/schools/thpt-duong-van-thi/public`
  trả đúng slug + key_version + kdf_salt. Đã tắt server sau kiểm tra.

### Bộ hồ sơ trình BGH `ho-so-bgh/` (task #8)
- `TO_TRINH_BGH.md` — tờ trình 2 trang quốc hiệu, 5 mục, chỗ điền `【…】`, bảng ký 3 bên.
- `BIEN_BAN_DANH_GIA_THI_DIEM.md` — biên bản có ô tick 4 quyết định + bảng ngưỡng
  (≥30 báo cáo · SLA ≥90% · 0 rò rỉ — điền số thực) + 4 cột ký.
- `KICHBAN_HOP_BGH_15PHUT.md` — lịch 2/5/5/3 phút · demo live 6 bước · **Q&A riêng BGH
  H1–H10** (pháp lý, trách nhiệm, phụ huynh, công sức, tốt nghiệp…) · **5 báo cáo demo
  gửi qua LUỒNG THẬT** (A=L4 cổng trường, B=L3 hành lang, C=L2, D=L1, E="Chỉ ghi nhận")
  — không seed DB, nói rõ với BGH là kịch bản mẫu · checklist chuẩn bị 9 mục.
- `tao_ppt_bgh.py` → `BO_TRINH_BGH.pptx` — **8 slide nghi thức** (khác deck thi):
  bìa · bản chất KHÔNG/LÀ · thí điểm thật + thang độ lộ 0–3 · bằng chứng kỹ thuật
  (4 the_so + bảng) · quy trình 5 bước + an toàn nạn nhân · 4 việc quyết định +
  câu mời phản biện · bàn giao + cam kết · slide chốt. Số khớp 02_SO_CHUAN.

### Phát hiện + xử lý quan trọng: db demo Ô NHIỄM test → tái tạo sạch
- Kiểm tra sau kiểm định: `backend/stegshield.db` có **1.557 users** (seed chuẩn ~122) —
  pytest chạy TỪ `backend/` đã bơm hàng loạt user test hậu tố số vào db chính thức; và
  **bản db đã commit 29/11 (74754e4) cũng ô nhiễm sẵn 1.251 users** từ các lần test trước.
- **Xử lý:** (1) đổi tên db ô nhiễm → `stegshield.db.poluted-test-01-12.bak` (giữ dự phòng,
  không xóa); (2) xóa file tạm `_db_check.db` + ảnh rác `RPT-2026-AFC094.png`; (3) boot
  backend với db rỗng → `init_db()` tự `seed_defaults()` (database.py:215-220) → db mới
  **129 users · 0 reports · 18 posts · 1 school** (~90 giây gồm model load + bcrypt);
  (4) smoke login: BGH `/api/v1/auth/login` JWT ✅ · HS username `pham_thu_thao` qua
  `/api/auth/login` (endpoint portal, nhận username — KHÔNG phải lỗi khi `/api/v1` 422
  EmailStr, có 2 endpoint khác nhau) ✅.
- **Untrack db khỏi git** (`git rm --cached`) — đúng ý đồ .gitignore đã ghi "KHÔNG đẩy
  lên git"; clone mới: preflight WARN thiếu db → lần boot backend đầu tự tạo + seed
  (preflight đã hướng dẫn đúng từ trước). Thêm ignore `*.db.*` + `storage/` (runtime
  evidence không lên git; 14 ảnh evidence cũ đã track giữ nguyên không đụng).
- **Trạng thái demo sau phiên:** db sạch 0 báo cáo → gửi 5 tin demo (KICHBAN_HOP_BGH
  mục 4) qua luồng thật trước buổi họp → dashboard BGH hiện đúng 5 tin đó.
- **BÀI HỌC:** pytest/chạy script kiểm định TỪ `backend/` sẽ ghi vào `backend/stegshield.db`
  (db tự tạo theo CWD) → TRƯỚC khi chạy test/kiểm định: backup db; SAU: kiểm tra số users
  (~129 là chuẩn) rồi phục hồi bản seed. Lần trước pytest chạy sai thư mục sinh file rác
  ở gốc repo — cùng một nguyên nhân, hai biểu hiện.

## Việc còn mở (không làm trong phiên này)
- Xóa/đổi tên `steg-shield/stegshield.db` (rác) — user quyết.
- Commit + push bộ `bo-cai/`.
- Powerpoint deck thật (hiện chỉ có kịch bản 5 phút dạng text) + quay clip theo `video/KICHBAN_CLIP_DEMO.md`.
- HF token nạp Railway (P0 từ BAO_CAO_KIEM_DINH) · kappa · khảo sát thu phiếu.
