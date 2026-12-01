# CÀI STEG-SHIELD CHO 1 TRƯỜNG MỚI — QUY TRÌNH CHUẨN (phiên bản đóng gói 30/11)

> Viết cho người cài: thành viên nhóm STEG-SHIELD (không cần lập trình viên đi cùng).
> Mỗi bước có: **Kết quả cần đạt → Các bước → Thế nào là XONG → Hiểu nhanh vì sao**.
> Đường dẫn tính từ thư mục gốc repo `DFL_TOP30/`.

---

## PHẦN 0 — Chuẩn bị chung (15 phút, cả 2 lộ trình)

### B0.1 Kiểm tra máy cài

**Kết quả cần đạt:** script preflight báo PASS toàn bộ.

**Các bước:**
```bash
cd DFL_TOP30
python bo-cai/kiem_tra_bo_cai.py
```

**Thế nào là XONG:** dòng cuối in `✅ BO CAI SANG — cài được`. Báo đỏ mục nào thì sửa
mục đó theo gợi ý in kèm (thường là `npm install` trong `steg-shield/frontend/`).

**Hiểu nhanh vì sao:** 90% lỗi cài là thiếu node_modules hoặc sai cổng — script bắt
trước 1 phút thay vì mò lỗi 30 phút tại trường.

### B0.2 Thông tin cần xin từ trường (đưa BGH tờ khai 1 trang)

| # | Thông tin | Dùng để làm gì |
|---|---|---|
| 1 | Tên trường chính thức | seed trường + giao diện cổng |
| 2 | Tên miền email trường (VD `abc.edu.vn`) | sinh email tài khoản GVCN/BGH |
| 3 | 1 máy tính Windows có internet (phòng giáo vụ) | máy chủ offline kit / máy cài |
| 4 | 1 số điện thoại BGH nhận SMS cảnh báo | cấu hình `ALERT_SMS_PHONES` |
| 5 | 1 email BGH + 1 email tổ tư vấn | cấu hình email điều phối |
| 6 | Vị trí dán poster + QR (bàn điều hành, thư viện, nhà vệ sinh khu vực) | onboarding |
| 7 | Quyết định tham gia (mẫu `KH_Hoat_dong.docx` đã có) | pháp lý |

---

## PHẦN A — LỘ TRÌNH ONLINE (thí điểm thật, HS dùng từ nhà)

> Nền tảng chi tiết từng nút bấm (Supabase → Railway → Vercel): xem
> `steg-shield/DEPLOYMENT.md`. Phần này là quy trình theo trình tự + phần
> **địa phương hóa** mà DEPLOYMENT.md không có.

### A1. Lên cloud (làm trước ở nhà, ~2–3 giờ)

**Kết quả cần đạt:** có `API_URL` (Railway) + `DOMAIN` (Vercel) chạy được.

**Các bước:** làm đúng 5 bước trong `steg-shield/DEPLOYMENT.md`
(Supabase schema → Railway backend → Brevo email → Vercel frontend → `seed_pilot.py`).

Lệnh seed trường mới (chạy trong `steg-shield/backend/`, cần `SUPABASE_URL/KEY` trong `.env`):

```bash
python scripts/seed_pilot.py \
    --slug ten-truong-moi \
    --name "THPT Tên Trường" \
    --secret-code "MA-BAO-MAT-<TRUONG>" \
    --domain truong.edu.vn
```

- Script in ra **kdf_salt (công khai)** + **mật khẩu 4 tài khoản (chỉ hiện 1 lần)**.
- Chép ngay 2 giá trị vào `BIEN_NHAN_CAI_DAT.md` của trường (mẫu ở cuối file này).

**Thế nào là XONG:** mở `API_URL/` thấy JSON `status: healthy`; đăng nhập
`DOMAIN/dashboard` bằng tài khoản principal vào được hàng đợi.

**Hiểu nhanh vì sao:** seed tạo trường + 4 tài khoản nhưng **không lưu mã bảo mật thô**
— server chỉ giữ bcrypt của challenge. Ai có cả database cũng không giải mã được
báo cáo → đây chính là câu trả lời cho giám khảo "server admin có đọc được không?".

### A2. Địa phương hóa 8 chỗ (BẢNG BẮT BUỘC — quên 1 chỗ là demo vỡ)

**Kết quả cần đạt:** mọi chỗ "DVT/duongvanthi" được thay bằng trường mới; web còn chạy.

| # | File | Tìm chuỗi | Thay bằng | Chú ý |
|---|---|---|---|---|
| 1 | `steg-shield/frontend/.env.local` | `NEXT_PUBLIC_PILOT_SLUG=thpt-duong-van-thi` | slug trường mới (trùng `--slug` lúc seed) | sai slug → dashboard giải mã không được báo cáo của trường đó |
| 2 | `steg-shield/frontend/.env.local` | `NEXT_PUBLIC_API_URL` | `API_URL` Railway (không có `/` cuối) | prod dùng https |
| 3 | `steg-shield/frontend/public/index.html` | `http://127.0.0.1:8000` (hằng `API_URL`) | API_URL | 1 chỗ duy nhất đầu file JS |
| 4 | `steg-shield/frontend/public/index.html` | preset `duongvanthi.edu.vn` + `Dvt@2026` | email + mật khẩu tài khoản seed trường mới (2 khối preset GV và HS) | xóa preset sau khi in tài khoản giấy cho BGH |
| 5 | `steg-shield/frontend/public/khao-sat.html` | `MA-BAO-MAT-2026` (hằng `DEMO_SECRET` + placeholder) | mã bảo mật trường mới | KHÔNG đổi logic, chỉ đổi chuỗi |
| 6 | `steg-shield/frontend/public/giao-vien.html` | `http://127.0.0.1:8000` + hint `demo: MA-BAO-MAT-2026` | API_URL + **xóa hẳn hint demo** | hint demo = lỗ hổng thông tin khi prod |
| 7 | `steg-shield/frontend/public/cong-hoc-tap.html` | `http://127.0.0.1:8000` | API_URL | cổng học tập ngụy trang |
| 8 | `steg-shield/frontend/public/phu-huynh.html` + `so-giao-duc.html` | `http://127.0.0.1:8000` | API_URL | mỗi file 1 chỗ |

Cách sửa an toàn: dùng VS Code **Find in Files** (Ctrl+Shift+F) tìm
`127.0.0.1:8000` và `duongvanthi` trong thư mục `frontend/` — sửa hết kết quả nào
nằm trong `public/`. Sau đó:

```bash
cd steg-shield/frontend && npx tsc --noEmit && npm run dev
```

**Thế nào là XONG:** `tsc` 0 lỗi; mở portal `DOMAIN/secure-portal?school=<slug-mới>`
thấy đúng tên trường mới; mã bảo mật mới vào được form báo cáo.

**Hiểu nhanh vì sao:** hệ thống nhận diện trường qua **slug**, không qua IP — nên
trường thứ 2, thứ 3 chỉ là bản sao cấu hình, code không đổi. Đây là bằng chứng
"kiến trúc đa trường" khi bị hỏi "nhân rộng thì sao?".

### A3. Sinh QR + poster onboarding cho trường mới

**Kết quả cần đạt:** QR in được, quét ra đúng trang portal của trường đó.

**Các bước:**
1. Nội dung QR: `https://<DOMAIN>/secure-portal?school=<slug>` (báo cáo) và
   `https://<DOMAIN>/khao-sat.html` (khảo sát). Trang portal có query `?school=` để
   overriding slug mặc định — đúng cho đa trường.
2. Dán QR vào `poster/poster_A0.html` (thay URL cũ) → in A3 × 6 + A4 × 30 theo
   quy trình ra mắt đã chạy ở DVT.
3. Đếm ngược 10 giây: mở điện thoại cá nhân quét QR → gửi 1 báo cáo thử L2.

**Thế nào là XONG:** báo cáo thử hiện trên dashboard của trường mới, decode đúng.

### A4. Kiểm chứng + go-live

**Các bước:** mở `bo-cai/CHECKLIST_NGHIEM_THU.md` → tick lần lượt **trên máy thật
của trường, dùng mạng của trường** (không tick tay trước!). Hết 100% mục P0 mới
ra mắt. Sau đó tập huấn GVCN theo `steg-shield/KE_HOACH_THI_DIEM_THAT.md`
(playbook vận hành + SLA 2h/24h/48h/72h đã dùng ở DVT).

---

## PHẦN B — LỘ TRÌNH OFFLINE (demo gian hàng / BGH / nội bộ)

### B1. Bật demo bằng 1 cú double-click

**Kết quả cần đạt:** 2 cửa sổ server mở, trang demo chạy ở `http://localhost:3001/`.

**Các bước:** double-click `bo-cai/chay_demo_offline.bat` (Windows).
macOS/Linux: `bash bo-cai/chay_demo_offline.sh`.
Chờ ~40 giây (backend lần đầu load model lâu hơn).

**Thế nào là XONG:** `kiem_tra_bo_cai.py` PASS + trình duyệt mở trang cổng học tập;
đăng nhập preset HS 11A3 thấy bài tập; nút Cổng STEG vẫn vào được portal.

**Hiểu nhanh vì sao:** offline kit chạy SQLite trên laptop — **không phụ thuộc
internet**, đúng chiến lược "hybrid 0đ" trong `00_KE_HOACH_GIANH_GIAI.md`: gian hàng
không chết vì Wi-Fi của BTC.

### B2. Kịch bản demo 3 lớp (laptop + 2 điện thoại, hotspot từ laptop)

1. **Lớp 1 — ngụy trang:** cho giám khảo xem trang cổng học tập, đăng nhập HS, quiz.
2. **Lớp 2 — gửi thật:** điện thoại A quét QR (`localhost` qua hotspot: dùng địa chỉ
   LAN của laptop, portal `?school=thpt-duong-van-thi`), nhập mã trường, viết nội dung
   L4, nộp → dashboard decode + AI tô đỏ + đồng hồ đếm email/SMS <60s.
3. **Lớp 3 — bằng chứng:** mở SQLite/Supabase cho xem: không cột plaintext;
   `backend/scripts/check_widget_zk.py` (10/10) + `check_teacher_decode.py` (11/11).

Chi tiết kịch bản giây-từng-giây: `slide/KICHBAN_BOOTH_VA_QA.md`.

### B3. Ghi lại làn cài (bắt buộc)

Mỗi lần cài cho trường/DH khác: chụp 3 ảnh (portal đúng tên trường + dashboard có
báo cáo thật + checklist tick) → nộp Evidence Pack trang 5/6 → cập nhật mục
"Nhân rộng" trong `01_TRA_LOI_GOOGLE_FORM.md`.

---

## MẪU BIÊN NHÂN CÀI ĐẶT (copy ra file `BIEN_NHAN_<TRUONG>.md`)

```
# BIÊN NHÂN CÀI ĐẶT STEG-SHIELD — <TÊN TRƯỜNG>
- Ngày cài: __/__/2026 · Người cài: <tên> (nhóm STEG-SHIELD)
- Lộ trình: A-online / B-offline · Checklist nghiệm thu: __/30 mục PASS
- Slug trường: ________ · kdf_salt (công khai): ________
- Tài khoản: đã bàn giao BGH qua trình quản lý mật khẩu (không lưu trong biên bản)
- Mã bảo mật trường: đã bàn giao giấy cho BGH
- Đã gỡ hint demo: ☐ · Đã đổi NEXT_PUBLIC_PILOT_SLUG: ☐
- Ký nhận của đại diện trường: ____________________
```

---

## SỰ CỐ THƯỜNG GẶP (bảng tra nhanh)

| Hiện tượng | Chẩn đoán | Cách xử lý |
|---|---|---|
| Portal "Không tìm thấy trường" | sai slug ở `.env.local` hoặc chưa seed | đối chiếu `--slug` với `NEXT_PUBLIC_PILOT_SLUG` |
| "Mã bảo mật không đúng" | mã khác lúc seed / salt khác giữa server và widget | mã bảo mật chỉ khớp trường của nó — không dùng mã DVT cho trường khác |
| Dashboard có báo cáo nhưng decode vỡ hình | ảnh bị nén lại (mạng/screenshot) | tải ảnh bằng nút tải nguyên vẹn, không chụp màn hình |
| Frontend trắng trang sau khi sửa | chuỗi sửa hỏng cú pháp JS | `git diff` → revert chỗ sửa → sửa lại đúng 1 chuỗi |
| Email/SMS không đến | chưa điền SMTP/SMS env hoặc sandbox | xem `DEPLOYMENT.md` Bước 2b; SMS_SANDBOX=1 để test không phí |
| Wi-Fi chỗ diễn chết | offline kit | chạy `chay_demo_offline.bat` + hotspot laptop |
