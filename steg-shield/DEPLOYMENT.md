# 🚢 STEG-SHIELD 2.0 — Hướng dẫn deploy lên internet (Tuần 3: mục 3.1–3.2)

> Toàn bộ dịch vụ dùng gói miễn phí. Làm theo thứ tự: **Supabase → Railway → Vercel → Seed → Kiểm thử**.
> Sau khi xong, chạy lại "Kiểm chứng cuối" ở cuối file.

## Bước 0: Chuẩn bị (10 phút)

1. Đẩy code lên GitHub (repo **private**).
2. Sinh 2 khóa bí mật, lưu tạm vào notepad:
```bash
# SECRET_KEY (JWT) — 64 ký tự hex
python -c "import secrets; print(secrets.token_hex(32))"
# ENCRYPTION_KEY (dev/demo server-side, không dùng luồng chính) — 32 bytes base64
python -c "import base64, os; print(base64.b64encode(os.urandom(32)).decode())"
```

## Bước 1: Supabase (database) — ~15 phút

1. Đăng ký [supabase.com](https://supabase.com) bằng Google → New project:
   - Name: `steg-shield`, Database Password: sinh mạnh (lưu lại), Region: **Singapore**.
2. **SQL Editor** → dán toàn bộ `backend/supabase_schema.sql` → Run.
   - Đạt: thấy 7 bảng `schools, users, reports, dispatches, notifications, audit_logs, feedback` + Storage bucket riêng tư `evidence-images`.
3. Lấy key: **Settings → API**
   - `Project URL` → `SUPABASE_URL`
   - `service_role` (secret, KHÔNG phải anon) → `SUPABASE_KEY`

## Bước 2: Railway (backend) — ~15 phút

1. Đăng ký [railway.app](https://railway.app) bằng GitHub → New Project → **Deploy from GitHub repo** → chọn repo → **chọn thư mục `backend`** (Settings → Root Directory = `backend`).
2. Sau khi build lần đầu (có thể lỗi vì thiếu env — bình thường), mở tab **Variables** thêm:

| Biến | Giá trị |
|---|---|
| `SECRET_KEY` | khóa 64 hex bước 0 |
| `ENCRYPTION_KEY` | khóa base64 bước 0 |
| `SUPABASE_URL` | từ bước 1 |
| `SUPABASE_KEY` | service_role từ bước 1 |
| `FRONTEND_URL` | `https://<tên-project>.vercel.app` (điền sau khi có, xem bước 3) |
| `SMTP_HOST` | `smtp-relay.brevo.com` (xem Bước 2b) |
| `SMTP_PORT` | `587` |
| `SMTP_USER` | email đăng ký Brevo |
| `SMTP_PASSWORD` | SMTP key của Brevo |
| `SMTP_FROM` | `STEG-SHIELD <email-cua-ban>` |
| `HF_MODEL_ID` | (tùy chọn) `user/phobert-stegshield` sau khi train xong |
| `HF_TOKEN` | (tùy chọn) token HuggingFace read |

3. Settings → Networking → **Generate Domain** → đây là `API_URL` (VD `https://steg-shield-api.up.railway.app`).

### Bước 2b: Email qua Brevo (miễn phí 300 mail/ngày)

1. Đăng ký [brevo.com](https://brevo.com) → SMTP & API → tạo SMTP key.
2. Điền `SMTP_*` ở trên. Chưa có Brevo → bỏ trống: hệ thống vẫn chạy, chỉ thiếu email (thông báo in-app vẫn hoạt động).

## Bước 3: Vercel (frontend) — ~10 phút

1. Đăng ký [vercel.com](https://vercel.com) bằng GitHub → Add New Project → import repo.
2. Root Directory = `frontend`. Environment Variables:

| Biến | Giá trị |
|---|---|
| `NEXT_PUBLIC_API_URL` | `API_URL` từ bước 2 (không có dấu `/` cuối) |
| `NEXT_PUBLIC_PILOT_SLUG` | `dvt-pilot` |

3. Deploy → lấy domain (VD `https://steg-shield.vercel.app`).
4. **Quay lại Railway** sửa `FRONTEND_URL` = domain Vercel (để CORS khớp) → Railway tự re-deploy.

## Bước 4: Seed trường thí điểm

Tạo 1 trường + 4 tài khoản (GVCN / Tổ tư vấn / BGH / admin) với mã bảo mật trường:

```bash
cd backend
pip install -r requirements.txt
python scripts/seed_pilot.py --slug dvt-pilot --secret-code "MA-BAO-MAT-TRUONG"
```

- Script in ra **mật khẩu 4 tài khoản đúng 1 lần** — lưu ngay vào trình quản lý mật khẩu.
- `kdf_salt` sinh tự động; mã bảo mật KHÔNG lưu đâu cả (chỉ có bcrypt của challenge).

## Bước 5: Kiểm chứng cuối (chạy trên prod — mục 3.3)

1. **Health**: mở `API_URL/` → JSON `status: healthy`.
2. **Login**: `DOMAIN/dashboard` → đăng nhập 1 tài khoản seed → vào được hàng đợi.
3. **Demo L4 <60s**: portal (`DOMAIN/secure-portal`) → nhập mã trường → viết nội dung L4 ("bị đánh, chảy máu") + đính ảnh → nộp → đo giờ email đến hộp BGH → dashboard decode đúng → "Phân tích AI" xác nhận L4.
4. **Zero-knowledge**: Supabase Table Editor → bảng `reports` → không cột plaintext nào; mở file trong bucket → chỉ thấy ảnh "bài tập".
5. **Phân quyền**: mở dashboard không đăng nhập → về login; đăng nhập gvcn xem báo cáo trường khác → 403 (cần 2 trường mới test đủ).
6. **Nâng cấp AI**: nộp pre-triage Cấp 1 → decode → Phân tích AI với nội dung L3 → thấy băng đỏ "AI đã NÂNG CẤP" + thông báo mới cho BGH.
7. **Panic**: `Ctrl+Shift+X` / `F1` ở bất kỳ trang → giao diện "Cổng học trực tuyến"; không tự tắt; thoát bằng combo lần nữa, vết portal bị xóa.
8. **Offline**: chế độ máy bay khi submit → thấy "Đã lưu — chờ có mạng"; bật lại mạng → tự gửi.
9. **Chống spam**: submit 11 lần trong 1 phút → lần 11 nhận lỗi 429.
10. **Ảnh rác**: submit ảnh PNG thường (không stego) qua API → dashboard decode báo "KHÔNG chứa dấu hiệu giấu tin SGSH", không crash.

## Environment Variables Summary

### Backend (Railway)
```
SECRET_KEY=            ENCRYPTION_KEY=
SUPABASE_URL=          SUPABASE_KEY=           # service_role
FRONTEND_URL=          # domain Vercel
SMTP_HOST=             SMTP_PORT=587
SMTP_USER=             SMTP_PASSWORD=          SMTP_FROM=
HF_MODEL_ID=           HF_TOKEN=               # tùy chọn (sau khi train)
```

### Frontend (Vercel)
```
NEXT_PUBLIC_API_URL=     NEXT_PUBLIC_PILOT_SLUG=dvt-pilot
```

## Troubleshooting

| Hiện tượng | Nguyên nhân thường gặp |
|---|---|
| `/` trả 500 | thiếu `SECRET_KEY`/`SUPABASE_*` → xem `railway logs` |
| Portal báo "Không tìm thấy trường" | chưa chạy `seed_pilot.py` hoặc sai slug |
| "Mã bảo mật không đúng" | mã khác lúc seed; mã bị đổi → phải seed lại trường mới |
| CORS lỗi trên prod | `FRONTEND_URL` chưa trùng domain Vercel (https, không có `/` cuối) |
| Không có email | thiếu `SMTP_*`; xem logs Brevo; kiểm tra thư mục spam |
| Ảnh decode lỗi "hash không khớp" | ảnh bị nén lại trên đường truyền — kiểm tra signed URL tải nguyên vẹn |
| Railway hết free | dùng Render/Fly với cùng Dockerfile ở `backend/` |

---

**Sau deploy xong: đặt lịch gửi 1 báo cáo test/ngày để Supabase free tier không bị nghỉ.**
