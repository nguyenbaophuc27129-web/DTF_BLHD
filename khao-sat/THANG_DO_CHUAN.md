# THANG ĐO CHUẨN — STEG-SHIELD (bản 03/12/2026)

> **Thay đổi bản 03/12** (chuẩn hóa theo IEEE/APA, trước khi gửi khảo sát):
> câu "kênh ẩn" viết trung lập theo cơ chế (bỏ mồi "hoàn toàn", "kể cả admin");
> thang câu panic / báo mầm mống / mức cần thiết cân bằng 5 mức;
> bộ HS thêm câu sàng lọc truy cập cổng học tập (Câu 2) và thông báo hotline 111
> + phòng tham vấn ở trang cảm ơn; thêm dòng đồng thuận tự nguyện ở mô tả form.

> Mục đích: mọi con số "hiệu quả" nói với BGK phải đến từ một thang đo có định nghĩa rõ,
> có quy trình thu thập, có cách tính — không phải nhận định suông.
> Nguyên tắc đạo đức: ẩn danh tuyệt đối, không có câu nào nhận dạng cá nhân,
> có giấy đồng thuận của nhà trường khi khảo sát học sinh dưới 16 tuổi (NĐ 13/2023).

---

## TD1 — Ý CHÍ BÁO CÁO A/B (thang đo LÕI — trả lời trực tiếp câu hỏi Google Form)

**Câu hỏi khảo sát (đưa nguyên văn vào Google Form, chỉ 5 câu cho HS làm nhanh):**

- Q1. *Nếu em chứng kiến hoặc gặp bạo lực học đường, em sẽ báo qua Google Form ẩn danh của trường*
  → C: Tôi sẽ gửi ngay / Cân nhắc / Có thể không gửi / Chắc chắn không gửi
- Q2. *Nếu trường có một kênh ẩn giấu trong cổng học tập (màn hình chỉ hiển thị nội dung bài tập,
  nội dung báo cáo được mã hóa ngay trên thiết bị của em trước khi gửi đi, hệ thống không lưu
  thông tin nhận dạng người gửi), em sẽ báo*
  → C: Tôi sẽ gửi ngay / Cân nhắc / Có thể không gửi / Chắc chắn không gửi
- Q3. *"Tôi tin nội dung báo cáo qua kênh ẩn đó sẽ không bao giờ bị lộ danh tính."*
  → Likert 5: Hoàn toàn đồng ý — Đồng ý — Trung lập — Không đồng ý — Hoàn toàn không đồng ý
- Q4. *"Nguyên nhân lớn nhất khiến em không báo bạo lực học đường là gì?"*
  → C: Sợ bị phát hiện khi đang gửi / Sợ nội dung bị lộ / Sợ bị trả thù sau khi nhà trường xử lý /
  Nghĩ báo cũng vô ích / Không gặp trường hợp nào
- Q5. *(tự do, không bắt buộc)* Em muốn kênh báo cáo có thêm gì?

**Cách tính:**
- Tỷ lệ sẵn sàng gửi = (Tôi sẽ gửi ngay + Cân nhắc) / tổng trả lời — tính riêng Q1 (form) và Q2 (kênh ẩn).
- **Chỉ số Delta = %Q2 − %Q1** — đây là con số CHỐT ĐÒN Google Form. Ghi vào `01_TRA_LOI_GOOGLE_FORM.md` mục 4 Lớp 1 + poster + pitch.
- Niềm tin Q3: trung bình Likert (5 = hoàn toàn đồng ý) ± độ lệch chuẩn, chuẩn hóa 0–100.
- Q4: phân bố nguyên nhân — dùng cho data story ("nỗi sợ số 1 là gì").

**Mẫu lượng:** toàn trường khối 10–12; mục tiêu ≥ 300 phiếu hợp lệ (loại phiếu tick tất cả câu trong < 10 giây).
**Báo cáo:** `khao-sat/tong_hop_khao_sat.py` đọc CSV xuất từ Google Form → bảng + 2 biểu đồ + file md.

---

## TD2 — SUS (System Usability Scale) — dùng được không, nói bằng chuẩn quốc tế

10 câu chuẩn (chẵn/phát biểu ngược), thang Likert 1–5, hỏi nhóm thử nghiệm (10–15 HS + 3 GV):

1. Tôi nghĩ tôi sẽ dùng kênh này thường xuyên.
2. Tôi thấy hệ thống không cần thiết quá mức. (ngược)
3. Tôi thấy dễ dùng.
4. Tôi nghĩ cần sự hỗ trợ của kỹ thuật. (ngược)
5. Các chức năng hòa hợp tốt với nhau.
6. Có quá nhiều điểm thiếu nhất quán. (ngược)
7. Hầu hết mọi người sẽ học cách dùng rất nhanh.
8. Rất vướng víu khi dùng. (ngược)
9. Tôi cảm thấy tự tin khi dùng.
10. Tôi cần học thêm nhiều thứ trước khi dùng. (ngược)

**Cách tính:** câu lẻ −1, câu chẵn −5, tổng × 2,5 → điểm 0–100.
**Chuẩn:** ≥ 68 = mức trung bình quốc tế; ≥ 80 = tốt. Ghi kèm cấu hình máy + trình duyệt dùng thử.

---

## TD3 — SLA VẬN HÀNH (đo trên dữ liệu pilot thật, không phải thiết kế)

| Cấp độ | Ngưỡng SLA (lib/sla.ts) | Cách đo |
|---|---|---|
| L1 | 24h | từ bảng reports: thời gian first_action − created_at ≤ ngưỡng |
| L2 | 48h | cùng trên |
| L3 | 48h | cùng trên |
| L4 | 24h | cùng trên |

**Báo cáo:** % báo cáo đạt SLA theo cấp + tổng. Ngưỡng thành công pilot: **SLA ≥ 90%**.
Lưu ý minh bạch: nếu pilot chưa có dữ liệu thật, nói đúng "đã chạy mô phỏng SLA trên dashboard,
chờ pilot thật"; KHÔNG dùng số mô phỏng như số thật.

---

## TD4 — Kappa đồng thuận nhãn (độ tin cậy của bộ dữ liệu)

- 200 câu phân tầng (`data/v2/kappa_200_cau.csv` — có sẵn, cột k1/k2 trống).
- 2 người gán nhãn độc lập 5 lớp 0–4 → tính **Cohen's kappa** bằng `data/v2/tinh_kappa.py`.
- Chuẩn mục tiêu: **κ ≥ 0.7** ("đồng thuận tốt"). Kết quả + bảng nhầm chép vào poster trang AI
  và `EVIDENCE_PACK`. Nếu không kịp trước ngày thi: dùng bằng chứng quy trình (chuẩn nhãn K2 chốt
  01/11 + audit trail ViHSD) và khai trung thực "κ đang đo".

---

## TD5 — Chất lượng AI (đã chốt, chỉ trích dẫn lại — không đo lại)

- Macro F1 **0.7453** trên test 166 độc lập, chấm 1 lần, seed 2026 (run3, 02/11).
- Bằng chứng: `steg-shield/docs/chay_colab/run3_2026-11-02_metrics.json` +
  macro-F1 tính ngược từ ma trận nhầm = 0.7454 (kiểm định chéo 21/11).
- Khai báo trung thực: recall lớp 2 = 64% — đánh đổi recall-first an toàn tính mạng.
- (Tùy chọn nâng cao: khoảng tin cậy bootstrap 95% cần file dự đoán y_true/y_pred xuất từ Colab —
  nếu không kịp thì KHÔNG nhắc, chỉ trình bày ma trận nhầm là đủ chắc.)

---

## TD6 — KHẢO SÁT GIÁO VIÊN (nghiệp vụ vận hành — đăng ký 29/11/2026)

- **Bộ câu hỏi điền sẵn vào Google Form:** `BO_CAU_HOI_GV_GOOGLE_FORM.md` (10 câu, ~3 phút).
- Đo 3 nhóm số: (1) trường đang "mù" dữ liệu (% GV nhận 0 tín hiệu, kênh thông tin hiện tại),
  (2) quá trình xử lý chậm (baseline thời gian — đối chứng giá trị SLA + AI phân cấp),
  (3) vòng lặp nghiệp vụ khép kín (% GV sẵn sàng xử lý báo cáo ẩn danh có audit).
- Câu 9 (% GV đánh giá "rất cần + cần") là **con số BGH muốn xem trước khi ký duyệt**.
- Bộ câu hỏi HS điền sẵn: `BO_CAU_HOI_HS_GOOGLE_FORM.md` (11 câu, gồm 5 câu lõi TD1 nguyên văn
  + câu sàng lọc truy cập cổng học tập + thông báo hotline 111 sau khi nộp).
- Cả 2 file CSV đều tổng hợp bằng cùng một script `tong_hop_khao_sat.py` (chấm cả câu chọn nhiều).

---

## QUY TRÌNH THU THẬP (làm đúng thì số không bị chất vấn)

1. Đề nghị BGH phát khảo sát qua GVCN (đúng hình thức hợp lệ trong nhà trường).
2. Google Form ẩn danh: KHÔNG thu email, câu mở chỉ hỏi khối/lớp dạng tổng quát (10/11/12).
3. Thời gian làm: 2–3 phút; thông báo "trả lời không đúng/không muốn thì bỏ qua".
4. Xuất CSV → đặt tên `khao_sat_toan_truong.csv` → chạy `tong_hop_khao_sat.py`.
5. Mọi số chèn vào poster/pitch phải kèm: n = bao nhiêu phiếu, ngày thu, nguồn file.
