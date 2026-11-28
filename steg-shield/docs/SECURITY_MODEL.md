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
| **Mã bảo mật trường** | Chỉ người được trường ủy quyền (GVCN/TTV/BGH), truyền trực tiếp | Phái sinh khóa AES giải mã mọi báo cáo của trường |
| **Khóa AES-256** | Chỉ tồn tại trong RAM trình duyệt (sessionStorage xóa khi đóng/panic) | Mã hóa + giải mã từng báo cáo |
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
- **Rate limit**: submit 10/phút/IP; dò mã 5/phút/IP (chặn brute-force challenge).
- **Audit log**: login, view, analyze, update_status, feedback, verify_challenge,
  submit đều được ghi (kèm IP khi có).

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

## 6. Giới hạn đã biết (thông minh trung thực)

1. **Ai có mã bảo mật có toàn quyền đọc** lịch sử báo cáo trường — mô hình một
   khóa-per-trường đổi lấy tính đơn giản khi thí điểm. Đa khóa/theo-vai là
   lộ trình sau pilot.
2. **Metadata vẫn lộ pattern** (số lượng, tần suất, cấp độ) — không phải nội
   dung nhưng đủ để biết trường có sự cố. Giữ trong phạm vi BGH.
3. **Máy giáo viên là điểm yếu cuối**: mã nằm trong RAM trình duyệt khi đang
   giải mã; keylogger/máy cài sẵn sẽ thấy. Khuyến nghị chỉ dùng máy cá nhân.
4. **JWT không có revoke** trước hạn 24h — mất token giữa chừng phải chờ hết hạn
   (chấp nhận cho pilot; production cần denylist).
5. **LSB stego có thể bị phát hiện** bằng phân tích thống kê chuyên sâu — mục
   tiêu của hệ thống là **che mắt thường/duyệt thường lệ**, không phải chống
   phân tích pháp y chuyên dụng.
6. `service_role` là "thần chú tối thượng" ở backend — bảo vệ Railway env vars
   = bảo vệ toàn hệ thống (bật 2FA tài khoản Railway).

## 7. Checklist xoay khóa / sự cố

| Sự cố | Xử lý |
|---|---|
| Nghi lộ mã bảo mật | Seed trường mới (slug mới + mã mới), phổ biến lại mã; báo cáo cũ xem như đã công khai → xử lý theo quy trình |
| Lộ `SECRET_KEY` | Đổi biến Railway (JWT cũ tự chết), đăng xuất mọi thiết bị |
| Lộ `SUPABASE_KEY` | Settings → API → Reset service_role key, cập nhật Railway |
| Chuyển giao BGH khóa kỳ | Họp trực tiếp trao mã mới; không gửi qua mạng |
