# ĐẶC TẢ NGHIỆP VỤ & KIẾN TRÚC HỆ THỐNG CHỐT CHẶN CUỐI CÙNG (MASTER SPECIFICATION)

> **Hệ thống:** STEG-SHIELD 3.0 — Bảo vệ An toàn số & Phòng chống Bạo lực học đường  
> **Cập nhật chốt chặn:** 07/12/2026 (Hợp nhất 100% góp ý thực chiến của Phó Hiệu trưởng THPT Dương Văn Thì + Khung pháp lý Nghị định 80/2017/NĐ-CP, Nghị định 56/2017/NĐ-CP, Nghị định 13/2023/NĐ-CP, Công văn 3147/BGDĐT-HSSV và Điều 18 Luật Tố cáo 2018).

---

## 1. Mục đích kép & Triết lý An toàn số cho học sinh
1. **Bảo toàn bằng chứng gốc nguyên vẹn:** Mã hóa đầu cuối AES-256-GCM kết hợp chuỗi băm SHA-256 (NIST SP 800-86), giúp nhà trường xử lý kỷ luật đúng người – đúng hành vi.
2. **Bảo mật tuyệt đối danh tính người báo tin:** Ngắt kết nối hoàn toàn khỏi tài khoản học tập (`Không lưu User ID, không lưu IP`), chống trả thù nạn nhân và nhân chứng.

## 2. Tại sao nhúng vào Cổng học tập & Không cài app riêng? (Giải bài toán Tác dụng vật lý)
Tránh cài ứng dụng tố cáo độc lập để ngăn rủi ro kẻ xấu kiểm tra điện thoại và hành hung nạn nhân ngay tại chỗ. Hỗ trợ linh hoạt 3 tình huống thực tế trên trình duyệt web:
1. **Nguy cấp tại chỗ — SOS 3 Giây (không cần gõ chữ):** Mở cổng ẩn (giữ logo 3 giây ngay cả khi chưa đăng nhập) → chạm Vị trí → bấm **PHÁT BÁO ĐỘNG PCCC NGAY** (~5 giây) → lập tức bật Panic Mode (< 0,1s) về đề Toán 15 phút.
2. **Báo cáo chi tiết tại lớp:** Giấu bằng chứng vào ảnh bài tập PNG (hoặc ảnh vở bài làm thật) ngay trong giao diện nộp bài tập.
3. **Báo cáo an toàn từ nhà:** Truy cập trình duyệt web từ nhà (không cài app, không để lại dấu vết), tải ảnh thương tích / tin nhắn đe dọa / chia sẻ tâm lý khẩn cấp.

## 3. Quy trình "Báo cháy PCCC đa điểm" & Cài đặt PWA 1 chạm cho thầy cô
Tách bạch hoàn toàn **Tín hiệu báo cháy (Nhánh 1)** và **Két sắt bằng chứng gốc (Nhánh 2)**:
- **Cài app 1 chạm không cần App Store / CH Play (PWA):** File `manifest.json` + Service Worker `sw.js` cho phép BGH, Giám thị/QLHS và Tổ Tư vấn thêm biểu tượng khiên STEG-SHIELD ra màn hình chính iOS/Android trong 15 giây để nhận Web Push + SMS + Email.
- **Nhánh 1 — Chuông báo cháy PCCC (< 5 giây):** Bắn đồng loạt tới 3 đầu mối (**BGH**, **QLHS/Giám thị trực ban**, **Tổ Tư vấn Tâm lý**). Màn hình khóa chỉ hiện *Cấp độ + Khu vực/Lớp* để chạy xuống hiện trường dập tắt vụ việc ngay lập tức và bấm **"Đã tiếp nhận & Đang tới hiện trường"** (tự dừng đồng hồ SLA).
- **Nhánh 2 — Két sắt bằng chứng gốc:** Chỉ Ban Giám hiệu mở khóa bằng 2 lớp (Mã bảo mật trường + Mật khẩu cấp 2, phiên RAM 15 phút, ghi Audit Trail từng hồ sơ) để giải mã lời khai và ảnh minh chứng gốc.

## 4. Ma trận phân quyền 3 cấp tại nhà trường (BGH làm trung tâm)
| Cấp độ | Bộ phận tiếp nhận | Quyền hạn & Nhiệm vụ |
|---|---|---|
| **Cấp 1** | **Ban Giám hiệu (Hiệu trưởng / PHT)** | Nắm khóa giải mã bằng chứng gốc (SHA-256), nhận toàn bộ báo động PCCC, phân luồng xử lý và ra quyết định kỷ luật đúng người. |
| **Cấp 2** | **Quản lý Học sinh (QLHS) / Giám thị** | Nhận tọa độ báo động PCCC ngăn chặn tại chỗ; xác minh thực địa theo Mức phơi nhiễm bằng chứng (0–3); bảo vệ nạn nhân không bị xử phạt oan. |
| **Cấp 3** | **Tổ Tư vấn Tâm lý Học đường** | Được BGH phân luồng độc lập các ca bạo lực tinh thần, sang chấn tâm lý và nguy cơ tự hại trong không gian bảo mật riêng. |

## 5. Giám sát liên thông Sở GD&ĐT & Bộ GD&ĐT (Không vượt cấp — Không lạm quyền)
1. **Đúng thẩm quyền cơ sở (Khoản 3 Điều 6 NĐ 80/2017/NĐ-CP):** 100% tin báo học đường ban đầu đi đúng tuyến về Ban Giám hiệu nhà trường.
2. **Giám sát Bản đồ nhiệt (Metadata-only — NĐ 13/2023/NĐ-CP):** Sở GD&ĐT chỉ theo dõi số lượng, phân bố Level 1–4 và tiến độ SLA theo trường; hoàn toàn không thu thập nội dung hay danh tính học sinh.
3. **Báo động đỏ & Văn bản khẩn sau 48 giờ (Điều 31 NĐ 56/2017/NĐ-CP & CV 3147/BGDĐT-HSSV):** Quá 48 giờ (2 ngày) trường không tiếp nhận/xử lý → kích hoạt Báo động đỏ khóa cứng mã băm trên bảng Sở → Sở ban hành **Văn bản khẩn** (chuẩn thể thức NĐ 30/2020/NĐ-CP, tiêu đề **ỦY BAN NHÂN DÂN THÀNH PHỐ HỒ CHÍ MINH — SỞ GIÁO DỤC VÀ ĐÀO TẠO**) gửi thẳng về Bảng Điều Phối Hiệu trưởng (`POST /api/v1/doet/directives`).
4. **Ngoại lệ duy nhất đúng luật (Điều 18 Luật Tố cáo 2018):** Chỉ khi người bị tố cáo là chính Hiệu trưởng / Ban Giám hiệu, hồ sơ thuộc thẩm quyền trực tiếp Giám đốc Sở GD&ĐT và được mã hóa bằng **Hybrid RSA-2048-OAEP(SHA-256)** (trường bị chặn `403`).
