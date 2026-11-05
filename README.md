# 🛡️ STEG-SHIELD 3.0 — PRODUCTION-READY MVP
> **Nền tảng Tiếp nhận & Cảnh báo sớm Bạo lực học đường (Covert Reporting & De-identified AI)**  
> **Dự án dự thi:** Data for Life 2026 (Top 30 Toàn quốc)  
> **Kiến trúc:** SaaS Multi-Tenant · Zero-Knowledge · PhoBERT AI Sanitization · LSB Steganography

---

## 📌 1. TỔNG QUAN GIẢI PHÁP & 4 ĐỘT PHÁ CỐT LÕI

STEG-SHIELD 3.0 giải quyết dứt điểm **2 tử huyệt** lớn nhất của các ứng dụng phòng chống bạo lực học đường hiện nay:
1. **Đập tan nỗi sợ bị phát hiện khi gửi báo cáo:** Học sinh không bao giờ dám mở ứng dụng có tên "Chống bạo lực". STEG-SHIELD 3.0 ngụy trang hoàn toàn thành **Cổng nộp bài tập Toán 11 (K12Online)**. Lời khai và bằng chứng được mã hóa AES-256 và giấu tàng hình vào bức ảnh bài giải Toán thông qua kỹ thuật **LSB Steganography**. Kẻ bắt nạt hay phụ huynh kiểm tra máy chỉ thấy lịch sử nộp bài tập Cấp số cộng.
2. **Đập tan nỗi sợ bị trả thù sau khi báo cáo:** Thay vì đưa nguyên văn bản khai có đại từ nhân xưng ("em", "nó", "chúng nó") cho giáo viên đi tra hỏi, **PhoBERT AI** tự động khử định danh (De-identification), bóc tách 4 thực thể khách quan (Địa điểm, Thời gian, Hành vi, Đối tượng) thành **Báo cáo nghiệp vụ hiện trường** để giáo viên/bảo vệ rà soát nề nếp thường quy mà kẻ bắt nạt không thể biết ai là người báo tin.

---

## ⚙️ 2. TECH STACK THỰC TẾ (PRODUCTION DEPLOYMENT)

* **Frontend:** Next.js 14 (App Router), React 18, TailwindCSS, Zustand State Management, WebCrypto API, HTML5 Canvas API.
* **Backend API:** Python FastAPI, Uvicorn, Pydantic v2.
* **Database & ORM:** PostgreSQL 16 (với SQLAlchemy 2.0 ORM + cơ chế tự động fallback SQLite khi chạy dev độc lập).
* **Bảo mật & Mã hóa:**
  * JWT (JSON Web Tokens) với xác thực Dependency Injection trong FastAPI.
  * Mật khẩu băm an toàn chuẩn Bcrypt.
  * Mã hóa đầu cuối Client-Side AES-256-GCM / RSA-2048 (WebCrypto API).
  * Khóa bí mật Cấp 2 dành riêng cho Ban Giám Hiệu (BGH Private Key) giải mã khi có tình huống khẩn cấp.
* **Mô hình AI:** VinAI PhoBERT Base fine-tuned trên dữ liệu tiếng Việt học sinh/Gen Z, đạt Macro F1 = 0.7453 và Recall an toàn Cấp 4 = 87.50% với độ trễ phản hồi 18ms.

---

## 👥 3. PHÂN QUYỀN RBAC (ROLE-BASED ACCESS CONTROL)

Hệ thống phân quyền nghiêm ngặt 3 cấp theo Nghị định 13/2023/NĐ-CP và Luật Trẻ em 2016:
* **SUPER_ADMIN (Quản trị hệ thống):** Khởi tạo thực thể trường học, cấp phát cặp khóa RSA Keypairs.
* **BGH (Ban Giám Hiệu - Hiệu trưởng/Phó hiệu trưởng):**
  * Xem toàn bộ báo cáo đã khử định danh của trường.
  * Sử dụng Mật khẩu cấp 2 (`BGH@2026`) để mở khóa chứng cứ gốc khi cần lập hồ sơ bảo vệ khẩn cấp.
  * Phân công vai trò và gán lớp phụ trách cho các giáo viên (RBAC Delegation).
* **GVCN (Giáo viên chủ nhiệm):**
  * **CHỈ ĐƯỢC XEM** các báo cáo thuộc phạm vi lớp mình phụ trách (Ví dụ: Cô Trang - GVCN 10A1 chỉ thấy báo cáo của lớp 10A1).
  * Không có quyền truy cập bản thô của nạn nhân (chỉ xem bản nghiệp vụ hiện trường).

---

## 🚀 4. HƯỚNG DẪN KHỞI CHẠY HỆ THỐNG

### Cách 1: Khởi chạy 1 lệnh bằng Docker Compose (Khuyên dùng)
Yêu cầu: Đã cài Docker & Docker Compose.
```bash
# Tại thư mục gốc steg-shield:
docker-compose up -d --build
```
Lệnh trên sẽ tự động khởi động đồng thời 3 containers:
1. `stegshield-postgres`: PostgreSQL 16 (Port `5432`) kèm tự động chạy `schema.sql`.
2. `stegshield-backend`: FastAPI + PhoBERT (Port `8000`).
3. `stegshield-frontend`: Next.js 14 App Router (Port `3001`).

---

### Cách 2: Khởi chạy Local Development (Thủ công)

#### Bước 1: Khởi động Backend API (Port 8000)
```bash
cd backend

# Cài đặt thư viện Python
pip install -r requirements.txt

# Khởi chạy máy chủ FastAPI (Tự động kết nối DB & nạp PhoBERT)
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
* API Health Check: [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)
* Swagger UI Docs: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

#### Bước 2: Khởi động Frontend Web App (Port 3001)
```bash
cd frontend

# Cài đặt node_modules
npm install

# Build kiểm tra kiểu và router
npm run build

# Khởi chạy server Next.js
npm run start
# (hoặc npm run dev)
```
* Cổng Học sinh (Decoy K12Online): [http://localhost:3001](http://localhost:3001)
* Cổng Đăng nhập Cán bộ / GV: [http://localhost:3001/auth/login](http://localhost:3001/auth/login)
* Bảng Quản trị An toàn (SOC): [http://localhost:3001/admin/dashboard](http://localhost:3001/admin/dashboard)

---

## 🔑 5. TÀI KHOẢN MẪU KIỂM THỬ (CHO BAN GIÁM KHẢO)

Tại trang đăng nhập `http://localhost:3001/auth/login`, Ban Giám khảo có thể bấm chọn nhanh các tài khoản kiểm thử đã nạp sẵn vào cơ sở dữ liệu:

| Vai trò | Email đăng nhập | Mật khẩu | Phạm vi dữ liệu được xem | Ghi chú thẩm quyền |
| :--- | :--- | :--- | :--- | :--- |
| **Ban Giám Hiệu** | `bgh@duongvanthi.edu.vn` | `Bgh@2026` | Toàn bộ các lớp trong trường | Có nút **Mở khóa cấp 2** (Mật khẩu: `BGH@2026`) & Phân quyền GV |
| **GVCN 10A1** | `gv10a1@duongvanthi.edu.vn` | `Gvcn@2026` | **Chỉ riêng lớp 10A1** | Bị giới hạn RBAC, không thấy báo cáo lớp khác |
| **GVCN 11A3** | `gv11a3@duongvanthi.edu.vn` | `Gvcn@2026` | **Chỉ riêng lớp 11A3** | Bị giới hạn RBAC, không thấy báo cáo lớp khác |
| **Super Admin** | `admin@stegshield.edu.vn` | `Admin@2026` | Toàn hệ sinh thái đa trường | Khởi tạo trường học & khóa RSA |

---

## 🎯 6. KỊCH BẢN TRẢI NGHIỆM ĐÁNH GIÁ (DEMO WALKTHROUGH)

1. **Trải nghiệm Vỏ bọc Tự nhiên:**
   * Mở trình duyệt vào [http://localhost:3001](http://localhost:3001). Giao diện là Cổng học tập K12Online chính thống (Thời khóa biểu, Chuyên cần, Bài tập Toán 11 Cấp số cộng).
   * **Thao tác nhấn thường:** Bấm nhanh vào nút *"Nộp bài giải"* $\rightarrow$ Hệ thống hiện popup nộp bài tập Toán bình thường.
   * **Thao tác kích hoạt bí mật:** **Bấm và giữ chuột đúng 3 giây** vào nút *"Nộp bài giải"* $\rightarrow$ Vòng tiến trình 3 giây hoàn tất $\rightarrow$ Popup **Phiếu SOS Ẩn** lập tức xuất hiện!
2. **Trải nghiệm Phím tắt Thoát hiểm khẩn cấp (Panic Mode):**
   * Trong lúc đang mở popup báo cáo bí mật, nhấn tổ hợp phím **`Ctrl + Shift + X`** (hoặc nhấn phím `Escape` hai lần liên tiếp).
   * Hệ thống lập tức xóa sạch mọi state, dọn sạch bộ nhớ và chuyển hướng ngay tức thì sang trang [http://localhost:3001/math-quiz](http://localhost:3001/math-quiz) (Đề thi trắc nghiệm Toán học 15 phút).
3. **Trải nghiệm Nộp báo cáo & Khử định danh AI:**
   * Tại form SOS, chọn: Lớp `10A1`, Nguồn tin `Người chứng kiến`, chọn các tín hiệu mầm mống, nhập nội dung mô tả sự việc.
   * Bấm *"Nộp bài giải (Gửi tin mật)"*: WebCrypto mã hóa văn bản, Canvas API nhúng LSB vào ảnh và POST lên server.
   * PhoBERT AI trên FastAPI tiếp nhận, tự động khử định danh loại bỏ đại từ "em", "nó", tạo Báo cáo nghiệp vụ hiện trường và lưu vào PostgreSQL.
4. **Trải nghiệm Phân quyền RBAC & Mở khóa Cấp 2:**
   * Đăng nhập với tài khoản `gv10a1@duongvanthi.edu.vn`: Thấy báo cáo vừa gửi của lớp 10A1. Không thấy các báo cáo của 11A3 hay 10B2.
   * Đăng nhập với tài khoản `bgh@duongvanthi.edu.vn`: Thấy toàn bộ hồ sơ của trường.
   * Tại Cột 1 (Bản gốc bị khóa mã hóa RSA-4096), BGH bấm *"Mở khóa chứng cứ gốc"*, nhập mật khẩu cấp 2 `BGH@2026` $\rightarrow$ Bản thô được giải mã thành công.
   * Chuyển sang Tab *"Nhật Ký Kiểm Toán (Audit Trail)"*: Hệ thống đã tự động ghi lại một dòng log pháp lý bất biến kèm thời gian, người mở khóa, vai trò và mã hồ sơ!
5. **Trải nghiệm Phân quyền Cán bộ Giáo viên:**
   * Tại tài khoản BGH, chuyển sang Tab *"Phân Quyền Giáo Viên"*.
   * Thay đổi lớp phụ trách của một giáo viên bất kỳ (Ví dụ chuyển cô Trang từ 10A1 sang 11A3) và bấm *"Lưu quyền"*. Quyền truy cập được cập nhật tức thì trong database và ghi nhận vào Audit Log.

---
**Nhóm tác giả STEG-SHIELD 3.0 — Data for Life 2026**
