# CHECKLIST NGHIỆM THU GO-LIVE — tick TRỰC TIẾP trên máy/mạng của trường

> Quy tắc: **mục [P0] chưa hết PASS thì KHÔNG go-live.** Mỗi mục điền ngày + người chạy.
> Cả 30 mục PASS = `__/30` điền vào biên bản cài đặt.
> Cài: __/__/2026 — Người chạy: ______________

## Nhóm 1 — Bảo mật & Zero-Knowledge (9 mục)

- [ ] **BM-1 [P0]** Submit báo cáo từ điện thoại → ảnh nộp là "ảnh bài tập" mở bằng app ảnh thường, mắt thường không thấy gì khác thường.
- [ ] **BM-2 [P0]** Dashboard BGH giải mã được đúng nội dung + đúng ảnh minh chứng gốc.
- [ ] **BM-3 [P0]** Nhập SAI mã bảo mật → báo lỗi, KHÔNG hiện nội dung (không crash).
- [ ] **BM-4 [P0]** Nộp ảnh PNG thường (không stego) → dashboard báo "KHÔNG chứa dấu hiệu giấu tin SGSH", không crash.
- [ ] **BM-5 [P0]** ĐÃ GỠ mọi hint demo: tìm chuỗi `MA-BAO-MAT` trong `frontend/public/` — placeholder + prompt giao-vien.html không còn gợi mã.
- [ ] **BM-6** Database không plaintext: mở bảng `reports` (Supabase Table Editor / sqlite) — không cột nào chứa nội dung báo cáo dạng đọc được.
- [ ] **BM-7** Server không lưu khóa: mã bảo mật trường chỉ có ở giấy + đầu người; database chỉ có bcrypt(challenge) + salt công khai.
- [ ] **BM-8** `.env` / `.env.local` không nằm trong git (`git status` sạch; file chỉ ở máy cài).
- [ ] **BM-9** Mật khẩu 4 tài khoản seed đã chuyển vào trình quản lý mật khẩu của BGH; không còn nằm trong tin nhắn.

## Nhóm 2 — Nghiệp vụ điều phối (8 mục)

- [ ] **NV-1 [P0]** Báo cáo nội dung **L4** (nguy hiểm ngay) → email + SMS đến BGH, đo đồng hồ **< 60 giây** từ lúc nộp. Ghi lại thời gian: ____s.
- [ ] **NV-2 [P0]** Báo cáo **L3** → email BGH + hàng đợi dashboard đúng nhãn.
- [ ] **NV-3 [P0]** Báo cáo **L1/L2** → KHÔNG gửi SMS (chỉ hàng đợi) — tránh phí + tránh phá địa chỉ.
- [ ] **NV-4** Nút **"Chỉ ghi nhận" (4.1)** → báo cáo được lưu nhưng KHÔNG kích điều phối nào.
- [ ] **NV-5** Trạng thái nhãn trung tính (4.2) hiển thị đúng — không kết tội trước xác minh.
- [ ] **NV-6** "Phân tích AI" tô đỏ key_phrases đúng trong trang chi tiết báo cáo.
- [ ] **NV-7** HF lỗi/mất mạng → hệ thống tự chạy rule-based (không sập, có cảnh báo nguồn AI).
- [ ] **NV-8** Báo cáo lại nội dung tương tự → Trust-Score người gửi bị trừ, vượt ngưỡng bị chặn gửi.

## Nhóm 3 — An toàn nạn nhân & chống lạm dụng (7 mục)

- [ ] **AT-1 [P0]** Panic mode `Ctrl+Shift+X` / `F1` trên desktop → chuyển cổng học tập; combo lần nữa → thoát sạch vết.
- [ ] **AT-2 [P0]** Nhấn giữ 3 giây logo trên mobile (easter egg) → vào portal ẩn.
- [ ] **AT-3 [P0]** Mobile: giữ **3 ngón tay 800ms** → panic mode (kẻ bắt nạt nhìn màn hình không thấy thao tác).
- [ ] **AT-4** Chế độ máy bay lúc submit → thông báo "Đã lưu — chờ có mạng"; bật mạng → tự gửi.
- [ ] **AT-5** Submit 11 lần trong 1 phút → lần 11 nhận lỗi 429 (rate limit).
- [ ] **AT-6** Trang `/verify` công khai: tra SHA-256 trả metadata-only; 21 lần/phút → chặn (rate 20/phút).
- [ ] **AT-7** Đăng nhập GVCN trường khác → 403; phụ huynh chỉ thấy THONG_BAO; HS không thấy console BGH.

## Nhóm 4 — Hạ tầng & vận hành (6 mục)

- [ ] **HT-1 [P0]** `python bo-cai/kiem_tra_bo_cai.py` → PASS toàn bộ.
- [ ] **HT-2 [P0]** `pytest` → **59/59** xanh (chạy ngay tại máy cài).
- [ ] **HT-3** `npx tsc --noEmit` → 0 lỗi.
- [ ] **HT-4** QR in giấy quét từ điện thoại → mở đúng portal đúng trường (`?school=<slug>`).
- [ ] **HT-5** Kiểm chứng khảo sát: Google Form tắt "thu email", KHÔNG bật "Limit to 1 response"; nộp thử 3 phiếu → `tong_hop_khao_sat.py` đọc được.
- [ ] **HT-6** Backup: chép 1 bản SQLite/Supabase dump ra USB BGH + hướng dẫn chỗ lưu.

## Nhóm 5 — Hồ sơ & con người (5 mục — là "bằng chứng" cho tranh giải)

- [ ] **HS-1** Biên bản cài đặt có chữ ký đại diện trường (mẫu trong `CAI_DAT_TRUONG_MOI.md`).
- [ ] **HS-2** Ảnh chụp: portal đúng tên trường · dashboard có báo cáo thật · tập huấn GVCN (3 ảnh tối thiểu).
- [ ] **HS-3** Số liệu ngày đầu (số báo cáo, SLA phản hồi) ghi vào `01_TRA_LOI_GOOGLE_FORM.md` mục nhân rộng.
- [ ] **HS-4** Người trực 14 ngày đầu đã chốt tên + kênh liên lạc (Zalo nhóm trực với GVCN).
- [ ] **HS-5** Kế hoạch thu hồi/dỡ: ai xóa gì khi trường yêu cầu dừng (quyền xóa + xóa dữ liệu NĐ 13/2023).

---

## Cách dùng nhanh

1. In file này ra giấy A4 (kẻ ô tick) — cầm theo buổi cài.
2. Tick bằng TAY trên giấy trong lúc chạy thật, không tick trước.
3. Chụp ảnh giấy đã tick đầy → nạp Evidence Pack trang 5/6 + biên bản.
