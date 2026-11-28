# STEG-SHIELD 3.0 — QUY TRÌNH 5 BƯỚC BẢO VỆ NẠN NHÂN & VÒNG ĐỜI DỮ LIỆU
## Tài liệu Đặc tả Chuẩn MVP & Hướng dẫn Nghiệp vụ Can thiệp Sớm Bạo lực Học đường
**Dự án:** STEG-SHIELD 3.0 (Data for Life 2026 — Top 30 Finalist)  
**Tác giả:** Đội ngũ Phát triển STEG-SHIELD  
**Cập nhật lần cuối:** 05/11/2026

---

## MỤC LỤC
1. [Sứ mệnh & Nguyên lý Cốt lõi](#1-sứ-mệnh--nguyên-lý-cốt-lõi)
2. [Quy trình 5 Bước Bảo vệ An toàn Nạn nhân](#2-quy-trình-5-bước-bảo-vệ-an-toàn-nạn-nhân)
3. [Thang Độ Lộ 0–3 (Exposure Scale) & Kịch bản Can thiệp Mù](#3-thang-độ-lộ-03-exposure-scale--kịch-bản-can-thiệp-mù)
4. [Chế độ Theo dõi Thầm lặng (Observe Mode) & Nạn nhân Định tốc độ](#4-chế-độ-theo-dõi-thầm-lặng-observe-mode--nạn-nhân-định-tốc-độ)
5. [Chính sách Vòng đời Dữ liệu theo Nghị định 13/2023/NĐ-CP & Luật Trẻ em 2016](#5-chính-sách-vòng-đời-dữ-liệu-theo-nghị-định-132023nđ-cp--luật-trẻ-em-2016)
6. [Hệ thống 3 Tầng Cảnh báo Sớm (3-Tier Early Warning System)](#6-hệ-thống-3-tầng-cảnh-báo-sớm-3-tier-early-warning-system)
7. [Ma trận Phản biện Hùng biện A/B (Bẻ gãy điểm mù Mentor)](#7-ma-trận-phản-biện-hùng-biện-ab-bẻ-gãy-điểm-mù-mentor)

---

## 1. SỨ MỆNH & NGUYÊN LÝ CỐT LÕI

### 1.1. Sứ mệnh
Bạo lực học đường không chỉ là xung đột thể chất, mà là một cuộc chiến ngầm về tâm lý. UNESCO (2019): cứ 1/3 học sinh bị bắt nạt ở trường ít nhất 1 lần/tháng; UNICEF U-Report Việt Nam (2019): 75% nạn nhân bắt nạt trực tuyến KHÔNG biết đường dây trợ giúp — trẻ im lặng vì hai nỗi sợ lớn nhất:
1. **Sợ bị trả thù tàn khốc hơn:** Kẻ bắt nạt giật điện thoại ngay trên tay hoặc đứng phía sau nhìn thấy màn hình báo cáo.
2. **Sợ bị lộ bí mật đời tư:** Thầy cô gọi lên phòng giám thị chất vấn công khai trước mặt cả lớp hoặc IT trường đọc được nội dung báo cáo thô.

STEG-SHIELD 3.0 ra đời để giải quyết triệt để hai nỗi sợ này bằng triết lý:
> **"Không tạo thêm một website xa lạ. Biến luồng công việc học tập hàng ngày (K12Online/vnEdu) thành chiếc khiên bảo vệ vô hình."**

### 1.2. Ba Nguyên Lý Bất Biến
1. **Zero-Knowledge Architecture:** Phía học sinh tự mã hóa AES-256-GCM và giấu dữ liệu bằng LSB Steganography vào ảnh bài tập toán học. Server trường học chỉ nhận được file ảnh hợp lệ, quản trị viên máy chủ không thể đọc được nội dung nếu không có khóa phân quyền.
2. **Tàng hình & Panic Mode < 0.1s:** Giao diện bên ngoài là bài nộp toán 11. Khi có kẻ đứng sau hoặc cố tình giật máy, một tổ hợp phím `Ctrl + Shift + X` lập tức xóa bộ nhớ tạm và hiển thị đề kiểm tra giữa kỳ 45 phút.
3. **Can thiệp Nhãn Trung Tính:** Nhà trường can thiệp bằng các sự kiện đại trà thường quy, không bao giờ mời học sinh lên phòng riêng đối chất nếu chưa có chứng cứ khách quan độc lập.

---

## 2. QUY TRÌNH 5 BƯỚC BẢO VỆ AN TOÀN NẠN NHÂN

```
[ BƯỚC 1: TIẾP NHẬN ẨN ]
  -> Học sinh nộp bài tập Toán trên K12Online (Mã hóa AES-256 + Giấu tin LSB)
  -> Không lưu IP, băm SHA-256 one-way, có Panic Mode thoát hiểm tức thì
            │
            ▼
[ BƯỚC 2: PHÂN CẤP TỰ ĐỘNG BẰNG AI ]
  -> PhoBERT-base fine-tuned nhận diện 5 cấp độ (Macro F1 = 0.7453, test 166 độc lập, seed 2026)
  -> Xác định từ khóa nguy cơ, tự động kích hoạt SLA đếm ngược (L4 24h · L3 48h · L2 72h)
            │
            ▼
[ BƯỚC 3: NẠN NHÂN ĐỊNH TỐC ĐỘ (VICTIM-PACED) ]
  -> Nạn nhân tự chọn: "Chỉ ghi nhận (Observe Mode)" hoặc "Yêu cầu can thiệp"
  -> Tôn trọng quyền tự chủ theo Luật Trẻ em 2016 Điều 43
            │
            ▼
[ BƯỚC 4: HÀNH ĐỘNG THEO THANG ĐỘ LỘ (0 - 3) ]
  -> Chọn kịch bản can thiệp: Mức 0 (Vô hình) -> Mức 1 (Phủ sương) -> Mức 2 -> Mức 3
  -> Dùng "Nhãn trung tính", gắn hành động vào nề nếp toàn trường
            │
            ▼
[ BƯỚC 5: GIỮ AN TOÀN HẬU KỲ & HỦY DỮ LIỆU ]
  -> Theo dõi chỉ số rủi ro lớp học trên Heatmap trong 30 ngày tiếp theo
  -> Tự động hủy vĩnh viễn dữ liệu nhạy cảm sau 90 ngày (NĐ 13/2023/NĐ-CP)
```

---

## 3. THANG ĐỘ LỘ 0–3 (EXPOSURE SCALE) & KỊCH BẢN CAN THIỆP MÙ

Thang độ lộ là sáng kiến độc quyền nhằm ngăn chặn hiện tượng kẻ bắt nạt suy đoán ra người báo cáo:

| Mức Độ Lộ | Tên Gọi | Định Nghĩa & Cách Thức Triển Khai | Kịch Bản Cụ Thể Trong Thực Tế |
| :---: | :---: | :--- | :--- |
| **Mức 0** | **Vô hình** *(Invisible)* | Quan sát thụ động 100%. Tuyệt đối KHÔNG tiếp xúc học sinh, không gửi thông báo lớp. | Điều động bảo vệ tăng cường tuần tra bãi đất trống sau trường lúc 16h45. Trích xuất camera hành lang tầng 2 âm thầm. |
| **Mức 1** | **Phủ sương** *(Smokescreen)* | Tổ chức hoạt động diện rộng toàn khối hoặc toàn trường để ngụy trang hành động can thiệp. | Giám thị kiểm tra đột xuất nề nếp tư trang của TOÀN BỘ khối 10 để thu hồi hung khí/điện thoại mà không nhắm vào lớp hay cá nhân nào. |
| **Mức 2** | **Tiếp cận 1 chiều** *(One-Way Outreach)* | GVCN hoặc cán bộ tâm lý tiếp cận nạn nhân dưới danh nghĩa công việc học tập bình thường. | GVCN nhờ học sinh ở lại 10 phút sau giờ học để hỗ trợ phân loại phiếu bài tập Toán giữa kỳ, từ đó lắng nghe tâm tư một cách tự nhiên. |
| **Mức 3** | **Can thiệp trực diện** *(Direct Action)* | Chỉ kích hoạt khi có chứng cứ khách quan độc lập hoặc nguy cơ thương tích cấp bách, có BGH phê duyệt. | Mời phụ huynh hai bên cùng lực lượng chức năng làm việc trên cơ sở chứng cứ camera/tin nhắn, có kế hoạch bảo vệ đưa đón nạn nhân 24/7. |

---

## 4. CHẾ ĐỘ THEO DÕI THẦM LẶNG (OBSERVE MODE) & NẠN NHÂN ĐỊNH TỐC ĐỘ

### 4.1. Bản chất của Observe Mode
Nhiều nạn nhân gửi báo cáo chỉ với mong muốn: *"Em muốn nhà trường biết chuyện này đang xảy ra, nhưng xin đừng làm gì vội vì nếu thầy cô can thiệp ngay bây giờ, nhóm bạn sẽ biết ngay là em nói và em sẽ bị đánh thừa sống thiếu chết."*

Nếu hệ thống ép buộc phải gửi cảnh báo ngay, nạn nhân sẽ chọn **im lặng**.

### 4.2. Cơ chế vận hành của nút "Chỉ ghi nhận"
- Khi học sinh hoặc giáo viên chọn **Observe Mode (Chỉ ghi nhận)**:
  1. Dữ liệu được đưa vào danh sách theo dõi thầm lặng (`monitoring`).
  2. Không gửi SMS, email hay bất kỳ thông báo nào đến phụ huynh hay học sinh khác.
  3. Hệ thống tích lũy trọng số tín hiệu: nếu lớp học đó tiếp tục xuất hiện các tín hiệu phụ (từ khóa tiêu cực gia tăng, điểm rủi ro Heatmap vượt 80%), hệ thống sẽ tự động đề xuất nâng cấp can thiệp theo Mức 1 (Phủ sương).

---

## 5. CHÍNH SÁCH VÒNG ĐỜI DỮ LIỆU THEO NGHỊ ĐỊNH 13/2023/NĐ-CP & LUẬT TRẺ EM 2016

STEG-SHIELD 3.0 được thiết kế tuân thủ nghiêm ngặt các quy định pháp luật Việt Nam về bảo vệ dữ liệu cá nhân và bảo vệ trẻ em:

```
[ 1. Thu thập tối thiểu ] ──> [ 2. Lưu trữ mã hóa ] ──> [ 3. Xử lý bảo mật ] ──> [ 4. Tự động tiêu hủy ]
(Zero-Knowledge, không IP)   (AES-256-GCM, ảnh LSB)   (Phân quyền đa tầng GVCN)     (Hủy sạch sau 90 ngày)
```

1. **Nguyên tắc Giới hạn Thu thập (Nghị định 13/2023/NĐ-CP Điều 9):**
   - Không thu thập địa chỉ IP công khai, không định danh phần cứng máy tính.
   - Băm SHA-256 một chiều để chống spam rate-limiting mà không truy vết danh tính cá nhân.
2. **Quyền Bí Mật Đời Sống Riêng Tư (Luật Trẻ em 2016 Điều 43):**
   - Trẻ em có quyền được giữ bí mật thông tin khi tố cáo bạo lực học đường.
   - Báo cáo giấu tin trong ảnh đảm bảo ngay cả quản trị viên hệ thống thông tin nhà trường cũng không thể tiếp cận dữ liệu plaintext.
3. **Môi Trường Giáo Dục An Toàn (Nghị định 80/2017/NĐ-CP):**
   - Đảm bảo quy trình xử lý nội bộ mang tính giáo dục, phục hồi và ngăn ngừa rủi ro tái diễn.
4. **Vòng đời Tiêu hủy Dữ liệu (Nghị định 13/2023/NĐ-CP Điều 14):**
   - Sau khi một hồ sơ can thiệp được đánh dấu `Đã giải quyết (Resolved)`, toàn bộ bằng chứng âm thanh, văn bản giải mã và metadata chi tiết sẽ được tự động xóa vĩnh viễn khỏi cơ sở dữ liệu sau **90 ngày**. Hệ thống chỉ lưu giữ chỉ số thống kê rủi ro vĩ mô vô danh tính cho lớp học.

---

## 6. HỆ THỐNG 3 TẦNG CẢNH BÁO SỚM (3-TIER EARLY WARNING SYSTEM)

Để phòng ngừa từ sớm, từ xa trước khi bạo lực bùng phát thành xô xát thể xác, STEG-SHIELD 3.0 vận hành 3 tầng cảnh báo song song:

- **Tầng 1: Điều phối SLA (Phản ứng nhanh từng vụ việc):**
  - Đồng hồ đếm ngược thời gian thực cho từng báo cáo: Cấp 4 (hạn 24h), Cấp 3 (hạn 48h), Cấp 2 (hạn 72h).
  - Đảm bảo không có bất kỳ báo cáo nào bị rơi vào "quên lãng".
- **Tầng 2: Chủ động Phân tích Xu hướng Lớp học (Heatmap Anomaly Detection):**
  - Tổng hợp tần suất từ khóa tiêu cực theo lớp học trong 7 ngày gần nhất.
  - Cảnh báo bất thường khi một lớp học tăng vọt tỷ lệ rủi ro (ví dụ: Lớp 10A1 tăng +14%), giúp GVCN chủ động điều chỉnh nề nếp sinh hoạt trước khi có học sinh bị thương tích.
- **Tầng 3: An toàn Hệ thống & Toàn vẹn Mã hóa (System Security & Trust Integrity):**
  - Giám sát tấn công từ chối dịch vụ (Rate limit: tối đa 10 báo cáo/phút/lớp).
  - Xác thực chữ ký số ảnh LSB và tính toàn vẹn của thuật toán mã hóa AES-256-GCM.

---

## 7. MA TRẬN PHẢN BIỆN HÙNG BIỆN A/B (BẺ GÃY ĐIỂM MÙ MENTOR)

Khi thuyết trình trước Hội đồng Giám khảo, hãy sử dụng kỹ thuật hùng biện **"Công nhận câu hỏi rất hay — Sau đó chứng minh tư duy truyền thống đã lỗi thời"**:

### Câu hỏi 1 của Mentor:
*"Website trường học sinh không lên chat, không tương tác, lấy đâu ra đầu vào? Dấu form trên website làm gì?"*
- **Lỗ hổng của Mentor:** Đang nghĩ website trường chỉ là trang web đọc tin tức (News portal).
- **Cách phản biện:**
  > *"Thưa BGK, website trường hiện nay không chỉ để đọc tin, mà nó tích hợp Cổng học liệu điện tử, Sổ liên lạc điện tử (như K12Online, vnEdu) — nơi chúng em PHẢI truy cập hàng ngày để xem điểm, nộp bài tập, làm khảo sát. Việc giấu form báo cáo sau bài nộp Toán học 11 là vỏ bọc tự nhiên và hoàn hảo nhất. Học sinh truy cập mỗi ngày không ai nghi ngờ, kẻ bắt nạt nhìn qua vai cũng chỉ thấy chúng em đang nộp bài tập."*

### Câu hỏi 2 của Mentor:
*"Tại sao phải giấu tin (Steganography)? Làm một cái Google Form ẩn danh là xong, giấu tin để làm gì?"*
- **Lỗ hổng của Mentor:** Không hiểu nỗi sợ bị cưỡng đoạt thiết bị tại trận và hiệu ứng người ngoài cuộc (Bystander effect).
- **Cách phản biện:**
  > *"Thưa BGK, một cái Google Form mang chữ 'BÁO CÁO BẠO LỰC' màu đỏ đập vào mắt người đứng cách 2 mét. Nếu kẻ bắt nạt bất ngờ giật máy, nạn nhân sẽ bị đánh ngay tại chỗ. STEG-SHIELD có Panic Mode < 0.1s biến màn hình thành bài thi Toán, xóa sạch bộ nhớ tạm. Thứ hai, Google Form lưu dữ liệu thô ở server trường, IT trường đọc được hết. Với kiến trúc Zero-Knowledge của chúng em, dữ liệu được giấu vào ảnh và mã hóa AES-256 ngay trên trình duyệt, không ai có thể giải mã trái phép."*

### Câu hỏi 3 của Mentor:
*"Xử lý xong thì kẻ bắt nạt cũng biết ngay ai báo cáo, giấu lúc đầu có tác dụng gì?"*
- **Lỗ hổng của Mentor:** Nghĩ rằng can thiệp bạo lực học đường là gọi hai đứa lên phòng giám thị cãi nhau.
- **Cách phản biện:**
  > *"Thưa BGK, đó là cách xử lý truyền thống đã khiến bao nhiêu học sinh bị trả thù thảm khốc hơn. Trong STEG-SHIELD 3.0, chúng em xây dựng Thang độ lộ 0–3 và cơ chế Can thiệp mù (Blind Intervention Script). Thầy cô can thiệp bằng cách kiểm tra nề nếp toàn khối, đổi ca bảo vệ tuần tra, sinh hoạt chủ đề lớp — dùng 'Nhãn trung tính' để xử lý tận gốc mà kẻ bắt nạt không thể nào biết được nguồn tin đến từ đâu."*

---
*Bản quyền tài liệu thuộc về Nhóm Dự án STEG-SHIELD 3.0 — Data for Life 2026.*
