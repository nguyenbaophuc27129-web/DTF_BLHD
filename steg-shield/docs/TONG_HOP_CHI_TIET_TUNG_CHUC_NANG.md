# TỔNG HỢP CHI TIẾT TỪNG CHỨC NĂNG HỆ THỐNG STEG-SHIELD 2.0
> **Bản chuẩn hóa & kiểm thử toàn diện lần cuối — Ngày 09/12/2026**  
> **Đơn vị thí điểm:** Trường THPT Dương Văn Thì (161 Lã Xuân Oai, P. Tăng Nhơn Phú, TP. Thủ Đức, TP.HCM)  
> **Địa chỉ triển khai thật (Production):**  
> - Giao diện (Firebase Hosting): `https://steg-shield.web.app`  
> - Máy chủ API (Render): `https://steg-shield-api.onrender.com`  
> - Mã nguồn commit kiểm thử: `7d1e3c4` (nhánh `main`)

---

## MỤC LỤC NHANH
1. [Tổng quan kiến trúc & Căn cứ pháp lý](#1-tổng-quan-kiến-trúc--căn-cứ-pháp-lý)
2. [Cụm chức năng 1 — Cổng Đăng Nhập Đa Vai Trò & Kích Hoạt Kín (`trang-chu.html`)](#2-cụm-chức-năng-1--cổng-đăng-nhập-đa-vai-trò--kích-hoạt-kín-trang-chuhtml)
3. [Cụm chức năng 2 — Cổng Học Tập Ngụy Trang & Chế Độ Giáo Viên (`cong-hoc-tap.html`)](#3-cụm-chức-năng-2--cổng-học-tập-ngụy-trang--chế-độ-giáo-viên-cong-hoc-taphtml)
4. [Cụm chức năng 3 — Phiếu Ẩn Danh Zero-Knowledge & SOS 3 Giây (`khao-sat.html`)](#4-cụm-chức-năng-3--phiếu-ẩn-danh-zero-knowledge--sos-3-giây-khao-sathtml)
5. [Cụm chức năng 4 — Nút Báo Động Kín 1 Chạm Áp Sát 100% (`sos.html`)](#5-cụm-chức-năng-4--nút-báo-động-kín-1-chạm-áp-sát-100-soshtml)
6. [Cụm chức năng 5 — Bảng Điều Phối An Toàn Học Đường & Chuông PCCC (`giao-vien.html`)](#6-cụm-chức-năng-5--bảng-điều-phối-an-toàn-học-đường--chuông-pccc-giao-vienhtml)
7. [Cụm chức năng 6 — Cổng Giám Sát Liên Trường Sở GD&ĐT (`so-giao-duc.html`)](#7-cụm-chức-năng-6--cổng-giám-sát-liên-trường-sở-gdđt-so-giao-duchtml)
8. [Cụm chức năng 7 — Cổng Thông Tin Phụ Huynh (`phu-huynh.html`)](#8-cụm-chức-năng-7--cổng-thông-tin-phụ-huynh-phu-huynhhtml)
9. [Cụm chức năng 8 — Ứng Dụng Next.js 14 Mở Rộng (12 Route), `embed.js` & PWA](#9-cụm-chức-năng-8--ứng-dụng-nextjs-14-mở-rộng-12-route-embedjs--pwa)
10. [Cụm chức năng 9 — Lõi Mật Mã Zero-Knowledge, Giấu Tin LSB & Chống Spam](#10-cụm-chức-năng-9--lõi-mật-mã-zero-knowledge-giấu-tin-lsb--chống-spam)
11. [Cụm chức năng 10 — PhoBERT AI, Time-Lock Escrow SLA, Điều Phối & Truy Vết 2 Chiều](#11-cụm-chức-năng-10--phobert-ai-time-lock-escrow-sla-điều-phối--truy-vết-2-chiều)
12. [Danh mục đầy đủ 9 Bảng CSDL Quan Hệ & 54 Endpoint API Backend](#12-danh-mục-đầy-đủ-9-bảng-csdl-quan-hệ--54-endpoint-api-backend)
13. [Bộ tài khoản trải nghiệm & Kịch bản trình diễn Hội đồng Giám khảo](#13-bộ-tài-khoản-trải-nghiệm--kịch-bản-trình-diễn-hội-đồng-giám-khảo)
14. [Kết quả kiểm thử toàn diện lần cuối (09/12/2026)](#14-kết-quả-kiểm-thử-toàn-diện-lần-cuối-09122026)

---

## 1. TỔNG QUAN KIẾN TRÚC & CĂN CỨ PHÁP LÝ

### 1.1. Hai mục tiêu lõi & nguyên tắc tách kênh
- **Bảo toàn bằng chứng gốc nguyên vẹn (Nhánh 2 — Két sắt bằng chứng):** Lời khai, ảnh chụp thương tích/tin nhắn đe dọa được mã hóa đầu cuối **AES-256-GCM** ngay trên thiết bị học sinh, nhúng **LSB** vào ảnh bài tập PNG kèm mã băm **SHA-256** (chống giả mạo, máy chủ mù 100%). Chỉ Ban Giám hiệu có đủ 2 lớp khóa mới mở được để xử lý kỷ luật đúng người – đúng việc.
- **Báo động kịp thời như chuông PCCC (Nhánh 1 — Chuông báo cháy đa điểm):** Tín hiệu khẩn cấp Cấp 3–4 / SOS tách khỏi két sắt bằng chứng, phát đồng loạt trong **< 0,5 giây (SSE)** đến điện thoại BGH, QLHS/Giám thị trực ban, Tổ Tư vấn và màn hình phòng Bảo vệ (hoạt động **kể cả khi chưa đăng nhập**) — chỉ mang tọa độ khu vực và mức báo động, **không lộ danh tính hay nội dung mật**.

### 1.2. Chuẩn mực pháp lý đã tích hợp thẳng vào quy trình phần mềm
| Văn bản pháp lý | Quy định áp dụng trong STEG-SHIELD 2.0 |
|---|---|
| **Khoản 3 Điều 6 Nghị định 80/2017/NĐ-CP** | 100% tin báo bạo lực học đường ban đầu đi đúng tuyến về Ban Giám hiệu nhà trường xử lý tại chỗ (không vượt cấp gây rối loạn quản lý). |
| **Điều 31 Nghị định 56/2017/NĐ-CP** | Khẩn cấp bảo vệ trẻ em ≤ 12 giờ; hoàn tất đánh giá nguy cơ & kế hoạch can thiệp ≤ **48 giờ (2 ngày)**. Quá 48 giờ tự động bật báo động đỏ lên Sở GD&ĐT. |
| **Nghị định 13/2023/NĐ-CP** | Nguyên tắc tối thiểu hóa dữ liệu cá nhân: Cấp Sở chỉ giám sát Bản đồ nhiệt & chỉ số SLA (Metadata-only), bị chặn `403` khi truy cập danh sách phiếu thường. |
| **Điều 18 Luật Tố cáo 2018** | Ngoại lệ duy nhất đúng luật khi người bị tố cáo là chính Hiệu trưởng/BGH: thẩm quyền thuộc Giám đốc Sở GD&ĐT, mã hóa lai `RSA-2048-OAEP + AES-256-GCM`, trường bị chặn `403`. |
| **Nghị định 30/2020/NĐ-CP (Phụ lục I)** | Toàn bộ Công văn khẩn & Báo cáo xuất từ Cổng Sở tuân thủ tuyệt đối thể thức A4, phông `Times New Roman`, quốc hiệu – tiêu ngữ, đường kẻ ngang, `V/v`, dấu đỏ `KHẨN`, kết thúc `./.`. |
| **Công văn 3147/BGDĐT-HSSV & Quy chế 02/QCPH-CATP-SGDĐT** | Giám sát liên ngành dữ liệu chậm trễ & phiếu chuyển hồ sơ sang Công an TP.HCM (`PA03`) / Tổng đài Quốc gia `111`. |

---

## 2. CỤM CHỨC NĂNG 1 — CỔNG ĐĂNG NHẬP ĐA VAI TRÒ & KÍCH HOẠT KÍN (`trang-chu.html`)
*Đường dẫn live: `https://steg-shield.web.app/trang-chu.html` (file: `frontend/public/trang-chu.html`)*

1. **Hiển thị nhận diện trường học thí điểm:** Logo tròn `DVT`, tên chuẩn **TRƯỜNG THPT DƯƠNG VĂN THÌ**, địa chỉ `161 Lã Xuân Oai, P. Tăng Nhơn Phú, TP. Thủ Đức`, số điện thoại trường `028 2250 8887`.
2. **Bộ chuyển 4 nhóm vai trò đăng nhập:**
   - `Học sinh` → tự động điều hướng sang `cong-hoc-tap.html`.
   - `Cán bộ` (BGH / GVCN / GV / QLHS / TTL) → `BGH`/`GVCN`/`QLHS`/`TTL` sang `giao-vien.html`, `GV` sang `cong-hoc-tap.html`.
   - `Phụ huynh` (đăng nhập bằng SĐT) → sang `phu-huynh.html`.
   - `Quản lý` (Sở GD&ĐT / Admin Hệ thống) → sang `so-giao-duc.html`.
3. **Thanh tài khoản trải nghiệm nhanh cho Hội đồng Giám khảo:** Gắn nhãn rõ `[Tài khoản trải nghiệm nhanh dành cho Hội đồng Giám khảo]`, có đầy đủ nút điền nhanh cho cả 4 vai trò (không lộ mật khẩu thật ngoài mục đích demo đánh giá).
4. **Xác thực JWT thật (`POST /api/auth/login`):** Lưu `steg_token` (JWT HS256) và `steg_user`, ghi Audit Trail trên máy chủ.
5. **Mở Chế độ Vô hình ngay ngoài màn hình đăng nhập (Nhấn giữ logo `DVT` 3 giây):**
   - Hiện đếm ngược xanh nhẹ `3s → 2s → 1s`, sau 3 giây mở thẳng `khao-sat.html?school=DVT&anon=1`.
   - Dành cho học sinh dùng máy thư viện hoặc điện thoại bạn bè mà **không cần đăng nhập tài khoản thật** → triệt tiêu hoàn toàn rào cản tâm lý sợ bị lộ danh tính.
6. **Báo động kín 1 giây khi bị áp sát 100% (Chạm nhanh 3 lần logo `DVT` trong < 950ms HOẶC nhấn phím `F9`):**
   - Tự động gửi `POST /api/v1/pccc/sos-instant` với cờ `keepalive: true` và chống bấm đúp (cooldown 8s).
   - **Tuyệt đối không đổi màn hình, không hiện popup đỏ** để kẻ áp sát đứng cạnh không phát hiện; chỉ rung nhẹ `50ms-40ms-50ms` và nháy chấm xanh `8px` ở góc logo trong `1,4 giây`.
7. **Hướng dẫn quên mật khẩu bằng Modal thương hiệu:** Dùng `StegModal.alert()` (`assets/ui.js`), không dùng `alert()` thô của trình duyệt.

---

## 3. CỤM CHỨC NĂNG 2 — CỔNG HỌC TẬP NGỤY TRANG & CHẾ ĐỘ GIÁO VIÊN (`cong-hoc-tap.html`)
*Đường dẫn live: `https://steg-shield.web.app/cong-hoc-tap.html` (file: `frontend/public/cong-hoc-tap.html`)*

### 3.1. 9 Phân hệ Cổng học tập thật (Ngụy trang lớp vỏ K12Online)
1. **Tổng quan (`home`):** Lời chào theo khung giờ (sáng/chiều/tối), ngày tiếng Việt, danh sách bài tập sắp đến hạn và thời khóa biểu hôm nay.
2. **Lịch học (`sched`):** Bảng thời khóa biểu Thứ 2 → Thứ 6 theo lớp của học sinh.
3. **Bài kiểm tra (`quiz`):** Bài kiểm tra trắc nghiệm Toán 11 (5 câu *Cấp số cộng*), chọn đáp án, xác nhận nộp bằng `StegModal.confirm()`, chấm điểm tự động thang 10, tô xanh câu đúng / đỏ câu sai, nút `Làm lại để luyện tập`.
4. **Bài tập về nhà (`hw`):** Danh sách bài tập thật đồng bộ từ SQL (`GET /api/posts`) kèm fallback mẫu khi offline; mục *Nộp bài tập: Cấp số cộng* là trang đệm dẫn vào cổng ẩn.
5. **Học liệu số (`lib`):** 4 bài giảng môn Toán, Ngữ văn, Tiếng Anh, Vật lý (có trình đọc chi tiết công thức & nút quay lại).
6. **Thông báo (`news`):** Thông báo của nhà trường/GVCN tải thật từ API hoặc fallback mẫu.
7. **Kết quả học tập (`grade`):** Bảng điểm 11 môn học kỳ I, tự tính điểm trung bình, xếp loại học lực/hạnh kiểm/chuyên cần.
8. **Cài đặt tài khoản (`acc`):** Hiển thị thông tin cá nhân, lớp, năm học và nút Đăng xuất.
9. **Trợ giúp và hỗ trợ (`help`):** Số điện thoại trường, địa chỉ, đường dây nóng **Tổng đài Quốc gia Bảo vệ Trẻ em 111 (24/7)** và hướng dẫn liên hệ GVCN.

### 3.2. Chế độ Giáo viên quản trị nội dung học tập (CRUD thật)
- Khi đăng nhập bằng vai `GV`, `GVCN`, `BGH`, `SUPER_ADMIN`: hiện thanh **Chế độ giáo viên**, cho phép **Đăng bài mới** (`POST /api/posts`), **Sửa bài** (`PATCH /api/posts/{id}`), **Xóa bài** (`DELETE /api/posts/{id}` với xác nhận `StegModal.confirm()`), chọn loại bài (`Bài tập`, `Bài giảng`, `Học liệu`, `Thông báo`), lớp đích (`Toàn trường` hoặc từng lớp cụ thể), hạn nộp và link đính kèm. Toàn bộ dữ liệu qua hàm `esc()` chống XSS.

### 3.3. Cơ chế mở Cổng ẩn, Cách ly danh tính & Thoát hiểm Panic Mode
1. **4 cách mở Chế độ Vô hình (`go('gate')`):**
   - Hover chuột lên thẻ đề bài *Cấp số cộng* **10 giây** (trên máy tính).
   - Chạm giữ nút `Nộp bài` **3 giây** (trên điện thoại).
   - Nhấn giữ logo `DVT` hoặc ảnh đại diện góc phải **2 giây** ở bất kỳ trang nào.
   - Truy cập trực tiếp bằng mã QR / đường dẫn `#nop-bai`.
2. **Cách ly tâm lý & kỹ thuật 100% khi vào Chế độ Vô hình:**
   - Hiện ngay banner xanh lá nổi bật: **`🛡️ Chế độ Vô hình đã kích hoạt: Đã ngắt kết nối khỏi tài khoản [Tên HS] — Không lưu User ID, không lưu IP.`**
   - Tự động che tên thật & lớp ở góc phải màn hình thành **`🛡️ Chế độ Vô hình · Đã ngắt kết nối tài khoản · Không lưu ID`**.
   - Nhúng phiếu ẩn danh `khao-sat.html?school=DVT` trong `<iframe>` với `sandbox="allow-scripts allow-forms allow-same-origin"` và `referrerpolicy="no-referrer"` (không truyền bất kỳ token hay định danh học sinh nào).
3. **Panic Mode (< 0,1 giây):** Nhấn **`Ctrl+Shift+X`** hoặc nhấn đúp **`Esc`** (hoặc bấm nút Đóng trong iframe) lập tức thoát cổng ẩn về trang đề bài Toán 11 và xóa sạch dấu vết URL bằng `history.replaceState`.
4. **Báo động kín áp sát 100%:** Chạm nhanh **3 lần logo `DVT`** (< 950ms) hoặc nhấn phím **`F9`** bắn `POST /api/v1/pccc/sos-instant` ngay lập tức mà **không rời màn hình bài học** (chỉ rung 50ms + chấm xanh trên logo).

---

## 4. CỤM CHỨC NĂNG 3 — PHIẾU ẨN DANH ZERO-KNOWLEDGE & SOS 3 GIÂY (`khao-sat.html`)
*Đường dẫn live: `https://steg-shield.web.app/khao-sat.html?school=DVT&anon=1` (file: `frontend/public/khao-sat.html`)*

1. **Dải thông báo an tâm tâm lý & tính linh hoạt (góp ý của PHT):**
   - Khi mở độc lập (`?anon=1`): hiện banner xanh *"Chế độ Vô hình đã kích hoạt: Hoạt động độc lập không cần đăng nhập tài khoản — Không lưu User ID, không lưu IP"*.
   - Phụ đề nhấn mạnh: *"Không cần cài đặt ứng dụng · Hỗ trợ ngụy trang tại lớp hoặc gửi bảo mật từ nhà"*.
2. **Chế độ 1 — `🚨 BÁO ĐỘNG KHẨN (SOS 3 GIÂY)` (Không cần gõ chữ, thao tác ~5 giây):**
   - **Chạm 1:** Chọn vị trí đang xảy ra sự việc trên lưới 6 điểm nóng (`Nhà vệ sinh khu B`, `Cầu thang / Hành lang`, `Sân sau / Khu thể dục`, `Cổng trường`, `Phòng học / Lớp học`, `Căn tin / Thư viện`) + tùy chọn tình huống (`Sắp đánh nhau / Bị vây`, `Đang bị đe dọa / Khống chế`, `Bạn bị đánh — báo thay`, `Khủng hoảng tâm lý khẩn`).
   - **Chạm 2:** Bấm **`🚨 PHÁT BÁO ĐỘNG PCCC NGAY (TỰ BẬT PANIC MODE)`** → tự mã hóa gói tin SOS bằng AES-256-GCM, nhúng LSB vào ảnh bài tập, gửi `POST /api/reports/submit` (`emergency: true`, `severity_level: 4`, `location`), kích hoạt **SSE chuông PCCC tức thời** tới máy thầy cô, rồi tự lập tức nhảy về **đề bài Toán ngụy trang (< 0,1s)**.
3. **Chế độ 2 — `📝 Báo cáo chi tiết (Có bằng chứng)`:**
   - **Khóa bảo mật trường:** Nhập mã bảo mật trường (demo: `MA-BAO-MAT-2026`). Trình duyệt tải `kdf_salt` công khai từ `GET /api/v1/schools/{slug}/public`, phái sinh khóa 256-bit bằng `PBKDF2-HMAC-SHA256` (150.000 vòng), tính `challenge = SHA-256(keyBits)` và xác minh qua `POST /api/v1/schools/{slug}/verify-challenge` mà **không bao giờ gửi mã gốc lên server**.
   - **Câu 1 (Dấu hiệu & Lớp):** Chọn nhiều dấu hiệu BLHĐ/tâm lý (6 nút) và chọn lớp học (10A1–12A4).
   - **Câu 2 (Thông tin liên quan):** Chọn đối tượng (`Bản thân em` / `Một bạn của em` / `Em nghe kể lại`), địa điểm, mức độ nghiêm trọng 1–4, và nút cờ **`Cần can thiệp hỗ trợ khẩn cấp`** (`emergency: true` → định tuyến L4 + SLA 2 giờ + bắn chuông PCCC).
   - **Câu 3 (Nội dung & Bằng chứng đính kèm):**
     - Nhập lời khai chi tiết (tối đa 500 ký tự, có bộ đếm thời gian thực).
     - Đính kèm tối đa **2 ảnh bằng chứng** (tự động nén JPEG client-side `maxDim=420, quality=0.55` bằng `<canvas>` để vừa dung lượng LSB mà vẫn rõ chi tiết).
     - **Chọn Ảnh bìa ngụy trang (2 chế độ):**
       1. *Ảnh bài tập mẫu (mặc định):* Hàm `buildCoverImageData()` tự vẽ tờ bài tập Toán 640×480 và **ngẫu nhiên hóa ngày tháng, $u_1$, công sai $d$, số bài** mỗi lần nộp (tránh tạo ảnh mẫu tĩnh giống hệt nhau).
       2. *Ảnh bài làm thật của em 📷:* Chụp trực tiếp bằng camera (`capture="environment"`) hoặc chọn ảnh vở thật từ máy; hàm `loadCoverPhoto(file, maxDim=1280)` xử lý hoàn toàn cục bộ kèm kiểm tra dung lượng LSB (cảnh báo thân thiện nếu ảnh quá nhỏ).
     - **Chọn đơn vị tiếp nhận tại trường (2 tùy chọn sạch, không gây áp lực):** `Ban Giám hiệu & Tổ Tư vấn tâm lý nhà trường` hoặc `Chỉ Tổ Tư vấn tâm lý nhà trường` (đã loại bỏ mục Điều 18 Luật Tố cáo ở phía học sinh).
   - **Đóng gói Zero-Knowledge & Gửi tin:** Chạy pre-triage cục bộ (`preTriage`) → mã hóa `AES-256-GCM` → bọc container nhị phân `SGSH` → nhúng **RGB LSB** → tính **SHA-256** ảnh PNG → `POST /api/reports/submit` (server tuyệt đối không nhận trường văn bản thô).
   - **Biên nhận sau khi gửi:** Hiển thị mã hồ sơ (vd `RPT-2026-XXXXXX`) và mã băm SHA-256 đối soát toàn vẹn, kèm nút quay lại bài tập.

---

## 5. CỤM CHỨC NĂNG 4 — NÚT BÁO ĐỘNG KÍN 1 CHẠM ÁP SÁT 100% (`sos.html`)
*Đường dẫn live: `https://steg-shield.web.app/sos.html` và `https://steg-shield.web.app/sos.html?auto=1` (file: `frontend/public/sos.html`)*

1. **Nút bấm tròn đỏ `SOS — BẤM 1 CHẠM`:** Thiết kế to, dễ bấm trong 1 giây không cần nhìn kỹ; kèm 4 chip chọn nhanh khu vực (`Cổng trường`, `Nhà vệ sinh / Khu B`, `Cầu thang / Lớp học`, `Sân sau / Căn tin`).
2. **Tự động phát còi & Ngụy trang sau 0,25 giây:** Khi bấm, gọi ngay `POST /api/v1/pccc/sos-instant` (`keepalive: true`, rung nhẹ `60-40-60ms`), sau **250ms** tự lập tức chuyển sang màn hình **Ôn tập nhanh Toán 11 — Cấp số cộng** (có 3 câu trắc nghiệm tương tác thật để đánh lạc hướng kẻ bắt nạt nếu bị giật điện thoại), chỉ hiển thị 1 chấm xanh siêu nhỏ `7px` ở dòng phụ đề để duy nhất học sinh biết tín hiệu đã đi.
3. **Chế độ tự động không cần mở trình duyệt (`?auto=1` và `?auto=1&loc=...`):**
   - Gắn vào **iPhone Back Tap (Gõ mặt lưng 3 lần)**, **Android Quick Tap**, **Phím tắt màn hình khóa**, hoặc **Thẻ NFC** dán sau bìa vở/thẻ học sinh.
   - Vừa mở URL là tự động bắn tín hiệu PCCC toàn trường và hiện ngay đề Toán 11 ngụy trang.
4. **Nút `📖 Ngụy trang ngay`** (chuyển sang đề Toán mà không gửi SOS) và mục hướng dẫn tích hợp đủ 4 lớp bảo vệ (Back Tap / Quick Tap / Triple-Tap logo DVT + phím F9 / Nút bấm cứng IoT & mạng lưới bạn chứng kiến).

---

## 6. CỤM CHỨC NĂNG 5 — BẢNG ĐIỀU PHỐI AN TOÀN HỌC ĐƯỜNG & CHUÔNG PCCC (`giao-vien.html`)
*Đường dẫn live: `https://steg-shield.web.app/giao-vien.html` (file: `frontend/public/giao-vien.html`)*

### 6.1. Giao diện tinh gọn chuẩn quản trị
- **Sidebar bên trái:** Logo `SOC` + **THPT Dương Văn Thì** / `STEG-SHIELD 2.0 Admin`, nút **🔐 Phân quyền hệ thống** (hiện số lượng cán bộ của trường — chỉ hiển thị với BGH/Admin), danh sách hồ sơ **Điều phối khẩn cấp** (lọc theo vai trò RBAC, gắn nhãn `🚨` nếu khẩn cấp, màu đỏ Cấp 4 / vàng Cấp 3), và **Heatmap cảnh báo sớm theo lớp** (tự động loại trừ hồ sơ vượt cấp để chống trả đũa).
- **Thanh Header tinh gọn đúng 3 thành phần:**
  1. Trái: Tiêu đề `Bảng Điều Phối An Toàn Học Đường` + huy hiệu trạng thái xanh `● Chuông PCCC: Đang trực` (bấm để bật/tắt).
  2. Phải nút 1: **`[📲 Cài app PCCC (1 chạm)]`** (màu xanh dương).
  3. Phải nút 2: **`[Đăng xuất]`** (viền xám mảnh outline, tự xóa khóa RAM khi đăng xuất).

### 6.2. Hệ thống Chuông Báo Cháy PCCC Trực Chiến (Chạy CẢ KHI CHƯA ĐĂNG NHẬP)
1. **Chế độ Trạm trực không cần đăng nhập:** Khi chưa đăng nhập (`!token`), trang vẫn hiển thị thẻ xanh **🔔 TRẠM NGHE CHUÔNG PCCC ĐANG BẬT (KHÔNG CẦN ĐĂNG NHẬP)** (phù hợp máy trực phòng Bảo vệ, phòng Giám thị, hoặc điện thoại thầy cô mở sẵn) + nút `🚨 Thử Chuông PCCC Ngay` + nút `📲 Cài App & Lưu Thiết Bị`. Chỉ nhận tọa độ và mức báo động, **tuyệt đối không lộ danh tính hay bằng chứng mật**.
2. **Đẩy tín hiệu Realtime `< 0,5 giây`:** Kết hợp **Server-Sent Events (`GET /api/v1/pccc/stream`)** và dự phòng **polling 2,5 giây (`GET /api/v1/pccc/live-alerts`)**.
3. **Còi hú thật + Rung + Thông báo hệ điều hành:**
   - Phát trực tiếp tệp âm thanh chuông báo cháy thật **`/alarm.wav`** (`<audio id="pccc-alarm" preload="auto" loop>`) với dự phòng Web Audio API dual-tone (`880Hz ↔ 1380Hz`).
   - Kích hoạt rung liên hồi `navigator.vibrate([500, 200, 500, 200, 800])`, Thông báo hệ điều hành (`requireInteraction: true`), và **Banner đỏ nhấp nháy toàn màn hình** (`#pcccSirenBanner`) kèm 2 nút `🏃 Đã tiếp nhận & Tới hiện trường` và `🔇 Tắt chuông`.
4. **Modal Cài App PCCC (1 chạm) & Tự Động Lưu Thiết Bị Cán Bộ (`#pcccSetupModal`):**
   - Nút **`🔔 Kích hoạt Chuông PCCC & Tự động lưu thiết bị này`**: trong 1 chạm tự động mở khóa âm thanh trên iOS/Android, gọi `Notification.requestPermission()`, đăng ký `sw.js`, tự động gửi định danh thiết bị + PushSubscription gắn với `user_id` & vai trò lên `POST /api/v1/pccc/devices/register` (bảng SQL `pccc_devices` — không cần nhập tay), và gọi popup cài PWA ra màn hình chính (trên Android).
   - Hiển thị danh sách thiết bị cán bộ đã đăng ký của trường (`GET /api/v1/pccc/devices`), nút **`🧪 Thử phát còi báo cháy PCCC trên điện thoại này`**, và hướng dẫn 2 dòng cho iPhone Safari (`Chia sẻ □↑ → Thêm vào MH chính`) / Android Chrome.

### 6.3. Xử lý hồ sơ 2 nhánh, Giải mã 2 lớp & Phân quyền 3 cấp
1. **Tiêu đề hồ sơ & Đồng hồ SLA thật:** Hiển thị mã hồ sơ, lớp, thẻ `🚨 KHẨN CẤP` (nếu có), đồng hồ **SLA tính thật từ `sla_due_at`** (`⏱ SLA còn Xh Ym` hoặc `⏱ SLA quá hạn Xh Ym`), và trạng thái xử lý (`Chờ Điều Phối` / `Đang Theo Dõi` / `Đã Phê Duyệt Can Thiệp`).
2. **Hộp thư Văn bản khẩn từ Sở GD&ĐT:** Banner đỏ tự hiện ở đầu trang ngay khi Sở ban hành Văn bản khẩn (`GET /api/v1/doet/directives`).
3. **Nhánh 1 — Chuông báo cháy PCCC đa điểm (gọn nhẹ):** Hiển thị tọa độ khu vực, nút `🏃 Đã tiếp nhận & Tới hiện trường` (gọi `POST /api/reports/{id}/route` với `target: "ON_SCENE"`), và **3 viên thuốc trạng thái ngang**: `Ban Giám hiệu ✓ Đã nhận chuông`, `QLHS / Giám thị trực ✓ Đã nhận chuông`, `Tổ Tư vấn Tâm lý ✓ Đã nhận chuông`.
4. **Nhánh 2 — Két sắt Chứng Cứ Gốc (Giải mã 2 lớp + Phiên RAM 15 phút):**
   - Badge trạng thái phiên RAM (`🔒 Phiên khóa` / `🔓 Phiên mở · X′` + nút `Khóa ngay`) ngay trên tiêu đề khung.
   - Khi đang khóa: nút **`🔓 Mở khóa 2 lớp`** nằm ngay cạnh dòng chấm tròn mật khẩu (`••••`).
   - **Modal Mở Phiên Giải Mã BGH (`#bghUnlockModal`):** Thay thế hoàn toàn `prompt()`, nhập 2 khóa (`Mã bảo mật trường` + `Mật khẩu cấp 2 BGH`). Gọi `POST /api/reports/{id}/decrypt-request` xác minh vai trò BGH + mật khẩu cấp 2 + ghi Audit Trail (server **không trả RSA private key**), sau đó trình duyệt tải ảnh stego PNG, trích container `SGSH` từ LSB và giải mã `AES-256-GCM` cục bộ.
   - **Phiên RAM 15 phút:** Lưu 2 khóa thuần trong biến JS (không dùng `localStorage`/`sessionStorage`), tự khóa và xóa sạch dữ liệu giải mã sau 15 phút không thao tác.
   - **Xem & Tải bằng chứng gốc chuẩn xác:**
     - Văn bản khai báo nguyên văn + nút **`📥 Tải biên bản (.TXT)`**.
     - Lưới ảnh bằng chứng gốc đã giải mã từ bên trong gói mã hóa + Lightbox phóng to + nút **`📥 Tải ảnh #1, #2 (.JPG)`**.
     - Khối `<details>` thu gọn riêng biệt cho *ảnh ngụy trang tờ bài tập (.PNG)* dùng đối chiếu SHA-256/LSB (tải qua `fetch→blob` tránh mở tab mới).
   - Đối với hồ sơ thuộc thẩm quyền Sở (Điều 18): hiện banner khóa vàng và vô hiệu hóa nút mở khóa (API chặn `403`).
5. **Báo Cáo Nghiệp Vụ Hiện Trường (PhoBERT Khử Định Danh):** Hiển thị cảnh báo tóm tắt, địa điểm, thời gian, hành vi, đối tượng, độ tin cậy PhoBERT (`%`), và hướng dẫn nhiệm vụ bảo mật.
6. **Phân Luồng Xử Lý 3 Cấp (`POST /api/reports/{id}/route`):** BGH phân luồng nhanh cho **Cấp 2 — QLHS / Giám thị** hoặc **Cấp 3 — Tổ Tư vấn Tâm lý**, tự động gửi thông báo và ghi Audit Trail.
7. **Thang Mức phơi nhiễm bằng chứng (0–3):** 4 mức (`Mức 0: Vô hình`, `Mức 1: Phủ sương`, `Mức 2: Tiếp cận 1 chiều`, `Mức 3: Can thiệp trực diện`) cập nhật thực qua `PATCH /api/reports/{id}/status`.
8. **Hành động điều phối & Báo Động Đỏ Cấp 4:** Nút `Chỉ Ghi Nhận (Theo dõi)`, `Phê Duyệt Nhiệm Vụ Can Thiệp`, và `🚨 Báo Động Đỏ Cấp 4` (hiển thị quy trình bảo vệ khẩn cấp bằng `StegModal.alert`).
9. **Nhật ký kiểm toán bất biến (Audit Trail SQL Live):** Bảng lịch sử toàn bộ thao tác đăng nhập, tiếp nhận, mở khóa, phân luồng, phân quyền tải từ `GET /api/audit-logs`.
10. **Phân quyền hệ thống nội bộ 3 cấp của BGH:** Giao diện quản lý danh sách cán bộ toàn trường (`GET /api/users`), cho phép BGH gán vai trò (`BGH`, `QLHS`, `TTL`, `GVCN`, `GV`), lớp phụ trách (`ALL` hoặc `10A1–12A4`), bật/tắt trạng thái hoạt động (`PATCH /api/users/{id}/role`) — bị chặn `403` nếu cố sửa tài khoản cấp Sở.

---

## 7. CỤM CHỨC NĂNG 6 — CỔNG GIÁM SÁT LIÊN TRƯỜNG SỞ GD&ĐT (`so-giao-duc.html`)
*Đường dẫn live: `https://steg-shield.web.app/so-giao-duc.html` (file: `frontend/public/so-giao-duc.html`)*

1. **Đăng nhập riêng vai `SO_GDDT` / `SUPER_ADMIN`:** Tự động phát hiện phiên hết hạn (`401`) và nhắc đăng nhập lại sạch sẽ.
2. **Header chuẩn GovTech Navy (`#0B132B`):** Hiện đúng danh nghĩa `ỦY BAN NHÂN DÂN THÀNH PHỐ HỒ CHÍ MINH — SỞ GIÁO DỤC VÀ ĐÀO TẠO`, dòng trạng thái cán bộ đăng nhập và đúng 2 nút gọn: **`📄 Xuất Báo Cáo Cấp Sở`** và **`Đăng xuất`**.
3. **Thanh quy trình ngang 3 bước (`1 → 2 → 3`):** Tóm gọn luồng pháp lý `1. Trường tiếp nhận 100% → 2. Sở giám sát Bản đồ nhiệt → 3. Quá 48h → Văn bản khẩn` kèm tooltip `(i)` trích dẫn nghị định.
4. **Bộ chuyển chế độ dữ liệu trung thực:**
   - **`📊 Dữ liệu SQL Thật`** (mặc định): lấy số liệu thật 100% từ `GET /api/v1/supervisor/stats`.
   - **`🎬 Mô phỏng Toàn TP (12 trường)`**: kịch bản minh họa 12 trường · 48 tín hiệu · 1 cảnh báo quá hạn > 48h (có banner ghi rõ đang bật chế độ mô phỏng để minh bạch 100% trước Hội đồng).
5. **4 thẻ KPI phân cấp thị giác:** Trường Kết Nối & Tín Hiệu, Cảnh Báo Quá Hạn SLA / > 48h (có chấm đỏ nhấp nháy khi > 0), Văn Bản Khẩn & Điều Phối, Phân Quyền Cấp Sở → Trường — mỗi thẻ có watermark icon và nút pill điều hướng thẳng tới tab tương ứng.
6. **Tab 1 — `🗺️ Bản đồ nhiệt & SLA 48h`:** Bảng chi tiết từng cơ sở giáo dục (tổng tin, C1/C2/C3/C4, đã xử lý/đang xử lý, quá hạn SLA/>48h), tự tô đỏ hàng quá hạn > 48h kèm nút bấm mở ngay Văn bản khẩn cho trường đó; cột phải hiển thị biểu đồ phân bố mức độ cảnh báo.
7. **Tab 2 — `📨 Văn bản khẩn & Liên ngành`:**
   - 3 thẻ điều phối: **Sở → BGH Trường học** (Văn bản khẩn quá hạn > 48h), **Sở → Công an TP.HCM (`PA03`)** (Phiếu chuyển hồ sơ theo Quy chế `02/QCPH-CATP-SGDĐT`), **Sở → Tổng đài Quốc gia `111`** (Can thiệp tâm lý/bảo trợ trẻ em ≤ 12h).
   - Modal soạn thảo điền sẵn trích yếu & căn cứ pháp lý, nút xem trước Công văn NĐ 30/2020 và nút gửi thật (`POST /api/v1/doet/directives` — bắn thẳng vào đầu Bảng Điều Phối BGH của trường + lưu lịch sử SQL Live `GET /api/v1/doet/directives`).
8. **Tab 3 — `🔐 Phân quyền cấp Sở → Trường học`:**
   - **Form Khởi Tạo Đơn Vị & Cấp Tài Khoản Người Đứng Đầu (`POST /api/v1/doet/units`):** Cho nhập đủ 9 trường (Tên đơn vị/Trường học, Mã đơn vị, Địa chỉ/Khu vực, Họ tên người đứng đầu, Chức vụ, SĐT, Tài khoản email đơn vị, Mật khẩu khởi tạo, Vai trò `BGH` hoặc `SO_GDDT`) → tạo trường mới + khóa ZK + tài khoản người đứng đầu ngay vào SQL.
   - **Bảng quản lý đơn vị & đầu mối:** Hiển thị Tên đơn vị & Địa chỉ, Người đứng đầu & SĐT, Tài khoản đơn vị, Vai trò & Trạng thái (`PATCH /api/users/{id}/role`). Đúng nguyên tắc phân cấp: Sở **chỉ quản lý cấp Sở (`SO_GDDT`) và đầu mối trường (`BGH`)**, bị chặn `403` nếu can thiệp giáo viên nội bộ trường.
9. **Tab 4 — `⚖️ Ngoại lệ Điều 18 Luật Tố cáo 2018`:**
   - Liệt kê hồ sơ thẩm quyền trực tiếp Giám đốc Sở (`GET /api/v1/doet/reports`).
   - Cho phép Thanh tra Sở nạp tệp khóa riêng `.pem` (đọc **chỉ trong RAM trình duyệt**, không gửi lên máy chủ), tải ảnh stego qua endpoint xác thực (`GET /api/v1/doet/reports/{id}/image`), giải mã `RSA-2048-OAEP(SHA-256) + AES-256-GCM` và trích xuất văn bản/ảnh minh chứng; có nút **`Xóa khóa RAM`** xóa sạch khóa ngay lập tức.
10. **Trình xuất Văn bản hành chính chuẩn Nghị định 30/2020/NĐ-CP (Phụ lục I):**
    - Hỗ trợ đầy đủ cả **Công văn khẩn** (có `V/v ...`, khung dấu đỏ `KHẨN`, `Kính gửi:`, không có tiêu đề chữ to sai thể thức) và **Báo cáo cấp Sở** (`BÁO CÁO` + trích yếu + đường kẻ ngang ngắn + bảng số liệu liên trường).
    - Căn lề chuẩn A4 (`20mm / 15mm / 20mm / 30mm`), **thống nhất 100% phông `Times New Roman`** trên toàn bộ văn bản, quốc hiệu – tiêu ngữ có đường kẻ ngang đúng độ dài, ngày tháng có số `0` đứng trước ngày `< 10` & tháng `1–2`, kết thúc `./.`, chân trang `Nơi nhận:` + `KT. GIÁM ĐỐC / PHÓ GIÁM ĐỐC` (không lặp tên cơ quan dưới chữ ký), nút **`🖨️ In / Lưu PDF`**.

---

## 8. CỤM CHỨC NĂNG 7 — CỔNG THÔNG TIN PHỤ HUYNH (`phu-huynh.html`)
*Đường dẫn live: `https://steg-shield.web.app/phu-huynh.html` (file: `frontend/public/phu-huynh.html`)*

1. Đăng nhập bằng số điện thoại phụ huynh (`0912345678` / `Phuhuynh@2026`).
2. Theo dõi thông tin học sinh (họ tên, lớp, xếp loại học lực/hạnh kiểm, số buổi nghỉ có phép/không phép).
3. Xem **Thông báo từ nhà trường** đồng bộ thật qua `GET /api/posts` (backend tự động lọc chỉ trả loại `THONG_BAO` thuộc lớp con hoặc toàn trường, không lộ bài tập hay cổng ẩn).
4. Xem bảng điểm Học kỳ I các môn và thông tin liên hệ nhà trường + Tổng đài Quốc gia Bảo vệ Trẻ em **111 (24/7)**.

---

## 9. CỤM CHỨC NĂNG 8 — ỨNG DỤNG NEXT.JS 14 MỞ RỘNG (12 ROUTE), `embed.js` & PWA
*Build static export 15/15 trang (`frontend/app/` + `frontend/public/`)*

| Thành phần / Route | Chức năng chi tiết |
|---|---|
| `/math-quiz` | Màn hình ngụy trang đề Toán 15 phút độc lập (Next.js) có nút thoát nhanh & kiểm tra đáp án. |
| `/secure-portal` | Cổng tố cáo Zero-Knowledge bản React đầy đủ: SecretGate xác minh mã trường, chọn ảnh bìa/nhiều ảnh đính kèm, pre-triage NLP cục bộ, nhúng LSB, **hàng đợi offline (`offlineQueue.ts`)** tự đồng bộ khi có mạng lại, trả mã theo dõi 2 chiều `tracking_code`. |
| `/verify` | Trang kiểm chứng công khai tính toàn vẹn bằng chứng theo mã băm **SHA-256** (`GET /api/v1/verify/{sha256_hex}`): xác nhận báo cáo đã tồn tại từ thời điểm nào mà không lộ nội dung hay danh tính. |
| `/onboarding` | Hướng dẫn và quy trình kết nối trường học mới vào mạng lưới STEG-SHIELD. |
| `/dashboard` & `/dashboard/login` | Bảng quản trị giáo viên bản React: đăng nhập JWT, lọc hồ sơ theo cấp độ/trạng thái, theo dõi đồng hồ SLA (`sla.ts`). |
| `/dashboard/reports/view` | Trình xem & giải mã hồ sơ chi tiết bản React: tự động tô sáng từ khóa rủi ro (`highlight.ts`), gọi AI PhoBERT tinh chỉnh cấp độ (`POST /api/v1/reports/{id}/analyze`) và gửi phản hồi chấm lại AI (`POST /api/v1/reports/{id}/feedback`). |
| `/dashboard/stats` | Bảng thống kê & biểu đồ xu hướng 14 ngày + chỉ số quá hạn SLA (`GET /api/v1/reports/stats`). |
| `/admin/dashboard` | Bảng quản trị hệ thống cấp cao (giám sát dịch vụ, cấu hình bảo mật AES-256-GCM Zero-Knowledge). |
| `/auth/login` & `/auth/register` | Trang đăng nhập và đăng ký tài khoản bản React. |
| `/dev/stego-test` | Phòng thí nghiệm kiểm thử trực quan giấu tin LSB (nhúng → trích xuất → đối chiếu nguyên vẹn). |
| `public/embed.js` | Script nhúng 1 dòng (`<script src=".../embed.js" data-portal="/secure-portal" defer></script>`) tạo vùng kích hoạt vô hình góc dưới phải (giữ 3 giây hiện vòng tiến trình mờ) trên bất kỳ website trường học nào sẵn có. |
| `public/manifest.json` + `public/sw.js` + `public/alarm.wav` + `public/assets/shield-icon.svg` | Bộ **PWA 1 chạm** không cần App Store/CH Play: cài biểu tượng chiếc khiên ra màn hình chính điện thoại thầy cô, cache sẵn `alarm.wav`, nhận sự kiện Push kèm rung `[500, 200, 500, 200, 800]` và `requireInteraction: true`. |
| `public/assets/ui.js` | Thư viện UI thuần vanilla (`StegToast.show`, `StegModal.alert`, `StegModal.confirm`) thay thế 100% hộp thoại `alert/confirm/prompt` thô trên toàn bộ 5 trang cổng tĩnh. |

---

## 10. CỤM CHỨC NĂNG 9 — LÕI MẬT MÃ ZERO-KNOWLEDGE, GIẤU TIN LSB & CHỐNG SPAM
*Thư viện frontend: `frontend/lib/{crypto,doetCrypto,stego,session}.ts` — Dịch vụ backend: `backend/app/services/{steganography,auth_service,ratelimit,trust}.py`*

1. **Mã hóa đầu cuối Zero-Knowledge tuyến Trường (`crypto.ts`):**
   - Phái sinh khóa: `PBKDF2-HMAC-SHA256` (150.000 vòng, `kdf_salt` 16 byte riêng từng trường).
   - Mã hóa: `AES-256-GCM` với IV ngẫu nhiên 12 byte + Auth Tag 128-bit (`IV || Ciphertext`).
   - Xác thực không lộ mật khẩu: `challenge = SHA-256(keyBits)` đối chiếu với `bcrypt(challenge)` lưu ở bảng `schools`.
2. **Mã hóa lai kênh Sở GD&ĐT (`doetCrypto.ts` + `scripts/gen_doet_keypair.py`):**
   - Sinh khóa AES-256 ngẫu nhiên cho từng hồ sơ → bọc khóa AES bằng khóa công khai **RSA-2048-OAEP(SHA-256)** của Sở (`backend/app/keys/doet_public.pem`).
   - Khóa riêng (`demo-kit/doet_private.pem`) bị loại trừ bởi `.gitignore` và nằm ngoài thư mục deploy Render → máy chủ và nhà trường đều mù hoàn toàn.
3. **Giấu tin thuận nghịch trên ảnh PNG (`stego.ts` + `steganography.py`):**
   - Đóng gói nhị phân: 4 byte magic `SGSH` + 4 byte độ dài Big-Endian + bytes mã hóa → nhúng vào bit thấp nhất (LSB) 3 kênh RGB, bỏ qua kênh Alpha.
   - Đảm bảo dung lượng kiểm tra trước khi nhúng và độ trung thực ảnh cao (**PSNR ~74,22 dB** theo chuẩn đo mẫu).
4. **Phòng chống spam báo động giả & lạm dụng (`ratelimit.py` + `trust.py`):**
   - Giới hạn tốc độ theo phút (`submit_limiter`: 10 lần/phút/IP) và theo ngày (`daily_limiter`: **30 lần/ngày/IP**).
   - Bắt buộc `challenge` hợp lệ trên cả endpoint v1 và legacy `/api/reports/submit`; loại bỏ hoàn toàn trường `evidence_text` thô để chặn rò rỉ plaintext.
   - Vân tay thiết bị có muối (`compute_device_fingerprint`) + cơ chế **Shadow-Ban tàng hình**: thiết bị spam quá ngưỡng vẫn nhận phản hồi bình thường nhưng bị cô lập, **không kích hoạt chuông PCCC hay SMS/Email** gây rối loạn trường học.
5. **Xác thực JWT & Phòng vệ RBAC (`auth_service.py`):**
   - Token HS256 có cơ chế tự phục hồi phiên theo `email` đã ký nếu CSDL SQLite trên Render vừa khởi động lại.
   - Endpoint `decrypt-request` chỉ mở khóa RSA phía server để xác minh mật khẩu cấp 2, **tuyệt đối không trả RSA private key PEM** về trình duyệt.

---

## 11. CỤM CHỨC NĂNG 10 — PHOBERT AI, TIME-LOCK ESCROW SLA, ĐIỀU PHỐI & TRUY VẾT 2 CHIỀU
*Dịch vụ: `backend/app/services/{ai_engine,ai_trainer,dispatcher,notifier}.py` + `frontend/lib/{preTriage,highlight,sla,offlineQueue}.ts`*

1. **Phân loại rủi ro 4 cấp & Khử định danh bằng PhoBERT (`ai_engine.py`, `preTriage.ts`, `highlight.ts`):**
   - Phân tích sơ bộ trên máy học sinh (`preTriage`) và tinh chỉnh bằng **PhoBERT** phía server khi giáo viên đã giải mã (`POST /api/v1/reports/{id}/analyze`): AI **chỉ nâng cấp mức độ rủi ro, không bao giờ tự động hạ cấp**.
   - Nhận diện cụm từ khủng hoảng tự hại (`"44"`, tự tử, tuyệt vọng...), hung khí, đe dọa tính mạng → tự động gắn Cấp 4 khẩn cấp.
   - Tự động khử định danh (ẩn tên học sinh/lớp/chi tiết cá nhân) khi tạo tóm tắt nghiệp vụ hiện trường.
   - Vòng lặp học cải thiện liên tục (`POST /api/v1/reports/{id}/feedback` + `ai_trainer.py`) từ đánh giá đúng/sai của giáo viên.
2. **Time-Lock Escrow SLA (`sla.ts` + `sla_sweep`):**
   - Ngưỡng thời hạn xử lý theo cấp: **Cấp 1: 24 giờ · Cấp 2: 12 giờ · Cấp 3: 2 giờ · Cấp 4 / Khẩn cấp: 2 giờ**; mốc cảnh báo đỏ cấp Sở: **48 giờ (2 ngày)** theo Điều 31 NĐ 56/2017.
   - Hàm `sla_sweep()` (`POST /api/v1/sla/sweep` và tự chạy khi tải dashboard) tự động đánh dấu `sla_escalated = True`, ghi log bất biến và chuyển cảnh báo lên Sở GD&ĐT khi trường bỏ mặc quá hạn.
3. **Điều phối đa kênh (`dispatcher.py`, `notifier.py`):**
   - Gửi đồng thời thông báo in-app (`notifications`), bản ghi điều phối (`dispatches`), **chuông PCCC SSE realtime**, **Email (SMTP/Brevo)** và **SMS (eSMS)** theo đúng vai trò nhận tin.
4. **Cầu truy vết ẩn danh 2 chiều (`GET /api/v1/track/{code}`, `POST /api/v1/track/{code}/evidence`):**
   - Học sinh nhận mã `XXX-XXX` không gắn danh tính để tự tra cứu trạng thái xử lý và gửi bổ sung bằng chứng nếu vụ việc tiếp diễn.

---

## 12. DANH MỤC ĐẦY ĐỦ 9 BẢNG CSDL QUAN HỆ & 54 ENDPOINT API BACKEND

### 12.1. 9 Bảng cơ sở dữ liệu (`backend/app/core/database.py` — SQLAlchemy PostgreSQL / SQLite)
| STT | Tên bảng | Chức năng lưu trữ |
|---|---|---|
| 1 | `schools` | Thông tin đơn vị trường học (`name`, `slug`, `unit_code`, `address`, `head_name`, `head_title`, `head_phone`), cặp khóa RSA trường, `kdf_salt` và `secret_challenge_hash`. |
| 2 | `users` | Tài khoản đa vai trò (`SUPER_ADMIN`, `SO_GDDT`, `BGH`, `QLHS`, `TTL`, `GVCN`, `GV`, `STUDENT`, `PHU_HUYNH`), mật khẩu bcrypt, `school_id`, `assigned_class`, `is_active`. |
| 3 | `reports` | Hồ sơ báo cáo Zero-Knowledge: đường dẫn ảnh stego PNG, mã băm `report_hash`, `tracking_code`, `recipient_scope` (`SCHOOL`/`DOET`), `wrapped_key`, `emergency`, `severity_level`, `sla_due_at`, `sla_escalated`, `status`, `exposure_level`, tóm tắt khử định danh. |
| 4 | `audit_logs` | Nhật ký kiểm toán bất biến ghi mọi hành vi đăng nhập, nộp tin, mở khóa, phân luồng, phân quyền, ban hành công văn. |
| 5 | `posts` | Bài đăng Cổng học tập (`BAI_GIANG`, `BAI_TAP`, `THONG_BAO`, `HOC_LIEU`) tách biệt hoàn toàn với bảng `reports`. |
| 6 | `notifications` | Hộp thư thông báo in-app cho BGH, QLHS, TTL, GVCN và Văn bản khẩn từ Sở GD&ĐT gửi về trường. |
| 7 | `dispatches` | Lịch sử định tuyến/tái điều phối từng hồ sơ đến các vai trò xử lý. |
| 8 | `feedback` | Đánh giá độ chính xác AI của giáo viên phục vụ tái huấn luyện PhoBERT. |
| 9 | `pccc_devices` | Danh sách thiết bị điện thoại/máy tính của cán bộ được phân quyền đã đăng ký nhận chuông PCCC (`device_key`, `platform`, `permission_state`, `push_endpoint`, `push_p256dh`, `push_auth`). |

### 12.2. Đầy đủ 54 Endpoint API Backend (`backend/app/main.py`)
| Nhóm phân hệ | Danh sách Endpoint (Method + Path) |
|---|---|
| **Hệ thống & Sức khỏe (2)** | `GET /`, `GET /health` |
| **Xác thực & Phiên (6)** | `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me`, `POST /api/auth/logout`, `POST /api/v1/auth/login`, `GET /api/v1/auth/me` |
| **Trường học & Zero-Knowledge (4)** | `GET /api/schools`, `GET /api/schools/{school_id}/public-key`, `GET /api/v1/schools/{slug}/public`, `POST /api/v1/schools/{slug}/verify-challenge` |
| **Phân quyền RBAC & Tạo Đơn vị Sở (3)** | `GET /api/users`, `PATCH /api/users/{target_user_id}/role`, `POST /api/v1/doet/units` |
| **Cổng học tập — Bài đăng (4)** | `GET /api/posts`, `POST /api/posts`, `PATCH /api/posts/{post_id}`, `DELETE /api/posts/{post_id}` |
| **Báo cáo tuyến Trường — Legacy vá kín (5)** | `POST /api/reports/submit`, `GET /api/reports`, `POST /api/reports/{report_id}/decrypt-request`, `PATCH /api/reports/{report_id}/status`, `POST /api/reports/{report_id}/route` |
| **Báo cáo V1 & Thống kê AI (7)** | `POST /api/v1/reports/submit`, `GET /api/v1/reports`, `GET /api/v1/reports/{report_id}`, `PATCH /api/v1/reports/{report_id}/status`, `POST /api/v1/reports/{report_id}/analyze`, `POST /api/v1/reports/{report_id}/feedback`, `GET /api/v1/reports/stats` |
| **Chuông PCCC Realtime & SOS Áp sát (5)** | `POST /api/v1/pccc/sos-instant`, `GET /api/v1/pccc/stream` (SSE), `GET /api/v1/pccc/live-alerts`, `POST /api/v1/pccc/devices/register`, `GET /api/v1/pccc/devices` |
| **Giấu tin & AI tiện ích (4)** | `POST /api/v1/steganography/encode`, `POST /api/v1/steganography/decode`, `GET /api/v1/steganography/placeholder`, `POST /api/v1/ai/analyze` |
| **Kiểm chứng SHA-256, Truy vết & SLA (4)** | `GET /api/v1/verify/{sha256_hex}`, `GET /api/v1/track/{code}`, `POST /api/v1/track/{code}/evidence`, `POST /api/v1/sla/sweep` |
| **Sở GD&ĐT — Giám sát, Công văn & Điều 18 (7)** | `GET /api/v1/supervisor/stats`, `GET /api/v1/doet/public-key`, `GET /api/v1/doet/reports`, `GET /api/v1/doet/reports/{report_id}`, `GET /api/v1/doet/reports/{report_id}/image`, `POST /api/v1/doet/directives`, `GET /api/v1/doet/directives` |
| **Thông báo & Kiểm toán (3)** | `GET /api/audit-logs`, `GET /api/v1/notifications`, `POST /api/v1/notifications/{notification_id}/read` |

---

## 13. BỘ TÀI KHOẢN TRẢI NGHIỆM & KỊCH BẢN TRÌNH DIỄN HỘI ĐỒNG GIÁM KHẢO

| Vai trò | Tài khoản / Email | Mật khẩu | Ghi chú khóa bổ sung |
|---|---|---|---|
| **Học sinh 11A1** | `nguyenvanan` | `An@2026` | Mã bảo mật trường: `MA-BAO-MAT-2026` |
| **Ban Giám hiệu (Hiệu trưởng)** | `bgh@duongvanthi.edu.vn` | `Bgh@2026` | MK cấp 2 BGH: `BGH@2026` · Mã trường: `MA-BAO-MAT-2026` |
| **GVCN 10A1** | `gv10a1@duongvanthi.edu.vn` | `Gvcn@2026` | Chỉ xem hồ sơ lớp `10A1`, bị chặn `403` mở khóa gốc |
| **Tổ Tư vấn Tâm lý** | `tuvan@duongvanthi.edu.vn` | `Dvt@2026` | Tiếp nhận phân luồng ca tâm lý Cấp 3 |
| **Phụ huynh HS 11A1** | `0912345678` | `Phuhuynh@2026` | Xem điểm & thông báo trường |
| **Sở GD&ĐT TP.HCM** | `sogddt@hcm.edu.vn` | `SoGDDT@2026` | Khóa riêng Điều 18 (local): `demo-kit/doet_private.pem` |

---

## 14. KẾT QUẢ KIỂM THỬ TOÀN DIỆN LẦN CUỐI (09/12/2026)

| Hạng mục kiểm thử | Phạm vi kiểm tra | Kết quả |
|---|---|---|
| **Backend Unit & Integration (`pytest`)** | Toàn bộ bộ test API, mật mã ZK, rate-limit, RBAC 4 tầng, phân luồng 3 cấp, Sở tạo đơn vị mới, SOS 1 chạm & lưu thiết bị PCCC | **96 / 96 PASS (100%)** |
| **Frontend Unit (`vitest`)** | `crypto`, `doetCrypto`, `stego`, `preTriage`, `highlight`, `sla`, `labels` | **43 / 43 PASS (100%)** |
| **Build Static Export (`next build`)** | 15/15 trang Next.js + toàn bộ cổng HTML tĩnh + PWA (`sw.js`, `alarm.wav`) | **15 / 15 PASS (100%)** |
| **Kiểm toán mật mã đầu–cuối (3 Audit Scripts)** | `check_widget_zk.py` (toàn chuỗi ZK + `/verify/{sha256}`), `check_teacher_decode.py` (BGH giải mã AES-GCM + chặn GVCN 403 + không rò plaintext), `check_doet_channel.py` (kênh lai RSA-OAEP-256 Sở GD&ĐT + chặn BGH 403 + chặn Sở đọc phiếu thường 403) | **3 / 3 SCRIPT PASS (EXIT CODES: 0 0 0)** |
| **Kiểm thử LIVE Production E2E** (`https://steg-shield.web.app` + `https://steg-shield-api.onrender.com`) | Đủ 6 cụm: `trang-chu.html`, `cong-hoc-tap.html`, `khao-sat.html` (nộp thật `RPT-2026-5BDE5A`), `sos.html` (bắn thật `SOS-2026-FED27B` → HTTP 200), `giao-vien.html` (chuông PCCC chưa đăng nhập HTTP 200 + đăng nhập BGH giải mã đúng `"Kiểm thử toàn diện cuối ngày 09/12"` + phân quyền 23 cán bộ + modal PCCC + `/alarm.wav` HTTP 206), `so-giao-duc.html` (cả 4 tab + Form tạo đơn vị 9 ô + xuất Công văn & Báo cáo chuẩn NĐ 30/2020 `Times New Roman`) | **6 / 6 CỤM PASS — 0 LỖI JS CONSOLE** |
