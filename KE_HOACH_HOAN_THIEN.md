# STEG-SHIELD — Tổng quan hệ thống & Kế hoạch hoàn thiện
*Mục tiêu: Giải Nhất cuộc thi quốc tế Data for Life 2026 (Bộ Công an) — bài toán GDHT-08 "Phát hiện sớm bạo lực học đường"*
*Cập nhật: 13/09/2026*

---

## 1. Mô hình sản phẩm

**Không phải một website riêng lẻ.** STEG-SHIELD là nền tảng tập trung, mỗi trường chỉ cần 1 "điểm bí mật" trên website sẵn có:

```
Website thật của trường (giữ nguyên 99%)
│
├─ [Điểm bí mật] vùng vô hình / link ẩn / QR poster / tổ hợp phím
│      │ học sinh nhấn giữ 3 giây
│      ▼
PORTAL STEG-SHIELD (host tập trung, đa trường — portal.stegshield.vn/[school])
│  1. Mở ở màn hình NGỤY TRANG (giống trang học của chính trường đó)
│  2. Giao thức bảo mật cá nhân (mã phổ biến trong tiết sinh hoạt lớp)
│  3. Form báo cáo: tin nhắn + ảnh + ghi âm + mô tả (được ẩn danh)
│  4. MÃ HÓA AES-256 + GIẤU TIN LSB vào ảnh NGAY TRÊN THIẾT BỊ học sinh
│  5. Gửi đi dưới dạng "ảnh nộp bài tập" — server cũng không đọc được nội dung
│
├─ PANIC MODE (Ctrl+Shift+X / F1) → hoán đổi trang học tức thì, xóa history
│
└─ Nhận "Tín hiệu an toàn" → thoát sạch dấu vết
```

**Tích hợp vào trường — 3 mức (tăng dần độ đơn giản):**
- **A. Snippet 1 dòng:** `<script src="https://portal.stegshield.vn/embed.js" data-school="dvt" defer></script>` (embed.js ~3KB, chỉ tạo vùng kích hoạt vô hình)
- **B. Link ẩn HTML:** 1 thẻ `<a>` trong suốt 48×48px trỏ tới portal (không cần JS)
- **C. QR/URL bí mật:** từ poster Easter Egg, không đụng web trường

---

## 2. Hệ thống hoạt động như thế nào

### Luồng học sinh (người báo cáo)
1. Vào website trường như bình thường, không thấy gì bất thường
2. Kích hoạt điểm bí mật → portal mở ở **màn ngụy trang** → nhập mã bảo mật
3. Gửi bằng chứng: dán tin nhắn, chụp/tải ảnh, ghi âm, mô tả sự việc (chọn ẩn danh)
4. Trình duyệt tự mã hóa AES-GCM + nhúng LSB vào 1 ảnh phong cảnh → gửi "ảnh bài tập"
5. Backend giải mã (dùng khóa của trường), AI phân loại 4 cấp độ, tự động điều phối
6. Học sinh nhận "Tín hiệu an toàn" — biết báo cáo đã đến nơi
7. Mất mạng? Dữ liệu nằm mã hóa trong IndexedDB, tự gửi khi có lại mạng
8. Bất kỳ lúc nào bị áp sát → Panic mode ngay lập tức

### Luồng nhà trường (người xử lý)
1. Webmaster dán snippet vào web trường (onboarding 5 phút, nhận school_id + khóa riêng)
2. GVCN / Tổ tư vấn tâm lý / BGH đăng nhập dashboard theo vai trò
3. Nhận thông báo theo cấp độ: L1→GVCN, L2→TTVT, L3→GVCN+BGH, L4→BGH+CQ chức năng (email/SMS/push)
4. Người có quyền mới giải mã được bằng chứng (mỗi lần giải mã đều ghi audit log)
5. Xử lý workflow: xác nhận → hòa giải/can thiệp → giải quyết; có thể thăng cấp độ
6. Xác nhận đúng/sai → dữ liệu đưa vào vòng lặp để AI tự học lại (retrain)
7. Ban giám hiệu xem thống kê xu hướng, cảnh báo sớm theo lớp/khối

### Phân cấp xử lý (theo Nghị định 80/2017/NĐ-CP)
| Cấp | Màu | Loại | Điều phối |
|---|---|---|---|
| 1 | Xanh | Mâu thuẫn nhỏ | GVCN hòa giải |
| 2 | Vàng | Tẩy chay, nói xấu | Tổ tư vấn tâm lý |
| 3 | Cam | Đe dọa danh dự/sức khỏe | GVCN + BGH |
| 4 | Đỏ | Bạo lực vật lý | BGH + cơ quan chức năng |

---

## 3. Danh sách chức năng đầy đủ

### Phía học sinh (Portal)
- [x] Kích hoạt Easter Egg nhấn-giữ-3s (đang có, cần cấu hình theo trường)
- [x] Panic mode phím tắt (đang có — cần sửa: không tự tắt sau 5s, xóa history)
- [ ] Màn ngụy trang theo branding trường + mã bảo mật cá nhân
- [ ] Form báo cáo đa trường (đang có — cần gắn school_id)
- [ ] **Client-side stego: AES-GCM (WebCrypto) + LSB (Canvas) chạy trong trình duyệt**
- [ ] Offline-queue (IndexedDB + Service Worker)
- [ ] "Tín hiệu an toàn" sau khi gửi
- [ ] PWA cài được trên điện thoại

### Phía nhà trường (Dashboard) — XÂY MỚI TOÀN BỘ
- [ ] Đăng nhập JWT phân vai (GVCN / TTVT / BGH / Admin)
- [ ] Hàng đợi báo cáo theo cấp độ, lọc/tìm kiếm
- [ ] Giải mã bằng chứng có kiểm soát + watermark + audit log
- [ ] Workflow: xác nhận / giải quyết / thăng cấp
- [ ] Thông báo email (SMTP) + SMS (L4) + in-app (Supabase Realtime)
- [ ] Thống kê: xu hướng theo lớp/khối/thời gian, cảnh báo sớm
- [ ] Vòng lặp phản hồi AI (đánh dấu đúng/sai → hàng chờ retrain)

### AI Engine
- [x] Rule-based 4 cấp độ + 5 loại bạo lực (fallback)
- [x] Pipeline training PhoBERT + sinh data (ai_trainer.py)
- [ ] **Fine-tune PhoBERT thật: 3000+ mẫu (ViHSD/UIT + synthetic), F1 macro > 85%**
- [ ] Explainable AI: highlight từ/câu dẫn tới kết quả phân loại
- [ ] Trust-Score chống spam (chấm điểm độ tin cậy người báo cáo)

### Backend & Hạ tầng
- [x] API stego encode/decode, submit, analyze (khung FastAPI)
- [ ] **Khóa portal `/decode` cho đúng vai trò (NGHIÊM TRỌNG — hiện công khai)**
- [ ] Multi-tenant: school_id toàn hệ thống, per-school keypair, trang onboarding
- [ ] PostgreSQL (Supabase): users, schools, reports, evidence, dispatch, audit_logs
- [ ] JWT auth đầy đủ, rate limit (slowapi), trust-score
- [ ] embed.js (3KB) cho web trường
- [ ] CI/CD, monitoring (Sentry), deploy (backend Railway / frontend Vercel)

---

## 4. Kế hoạch công việc

### P0 — Sống còn (13/9 → 27/9)
| # | Việc | Tiêu chí xong |
|---|---|---|
| 1 | Portal đa trường `/[school]`: ngụy trang + mã bảo mật + branding | Mở portal trường A không lộ giao diện trường B |
| 2 | Client-side stego trong portal | Ảnh gửi đi giải mã đúng bằng khóa trường; server không thấy nội dung |
| 3 | Khóa `/decode` + JWT role guard | Gọi API không token → 401; học sinh không giải mã được |
| 4 | DB Supabase + audit log | Báo cáo tồn tại sau restart; log ai giải mã khi nào |
| 5 | Fix tooltip lộ portal + panic mode | Không còn gợi ý công khai; panic giữ đến khi chủ động thoát |
| 6 | Train PhoBERT (chạy song song) | F1 macro > 85%, có confusion matrix đưa vào hồ sơ |

### P1 — Hoàn thiện (28/9 → 25/10, đúng vòng MVP của cuộc thi)
| # | Việc |
|---|---|
| 7 | Dashboard nhà trường (hàng đợi, giải mã, workflow) |
| 8 | Thông báo thật: email + SMS L4 + in-app |
| 9 | Vòng lặp phản hồi AI |
| 10 | Offline-queue + Trust-Score + rate limit |
| 11 | embed.js + trang onboarding webmaster |
| 12 | Deploy thật: portal + dashboard + API online |

### P2 — Điểm nhấn thi (tháng 11, trước triển lãm)
- Explainable AI, PWA, thống kê cảnh báo sớm, monitoring
- **Pilot thật tại THPT Dương Văn Thì** — thu số liệu thực tế
- Kịch bản demo 5 phút: kích hoạt → panic → nộp "ảnh bài tập" → dashboard giải mã → AI L4 → cảnh báo BGH

### Việc cuộc thi (chạy song song, KHẨN)
- [ ] **Hỏi BTC về điều khoản "sản phẩm chưa từng đạt giải"** (STEG-SHIELD đã giải Nhất quốc gia 2026) — trước khi nộp hồ sơ
- [ ] Nộp hồ sơ trước 20/9: chọn bài toán GDHT-08 + đề xuất + cam kết + video giới thiệu
- [ ] Đội 3–10 thành viên (tạo trên dataforlife.vn/tham-gia-cuoc-thi)

---

## 5. 5 vũ khí thắng giải
1. **Zero-knowledge privacy** — bằng chứng không thể đọc, kể cả chiếm được server
2. **Chứng cứ hợp pháp** — hash SHA-256 + audit trail → dùng được trong xử lý hành chính
3. **AI giải thích được + tự học** — phân loại có lý do, giáo viên dạy lại AI
4. **Pilot thật** — số liệu thực địa từ chính trường mình
5. **Câu chuyện người trong cuộc** — học sinh xây cho học sinh, giải Nhất quốc gia 2026
