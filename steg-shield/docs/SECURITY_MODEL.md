# STEG-SHIELD 2.0 — Mô hình bảo mật

> Tài liệu dùng khi họp trường / bảo quản lý trước Ban tổ chức. Mô tả chính xác
> cái gì được mã hóa ở đâu, ai giữ khóa gì, và những giới hạn đã biết.

## 1. Nguyên tắc trung tâm: Zero-Knowledge

Server **không bao giờ** thấy nội dung báo cáo ở dạng bản rõ:

```
[Máy học sinh]                     [Server]                      [Máy giáo viên]
mô tả + tin nhắn + ảnh             chỉ nhận:                     tải ảnh → tự giải mã
   │                               • ảnh PNG stego                 │ (cần mã bảo mật)
   ▼                               • SHA-256 của ảnh               ▼
AES-256-GCM mã hóa                 • metadata (cấp độ sơ bộ,      xem bằng chứng +
   │                                 số mục, thời gian)            phân tích AI
   ▼                               không cóplaintext nào
LSB giấu vào ảnh thường
```

- Bảng `reports` trong database **không có cột nội dung** — chỉ `storage_path`,
  `image_sha256`, cấp độ, trạng thái.
- Bucket Storage `evidence-images` là **riêng tư** (private); truy cập duy nhất
  qua **signed URL 10 phút**, mỗi lần cấp URL đều ghi audit log.

## 2. Khóa và bí mật — ai giữ gì?

| Bí mật | Ai giữ | Dùng làm gì |
|---|---|---|
| **Mã bảo mật trường** | Chỉ người được trường ủy quyền (GVCN/TTV/BGH), truyền trực tiếp | Phái sinh khóa AES giải mã báo cáo nội bộ trường (scope `SCHOOL`) |
| **Khóa AES-256** | Chỉ tồn tại trong RAM trình duyệt (xóa khi khóa/đóng/panic) | Mã hóa + giải mã từng báo cáo |
| **Khóa công khai Sở GD&ĐT** (`app/keys/doet_public.pem` / env `DOET_PUBLIC_KEY_PEM`) | Công khai (`GET /api/v1/doet/public-key`, commit repo) | Bọc khóa AES ngẫu nhiên bằng **RSA-2048-OAEP(SHA-256)** cho hồ sơ vượt cấp (scope `DOET`) |
| **Khóa riêng Sở GD&ĐT** (`demo-kit/doet_private.pem`) | **Chỉ máy Thanh tra Sở GD&ĐT** (`.gitignore`, nằm ngoài `backend/` nên không ship lên Render) | Giải bọc `wrapped_key` trong RAM trình duyệt khi Thanh tra Sở mở hồ sơ vượt cấp |
| `kdf_salt` | Công khai (mỗi trường 1 giá trị riêng) | Tham số PBKDF2 — không phải bí mật |
| `SECRET_KEY` | Backend (Railway env) | Ký JWT phiên đăng nhập dashboard |
| `SUPABASE_KEY` (service_role) | Chỉ backend | Truy cập DB/storage, bỏ qua RLS |
| `secret_challenge_hash` | Backend DB (bcrypt) | Xác minh mã bảo mật **mà không biết mã** |

### Xác minh mã không lộ mã (SecretGate)

```
client: AES key = PBKDF2-SHA256(mã bảo mật, kdf_salt, 150_000 vòng)
        challenge = SHA-256(key)          ← gửi lên server
server: bcrypt.checkpw(challenge, secret_challenge_hash)
```

Server chỉ so kết quả băm — không thể khôi phục mã từ challenge (SHA-256 một
chiều) và không thể khôi phục khóa AES từ mã (PBKDF2 một chiều).

### Phá vỡ điều gì thì hệ thống sụp?

- **Lộ mã bảo mật trường** → đọc được mọi báo cáo hiện tại của trường. Đây là
  tài sản số 1, chỉ trao trực tiếp.
- Lộ `SUPABASE_KEY` → xem được ảnh stego (nhưng không đọc được nội dung nếu
  không có mã) và metadata. Phải xoay ngay trong Supabase.
- Lộ `SECRET_KEY` → giả JWT đăng nhập dashboard (không đọc được nội dung báo
  cáo vẫn cần mã). Phải xoay ngay.

## 3. Luồng xác thực & phân quyền

- **Học sinh**: không tài khoản, không token. Submit cần: đúng trường + đúng
  challenge của mã bảo mật + SHA-256 khớp ảnh (chống thay đổi trên đường truyền).
- **Giáo viên/BGH**: JWT HS256 hạn 24h, claims `school_id` + `role`. Mọi route
  dashboard đều 401 khi thiếu token, 403 khi xem báo cáo trường khác.
- **Rate limit**: submit **10/phút/IP** + **30/ngày/IP** (`daily_limiter` — chống spam báo động giả kiểu Daily Salted IP Rate-Limiting kết hợp fingerprint muối IP+UA trong `trust.py`); dò mã 5/phút/IP (chặn brute-force challenge). Cả endpoint v1 (`/api/v1/reports/submit`) và legacy (`/api/reports/submit`) đều bắt buộc `challenge` + áp đủ 2 lớp rate-limit.
- **Audit log**: login, view, analyze, update_status, feedback, verify_challenge, submit, doet_list, doet_view, doet_image_download, decrypt-request đều được ghi (kèm IP khi có).

### 3.1 Kênh vượt cấp Sở GD&ĐT (Hybrid RSA-OAEP — LIVE từ 07/12/2026)

Khi học sinh chọn **"Vượt cấp — Sở GD&ĐT (tố cáo cán bộ/giáo viên/BGH)"** (`recipient_scope = "DOET"`):
1. Trình duyệt tải khóa công khai RSA-2048 của Sở từ `GET /api/v1/doet/public-key`.
2. Sinh **khóa AES-256 ngẫu nhiên mới** (KHÔNG phái sinh từ mã bảo mật trường) để mã hóa payload + giấu vào ảnh stego (`SGSH` LSB).
3. Bọc khóa AES ngẫu nhiên bằng **RSA-2048-OAEP(SHA-256)** tạo `wrapped_key` gửi lên `POST /api/v1/reports/submit`. Mã bảo mật trường chỉ dùng tính `challenge` chứng minh học sinh thuộc trường đó, không giải được nội dung.
4. Backend ép `target_class = "VUOT-CAP"` (chống truy tìm lớp để trả đũa), chỉ điều phối thông báo trung tính tới `SO_GDDT` (**không gửi email/SMS về trường** để tránh báo động người bị tố).
5. BGH trường thấy dòng metadata + mốc SLA trên bảng nhưng `list_reports` **không trả `wrapped_key`**; mọi gọi `decrypt-request` hoặc `GET /api/v1/reports/{id}` trả `403`.
6. Thanh tra Sở (`SO_GDDT`) bị chặn `403` trên legacy `GET /api/reports` (bảo toàn metadata-only cho việc nội bộ trường), chỉ truy cập hồ sơ vượt cấp qua `/api/v1/doet/reports`, `/api/v1/doet/reports/{id}` và `/api/v1/doet/reports/{id}/image` (JWT xác thực), rồi nạp `doet_private.pem` trong RAM trình duyệt để giải mã độc lập.

### 3.2 Cờ khẩn cấp (Boolean định tuyến, giữ nguyên Zero-Knowledge)

Nút **"Em đang gặp nguy hiểm ngay lúc này"** gửi cờ boolean `emergency: true` ở tầng metadata (KHÔNG gửi nội dung bản rõ):
- Scope `SCHOOL` (cả legacy lẫn v1): kích hoạt ngay điều phối **Cấp 4** (`dispatch_report(..., level=4)`) và rút ngắn hạn SLA về **2 giờ** (trừ thiết bị đang bị shadow-ban do spam).
- Scope `DOET`: rút SLA về **2 giờ**, chỉ báo Thanh tra Sở (không gửi SMS/email về trường).

### 3.3 Phiên mở khóa BGH thuần RAM (15 phút idle)

Trên `giao-vien.html`, BGH nhập 2 lớp (Mã bảo mật trường + Mật khẩu cấp 2) một lần qua modal thương hiệu; giá trị chỉ giữ trong biến module JS (RAM thuần, không ghi `sessionStorage`/`localStorage`), tự xóa sau **15 phút** không thao tác hoặc khi bấm **"Khóa ngay"**. Mỗi hồ sơ mở vẫn gọi `POST /api/reports/{id}/decrypt-request` riêng để bảo toàn Audit Trail; endpoint này **không trả RSA private key PEM** về client (chỉ giải để xác minh mật khẩu cấp 2 phía server).

## 4. Steganography (SGSH container)

- Ảnh cover: PNG 1200×900 sinh trước (trang bài tập / thời khóa biểu / ghi chú).
- Container: magic `SGSH` + 4 byte độ dài + ciphertext, nhúng LSB-first vào kênh
  R,G,B, alpha khóa 255 → ảnh đầu ra nhìn bằng mắt giống hệt cover, JPEG vẫn
  mở bình thường.
- Chỉ PNG giữ nguyên LSB: server từ chối file không phải PNG; ảnh bằng chứng
  được nén ≤720px JPEG **trước khi** nhúng để vừa dung lượng (~405 KB).
- Ảnh không chứa `SGSH` → dashboard báo rõ "không chứa dấu hiệu giấu tin",
  không bao giờ đoán mò.

## 5. Bảo vệ thêm khi có panic mode (phía máy giáo viên)

`Ctrl+Shift+X` / `F1` trên **mọi trang**: chuyển tức thì sang giao diện "Cổng
học trực tuyến", đồng thời xóa vết — `sessionStorage` portal, thay đường dẫn và
tiêu đề tab. Không tự tắt (sửa bug bản 1.0 tự tắt sau 5 giây); thoát bằng đúng
tổ hợp phím.

## 6. Giới hạn đã biết & Điểm đánh đổi còn lại (thông minh trung thực)

1. **Khóa chia sẻ cấp trường (scope `SCHOOL`)**: ai có mã bảo mật trường đọc được lịch sử báo cáo nội bộ trường — đánh đổi lấy sự đơn giản khi thí điểm. Đã tách hoàn toàn nhóm nhạy cảm nhất (tố cáo cán bộ/giáo viên/BGH) sang **Kênh vượt cấp Hybrid RSA-OAEP** (LIVE từ 07/12/2026); mở rộng RSA-OAEP cho toàn bộ báo cáo trường là bước tiếp theo sau thí điểm.
2. **Metadata vẫn lộ pattern** (số lượng, tần suất, cấp độ) — không phải nội
   dung nhưng đủ để biết trường có sự cố. Giữ trong phạm vi BGH và Sở (metadata-only).
3. **Máy giáo viên là điểm yếu cuối**: mã nằm trong RAM trình duyệt khi đang
   giải mã (tự xóa sau 15 phút idle); keylogger/máy cài sẵn sẽ thấy. Khuyến nghị chỉ dùng máy cá nhân.
4. **JWT không có revoke** trước hạn 24h — mất token giữa chừng phải chờ hết hạn
   (chấp nhận cho pilot; production cần denylist).
5. **LSB stego có thể bị phát hiện** bằng phân tích thống kê chuyên sâu — mục
   tiêu của hệ thống là **che mắt thường/duyệt thường lệ** (đã bổ sung tùy chọn nhúng vào ảnh vở bài thật của học sinh và xáo trộn ngẫu nhiên ảnh bài tập mẫu), không phải chống phân tích pháp y chuyên dụng.
6. `service_role` là "thần chú tối thượng" ở backend — bảo vệ biến môi trường server = bảo vệ toàn hệ thống (bật 2FA).
7. **Mount tĩnh `/storage` và `signed_url` `/api/files` (nợ kỹ thuật sẵn có trước đợt 07/12)**: trên bản SQLite/local, thư mục `app/storage` được mount tĩnh `/storage` (đường dẫn chứa UUID khó đoán, ảnh chỉ mang ciphertext AES-256-GCM nên không đọc được nội dung khi không có khóa), còn route stub `/api/files/{path}` chưa mở rộng phục vụ file cục bộ. Riêng **kênh vượt cấp Sở GD&ĐT (mới)** lưu ảnh ngoài mount tĩnh và phục vụ duy nhất qua `GET /api/v1/doet/reports/{id}/image` có xác thực JWT `SO_GDDT` + audit log.

## 7. Checklist xoay khóa / sự cố

| Sự cố | Xử lý |
|---|---|
| Nghi lộ mã bảo mật | Seed trường mới (slug mới + mã mới), phổ biến lại mã; báo cáo cũ xem như đã công khai → xử lý theo quy trình |
| Lộ `SECRET_KEY` | Đổi biến Railway (JWT cũ tự chết), đăng xuất mọi thiết bị |
| Lộ `SUPABASE_KEY` | Settings → API → Reset service_role key, cập nhật Railway |
| Chuyển giao BGH khóa kỳ | Họp trực tiếp trao mã mới; không gửi qua mạng |
