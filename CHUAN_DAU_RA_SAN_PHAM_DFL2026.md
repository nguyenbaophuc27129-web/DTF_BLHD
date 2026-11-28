# STEG-SHIELD 2.0 — HỒ SƠ CHUẨN ĐẦU RA SẢN PHẨM (OFFICIAL PRODUCT DELIVERABLES)
**CUỘC THI TÌM KIẾM GIẢI PHÁP CÔNG NGHỆ DỮ LIỆU VÌ CUỘC SỐNG — DATA FOR LIFE 2026 (TOP 30)**  
**ĐƠN VỊ THỰC HIỆN: THPT DƯƠNG VĂN THÌ (TP. THỦ ĐỨC, TP. HỒ CHÍ MINH)**

---

## MỤC LỤC HỒ SƠ
1. **PHẦN A — ĐỊA CHỈ TRUY CẬP SẢN PHẨM & RUNBOOK DEMO SỐNG**
2. **PHẦN B — BÁO CÁO KẾT QUẢ MÔ HÌNH TRÍ TUỆ NHÂN TẠO (PHOBERT AI EVALUATION)**
3. **PHẦN C — BẢNG ĐẶC TẢ NGHIỆM THU MVP 4 TẦNG & PHÁP LÝ (FEASIBILITY)**
4. **PHẦN D — KỊCH BẢN TRÌNH DIỄN 10 PHÚT TRONG PHÒNG THI (5 KHOẢNH KHẮC TIỀN TỆ)**
5. **PHẦN E — BẢN TÓM TẮT 1 TRANG (EXECUTIVE SUMMARY) NỘP BGK & SỞ GD&ĐT**

---

# PHẦN A — ĐỊA CHỈ TRUY CẬP SẢN PHẨM & RUNBOOK DEMO SỐNG

### 1. Bản đồ cổng truy cập (Live URLs / Localhost)

| Phân hệ | Đường dẫn truy cập | Đối tượng | Mô tả chức năng |
|---|---|---|---|
| **Cổng ngụy trang trường** | `http://localhost:3001/` | Học sinh | Website trường THPT Dương Văn Thì. Nhấn giữ 3 giây logo/chân trang hoặc quét QR để mở Cổng tiếp nhận. |
| **Cổng báo cáo an toàn** | `http://localhost:3001/secure-portal` | Học sinh / Nạn nhân / Bystanders | Ghi âm 20s, chụp ảnh, nhập tin nhắn, ô liên hệ tự nguyện. Mã hóa AES-256 + giấu tin LSB vào ảnh cover. Chạm 3 ngón thoát hiểm. |
| **Dashboard quản trị trường** | `http://localhost:3001/dashboard` | BGH / GVCN / Chuyên viên tâm lý | Danh sách báo cáo metadata, chip đếm ngược SLA, Radar Cảnh báo sớm. |
| **Bản đồ nhiệt School Heatmap** | `http://localhost:3001/dashboard/stats` | BGH / Tổ tư vấn | Ma trận phân bổ bạo lực trắng (C1-2) theo lớp, phát hiện điểm nóng trước khi leo thang. |
| **Chi tiết giải mã & XAI** | `http://localhost:3001/dashboard/reports/[id]` | Cán bộ có mã bảo mật | Giải mã client-side, hiển thị âm thanh/liên hệ, tô đỏ từ khóa rủi ro, **Kịch bản Can thiệp Trắng độ lộ 0–1**. |
| **Onboarding trường mới 30p** | `http://localhost:3001/onboarding` | Khách / BGK / Trường bạn | Tạo slug trường, sinh mã QR động SVG, In poster A4, lấy mã nhúng `embed.js` 3KB. |
| **Tra cứu biên nhận bảo mật** | `http://localhost:3001/verify` | Công khai | Tra cứu thời điểm nộp và tính toàn vẹn bằng mã hash SHA-256 (Zero-Knowledge). |
| **Backend API Server** | `http://localhost:8000/docs` | Hệ thống | FastAPI OpenAPI Swagger, 47 test tự động. |

> **Lưu ý trình diễn (29/11):** các URL `localhost` là chế độ **offline kit** — phương án CHÍNH tại
> gian hàng TECHFEST (laptop + hotspot riêng, không phụ thuộc wifi hội trường, chi phí 0đ).
> Khi hạ tầng cloud được kích hoạt sẽ bổ sung tên miền công khai.

### 2. Lệnh khởi động nhanh sản phẩm trên máy tính
```bash
# Cửa sổ 1: Khởi động Backend API (Port 8000)
cd "c:\Users\Admin\Desktop\DỰ ÁN AI 2025-2026\BLHĐ\steg-shield\backend"
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Cửa sổ 2: Khởi động Frontend Web App (Port 3001)
cd "c:\Users\Admin\Desktop\DỰ ÁN AI 2025-2026\BLHĐ\steg-shield\frontend"
npm run dev
```

---

# PHẦN B — BÁO CÁO KẾT QUẢ MÔ HÌNH AI (PHOBERT-BASE EVALUATION)

### 1. Bảng số liệu chính thức (Chạy trên tập Test độc lập 166 câu — Seed 2026)

* **Bộ dữ liệu chuẩn hóa v2:** 1.658 câu tiếng Việt thực tế học đường Gen Z (gồm ViHSD quy đổi có audit trail + 300 câu chửi viết tắt ngắn cân bằng nhãn + 298 câu slang học sinh thật).
* **Tách tập phân tầng:** Train: 1.326 (80%) · Validation: 166 (10%) · Test: 166 (10%).

| Chỉ số đánh giá | Lần 1 (01/11) | Lần 2 (01/11) | **Lần 3 Chính thức (02/11)** | Đánh giá xu hướng |
|---|---|---|---|---|
| **Macro F1-Score** | 0.3999 | 0.5601 | **0.7453** | 🟢 **Tăng +86%** so với lần 1 |
| **Weighted F1-Score** | 0.4749 | 0.6560 | **0.7423** | 🟢 Cân bằng đều giữa các lớp |
| **Accuracy (Độ chính xác)** | 0.5366 | 0.6838 | **0.7410** | 🟢 Đạt chuẩn triển khai thực tế |
| **Recall Cấp 4 (Bạo lực vật lý)** | 0.8000 | 0.6000 | **0.8750 (87.5%)** | 🔴 **Tối ưu an toàn tính mạng** |
| **Recall Cấp 3 (Đe dọa danh dự)** | 0.5560 | 0.9000 | **0.8125 (81.3%)** | 🟠 Không bỏ sót tống tiền/ảnh nhạy cảm |
| **Recall Cấp 1 (Mâu thuẫn nhỏ)** | 0.1000 | 0.0000 | **0.9333 (93.3%)** | 🟢 Cứu thành công lớp bị sập |
| **Recall Cấp 0 (Bình thường)** | 0.0000 | 0.5900 | **0.7600 (76.0%)** | 🟢 Lọc sạch chat thông thường |
| **Recall Cấp 2 (Tẩy chay/nói xấu)**| 0.8000 | 0.8300 | **0.6400 (64.0%)** | 🟡 Đánh đổi class-weight ưu tiên C3/C4 |

### 2. Triết lý "Recall-First" giải trình trước Ban Giám Khảo
* Trong bài toán bảo vệ học sinh, **bỏ lọt 1 vụ đánh nhau nguy hiểm hơn nhiều việc báo động thừa một mâu thuẫn nhỏ**.
* Hệ thống sử dụng `Class-Weighted Loss` (trọng số nghịch đảo tần suất) để ép mô hình đạt **Recall 87.5% ở Cấp 4** và **81.3% ở Cấp 3**. Mọi báo cáo Cấp 3 và 4 đều kích hoạt cảnh báo BGH dưới 60 giây.
* **Cơ chế dự phòng kép (Dual-Engine Fallback):** Khi mất kết nối cloud AI, hệ thống tự động fallback về bộ quy tắc từ điển 100+ từ khóa tiếng lóng Gen Z trên RAM, đảm bảo 0% thời gian chết (zero downtime).

---

# PHẦN C — BẢNG ĐẶC TẢ NGHIỆM THU MVP 4 TẦNG & PHÁP LÝ

### 1. Bảng đối chiếu 4 Tầng tính năng

```mermaid
flowchart TD
    subgraph T1["TẦNG 1: GIAO DIỆN NGỤY TRANG (Học sinh)"]
        A["Website trường học"] -->|Giữ 3s logo / Chân trang| B["Cổng ẩn Secure Portal"]
        B -->|Chạm 3 ngón / Ctrl+Shift+X| C["Panic Mode <0.1s: Màn hình Toán/Văn"]
    end

    subgraph T2["TẦNG 2: BẢO MẬT PHÍA THIẾT BỊ (Edge Computing)"]
        D["Lời kể + Ảnh + Ghi âm 20s + Ô liên hệ"] -->|WebCrypto AES-256-GCM| E["Ciphertext trên RAM"]
        E -->|LSB Steganography| F["Ảnh bài tập chứa tin SGSH"]
        F -->|Băm SHA-256| G["Bằng chứng toàn vẹn (NĐ 13/2023)"]
    end

    subgraph T3["TẦNG 3: MÁY CHỦ MÙ & AI (Zero-Knowledge)"]
        H["Server nhận ảnh cover"] -->|Device Fingerprint| I{"Kiểm tra Trust Score"}
        I -->|Spam dồn dập| J["Shadow-ban tàng hình"]
        I -->|Hợp lệ| K["PhoBERT AI + School Heatmap"]
        K -->|Gom mầm mống C1-2| L["AI Early Warning Radar Lớp 10A1"]
    end

    subgraph T4["TẦNG 4: ĐIỀU PHỐI & NHÀ TRƯỜNG"]
        M["Dashboard Nhà trường"] -->|Nhập Private Key| N["Giải mã client-side"]
        N --> O["XAI tô đỏ từ khóa rủi ro"]
        N --> P["Kịch bản Can thiệp Trắng độ lộ 0-1"]
        M --> Q["Onboarding trường mới 30 phút"]
    end

    T1 --> T2 --> T3 --> T4
```

### 2. Căn cứ Pháp lý vững chắc
1. **Nghị định 13/2023/NĐ-CP (Bảo vệ dữ liệu cá nhân):** Hình ảnh thương tích, ghi âm và nội dung bạo lực là dữ liệu cá nhân nhạy cảm. STEG-SHIELD mã hóa AES-256 ngay trên RAM học sinh, máy chủ lưu trữ dạng Zero-Knowledge, bảo vệ tuyệt đối nhà trường trước trách nhiệm pháp lý lộ lọt dữ liệu.
2. **Nghị định 80/2017/NĐ-CP (Môi trường giáo dục an toàn, lành lành):** Điều phối thông tin khẩn cấp L3/L4 đến Ban giám hiệu trong <60 giây; tự động kích hoạt kịch bản can thiệp trắng bảo vệ nạn nhân không bị trả thù.

---

# PHẦN D — KỊCH BẢN TRÌNH DIỄN 10 PHÚT TRONG PHÒNG THI

* **Chuẩn bị thiết bị:** 
  - Máy A (Điện thoại học sinh): Đang mở trang chủ trường.
  - Máy B (Laptop chiếu màn hình): Mở Dashboard quản trị trường.
  - Đồng hồ bấm giây chiếu góc màn hình.

| Phút | Nội dung trình bày & Thao tác | Điểm nhấn "Đốn tim" BGK |
|---|---|---|
| **0:00 – 1:30** | **Thỏa thuận mô hình:** Khẳng định giải pháp là Cổng tiếp nhận tự nguyện (Reporting Mechanism), KHÔNG xâm phạm quyền riêng tư hay cài cắm gián điệp. Bẻ gãy nhận xét "Website trường ai vào" bằng thực tế Cổng học liệu vnEdu/K12. | Chặn đứng mọi nhầm lẫn về phạm trù đạo đức AI. |
| **1:30 – 3:30** | **Demo A/B & Thoát hiểm 3 ngón:**<br>1. So sánh: Form thường chữ to lộ liễu vs. Web trường ngụy trang.<br>2. Nhấn giữ 3 giây mở Cổng an toàn.<br>3. Giả vờ bị kẻ xấu giật máy: **Chạm 3 ngón tay trên màn hình** → Trong 0.08 giây, giao diện biến thành bài giải Toán Đại số 11, xóa sạch session. | Gây ấn tượng thị giác cực mạnh về tính thực chiến. |
| **3:30 – 6:00** | **Nộp báo cáo & Cảnh báo <60 giây:**<br>1. Nhập lời kể có từ lóng Gen Z + Bấm ghi âm 5 giây + Ô liên hệ tự nguyện.<br>2. Bấm "Mã hóa & Gửi": Đồng hồ bấm giây chạy.<br>3. Mở máy chủ cho BGK xem: Chỉ có 1 file ảnh bài tập xám xịt (Zero-Knowledge).<br>4. Đúng giây thứ 45: Email + SMS cảnh báo BGH ting ting trên điện thoại. | Khoảnh khắc "tiền tệ" số 1: Công nghệ hoạt động thật. |
| **6:00 – 8:00** | **Giải mã trước mặt BGK + XAI tô đỏ + Kịch bản can thiệp:**<br>1. Cố tình gõ sai mã bảo mật: Hệ thống từ chối mở (chứng minh mã hóa thật).<br>2. Nhập đúng mã: Bằng chứng hiện ra, audio phát rõ giọng nói.<br>3. PhoBERT XAI tô đỏ từ khóa đe dọa.<br>4. Chỉ vào **Kịch bản Can thiệp Trắng**: Gợi ý trích xuất camera hành lang vì lý do kiểm tra nề nếp để không lộ nạn nhân. | Khoảnh khắc số 3: AI có đạo đức và tính nhân văn. |
| **8:00 – 9:15** | **Số liệu AI & School Heatmap (Data for Life):**<br>1. Chiếu F1 0.7453 và ma trận nhầm lẫn 1.658 câu.<br>2. Mở School Heatmap: Chỉ vào Lớp 10A1 đang Cảnh báo Vàng vì 5 báo cáo mầm mống bạo lực trắng từ bystanders. | Trả lời đòn "Thế nào là cảnh báo sớm" bằng Dữ liệu. |
| **9:15 – 10:00** | **Tính khả thi (3 KHÔNG) & Câu chốt hạ cảm xúc:** Mở trang `/onboarding` sinh mã QR trong 5 giây, đọc câu chốt hạ "Quyền năng tàng hình để kêu cứu". | Kết thúc trọn vẹn trong tràng pháo tay. |

---

# PHẦN E — BẢN TÓM TẮT 1 TRANG (EXECUTIVE SUMMARY)

### TÊN DỰ ÁN: STEG-SHIELD 2.0
**HỆ THỐNG TIẾP NHẬN BÁO CÁO ẨN DANH & CẢNH BÁO SỚM BẠO LỰC HỌC ĐƯỜNG ỨNG DỤNG MẬT MÃ CLIENT-SIDE, GIẤU TIN VÀO ẢNH (STEGANOGRAPHY) VÀ AI PHOBERT**

* **Vấn đề giải quyết:** UNESCO (2019): 1/3 học sinh bị bắt nạt ở trường ít nhất 1 lần/tháng; UNICEF U-Report Việt Nam (2019): 75% nạn nhân bắt nạt trực tuyến không biết đường dây trợ giúp. Họ không dám lên tiếng vì sợ bị bắt quả tang tại chỗ, sợ quản trị viên làm lộ danh tính, và sợ bị trả thù sau khi nhà trường can thiệp.
* **Giải pháp đột phá 4 Tầng:**
  1. *Giao diện ngụy trang:* Nhúng script 3KB vào cổng học liệu trường, mở ẩn bằng nhấn giữ 3 giây, chế độ thoát hiểm Panic Mode 3 ngón tay (<0.1s).
  2. *Bảo mật phía thiết bị:* Mã hóa AES-256-GCM + Giấu tin LSB vào ảnh bài tập + SHA-256 đóng gói bằng chứng (WebCrypto API trên RAM điện thoại, chi phí 0đ).
  3. *Máy chủ Zero-Knowledge & PhoBERT:* Máy chủ chỉ lưu ảnh phong cảnh; AI nhận diện bạo lực trắng Gen Z (F1: 0.7453, Recall Cấp 4: 87.5%), gom nhặt dữ liệu người đứng xem tạo **School Heatmap** cảnh báo sớm mầm mống; tích hợp Device Fingerprint chống spam.
  4. *Điều phối can thiệp trắng:* Cảnh báo BGH <60 giây; giải mã client-side; cung cấp Kịch bản Can thiệp Trắng độ lộ 0–1 bảo vệ an toàn tuyệt đối cho nạn nhân.
* **Tính khả thi & Tác động xã hội:**
  - Không cần cài App, không cần máy chủ đắt tiền.
  - Chi phí vận hành ~0đ, sẵn sàng nhân rộng ra 10.000 trường học toàn quốc.
  - Đã thí điểm thực tế tại THPT Dương Văn Thì (TP. Thủ Đức, TP.HCM).
  - Nghiệm thu kỹ thuật: 59/59 Pytest, 40/40 Vitest, chuỗi kiểm định ZK đầu-cuối 10/10 + 11/11 PASS.
