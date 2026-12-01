# TỜ TRÌNH (bản in cho BGH — 2 trang, in khổ A4)

> **Hướng dẫn dùng:** in 2 bản, ký trình ngày 02/12/2026. Các chỗ `【…】` điền tay
> trước buổi họp (số liệu khảo sát nếu có, tên người trực). Tài liệu kèm:
> `BIEN_BAN_DANH_GIA_THI_DIEM.md` (biên bản có chỗ ký) + `BO_TRINH_BGH.pptx` (chiếu).

---

**ỦY BAN NHÂN DÂN THÀNH PHỐ HỒ CHÍ MINH**
**SỞ GIÁO DỤC VÀ ĐÀO TẠO**
**TRƯỜNG THPT DƯƠNG VĂN THÌ**

**CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM**
**Độc lập — Tự do — Hạnh phúc**

Số: ___/2026/BB-STEG-SHIELD — TP. Thủ Đức, ngày ___ tháng 12 năm 2026

# TỜ TRÌNH
## Về việc tiếp tục triển khai cổng tiếp nhận tự nguyện STEG-SHIELD tại trường THPT Dương Văn Thì và đề xuất nhân rộng

**Kính gửi:** Ban Giám hiệu Trường THPT Dương Văn Thì

### 1. Mục đích

Tiếp nối kế hoạch thí điểm đã được nhà trường phê duyệt (kế hoạch hoạt động ngày
12/10/2026, trích dẫn thông báo Top 60 cuộc thi Data for Life của C06 — Bộ Công an
ngày 09/10/2026), nhóm học sinh STEG-SHIELD trình Ban Giám hiệu báo cáo kết quả thí
điểm giai đoạn 20/10 → 13/11/2026 và đề xuất phương án tiếp tục.

### 2. Bản chất giải pháp (đọc trước 30 giây để tránh hiểu nhầm)

- **KHÔNG phải hệ thống giám sát:** không quét máy, không theo dõi tài khoản, không
  đọc dữ liệu học sinh, không cài phần mềm vào thiết bị nào.
- **LÀ cổng tiếp nhận TỰ NGUYỆN:** học sinh chủ động gửi tin khi em muốn — nằm ẩn
  trong cổng học tập hiện có của trường, dưới dạng "ảnh bài tập" đã mã hóa ngay trên
  máy học sinh (chuẩn AES-256), server không giữ khóa, không đọc được nội dung.
- **Trường giữ quyền quyết định tuyệt đối:** mọi báo cáo chỉ là TÍN HIỆU; việc xử lý
  theo quy trình 5 bước + quy trình an toàn nạn nhân do BGH phê duyệt; tin không kèm
  bằng chứng chỉ ở chế độ "Chỉ ghi nhận — theo dõi".
- **Chi phí:** ~0 đồng/năm (hạ tầng free); không mua sắm thiết bị; không đòi thêm
  biên chế.

### 3. Kết quả đã có (kèm minh chứng trong hồ sơ)

| Nội dung | Kết quả |
|---|---|
| Phạm vi thí điểm | Toàn trường khối 10–12, ra mắt 20/10/2026 |
| Đánh giá sau thí điểm | 16–20/11/2026 |
| AI phân loại 5 mức | F1 0,7453 (bằng chứng metrics.json, code mở GitHub DTF_BLHD) |
| Kiểm định kỹ thuật | 59/59 test backend + 40/40 test frontend + 2 bộ kiểm định chuỗi ZK PASS |
| Điều phối khẩn cấp | Cấp 3/4 → email + SMS BGH < 60 giây (demo trực tiếp tại buổi họp) |
| An toàn nạn nhân | Quy trình 5 nguyên tắc + theo dõi trả đũa 3/7/30 ngày + chế độ "Chỉ ghi nhận" |
| Số liệu thí điểm | 【điền: số báo cáo hợp lệ, tỷ lệ SLA, số vụ đã xử lý — lấy từ dashboard/Google Sheet】 |

### 4. Đề xuất — Ban Giám hiệu xem xét quyết định 4 việc

1. **Tiếp tục duy trì** cổng tiếp nhận ở trạng thái hoạt động thường lệ sau thí điểm
   (không dừng, không mở rộng tính năng mới trong học kỳ II).
2. **Phê duyệt quy trình vận hành** 5 bước + quy trình an toàn nạn nhân (Phụ lục A
   trong cẩm nang đã bàn giao; SLA: L4 24h · L1 24h · L2/L3 48h).
3. **Chỉ định tổ trực:** 1 thành viên BGH chịu trách nhiệm tổng; GVCN trực lớp;
   Tổ tư vấn tâm lý trực phản hồi — tên cụ thể điền tại biên bản.
4. **Ký biên bản đánh giá thí điểm** (kèm tờ trình này) làm căn cứ:
   - gửi báo cáo Sở GD&ĐT TP.HCM theo lộ trình đã định (sau 23/11);
   - hỗ trợ nhóm học sinh trình bày tại Triển lãm TECHFEST (Data for Life — Top 30)
     đầu tháng 12/2026;
   - làm cơ sở đề xuất nhân rộng 5–10 trường trên địa bàn TP. Thủ Đức.

### 5. Cam kết của nhóm

- Bảo mật thông tin; không tự ý thay đổi hệ thống khi chưa có chấp thuận;
  mọi thao tác có nhật ký kiểm tra (audit log).
- Bàn giao toàn bộ tài khoản, mã bảo mật (bản giấy) cho BGH quản lý qua trình
  quản lý mật khẩu; nhóm chỉ hỗ trợ kỹ thuật khi được yêu cầu.
- Dữ liệu thuộc sở hữu nhà trường; tự hủy theo NĐ 13/2023 (hồ sơ đã giải quyết
  tự hủy sau 90 ngày — thiết kế sẵn).

| **ĐẠI DIỆN NHÓM STEG-SHIELD** | **GV HƯỚNG DẪN** | **TM. BAN GIÁM HIỆU** |
|---|---|---|
| (Ký, ghi rõ họ tên) | 【tên GVHD】 (Ký) | (Ký, đóng dấu nếu cần) |

*Phụ lục đính kèm: Biên bản đánh giá thí điểm (1 trang) · Cẩm nang vận hành ·
Hồ sơ bằng chứng kỹ thuật (GitHub DTF_BLHD).*
