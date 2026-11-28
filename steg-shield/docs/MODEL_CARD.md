# MODEL CARD — STEG-SHIELD Phân loại cấp độ bạo lực học đường

> Trạng thái: **ĐÃ HUẤN LUYỆN XONG (run 3, 02/11/2026)** — model final trên Drive
> `MyDrive/STEG-SHIELD/phobert-stegshield/final`. Bằng chứng: `docs/chay_colab/run3_2026-11-02_metrics.json`.

## 1. Thông tin mô hình

| Thuộc tính | Giá trị |
|---|---|
| Tên | PhoBERT STEG-SHIELD (phân loại cấp độ khẩn cấp) |
| Model nền | `vinai/phobert-base` fine-tune |
| Nhiệm vụ | Phân loại văn bản tiếng Việt thành 5 lớp |
| Ngôn ngữ | Tiếng Việt (giọng trò chuyện học đường, tin nhắn Zalo) |
| Đầu vào | Văn bản thô (không word-segment), `max_length = 128` |
| Đầu ra | Nhãn 0–4 + xác suất |
| Số tham số | ~135M |
| Huấn luyện | Google Colab T4, lr 2e-5, batch 16, 4 epoch, fp16, seed 2026 |
| Cân bằng lớp | **Class-weighted loss** (trọng số nghịch-đảo tần suất trên tập train — Cell 4 notebook) |
| Chọn model | `load_best_model_at_end` theo **validation** (test chỉ chấm MỘT LẦN cuối) |

## 2. Bộ nhãn

| Nhãn | Tên | Ý nghĩa | Điều phối |
|---|---|---|---|
| 0 | Bình thường | Nội dung thường ngày, không có tín hiệu bạo lực | Không |
| 1 | Mâu thuẫn nhỏ | Cáu gắt / chửi thề PHẢN XẠ không nhắm vào một ai ("cl j z", "bực vcl"), cãi vã, bức xúc nhẹ | GVCN |
| 2 | Tẩy chay / nói xấu | Xúc phạm / cô lập / nói xấu NHẮM VÀO MỘT NGƯỜI ("óc chó", "kick ra gr") | Tổ tư vấn tâm lý |
| 3 | Đe dọa danh dự | Tống tiền, dọa bêu rếu, nhục mạ, tống tin | GVCN + BGH (email) |
| 4 | Bạo lực vật lý | Đánh đập, chảy máu, vũ khí, đe dọa tính mạng | BGH + admin (email + SMS) |

Ranh giới 1↔2 theo **HƯỚNG NGƯỜI**, không theo từ vulgar — chuẩn nhãn chốt bởi K2
01/11/2026, nguyên văn trong `data/v2/NOTES.md` (mục "Chuẩn nhãn chốt bởi K2").

## 3. Dữ liệu huấn luyện

Ghép từ 6 nguồn bằng `data/v2/build_training_set.py` (số dòng SAU LÀM SẠCH, seed 2026):

| Nguồn | Số dòng | Ghi chú |
|---|---|---|
| ViHSD quy đổi | 951 | dataset công khai UIT-ViHSD (33.400 câu) — xem mục 5 |
| Viết tắt/câu cực ngắn học sinh | 300 | Excel nhóm DATA (75/nhãn 1–4) |
| Seed mở rộng văn phong Gen Z | 298 | **AI soạn, nhóm DATA duyệt** (nguồn ghi minh bạch trong NOTES.md) |
| Mẫu gán tay khác | 64 | `data/manual_examples.csv` |
| Seed tự viết (D2) | 40 | `data/v2/seed_realistic.csv` |
| Câu học sinh đủ 5 nhãn | 5 | Excel nhóm DATA `text.xlsx` (35/40 trùng seed — dedupe loại) |

- **Tổng: 1.658 câu** — phân bố: 0:505 · 1:152 · 2:689 · 3:154 · 4:158.
- Tách **stratified 80/10/10, seed 2026**: train 1326 / validation 166 / test 166.
- Làm sạch: NFC hợp nhất dấu tách (NFD "độ"→"độ") → lọc ký tự ngoài bảng chữ Việt
  (bảng sinh tự động 73+73 ký tự + self-test — bắt CJK/emoji) → chuẩn hóa so trùng → dedupe.
- ViHSD gần như KHÔNG có nhãn 4 (bộ dữ liệu "đáng ghét trên mạng") — nhãn 4 đến từ
  seed + Excel nhóm DATA; nhãn 3 chỉ nhận từ domain học đường sau soát tay (mục 5).

## 4. Kết quả đánh giá (test 166 câu — chấm MỘT LẦN)

| Chỉ số | Giá trị |
|---|---|
| **Macro-F1** | **0.7453** |
| Weighted-F1 | 0.7423 |
| Accuracy | 0.741 |

**Recall từng lớp** (ưu tiên recall-first: bỏ sót nguy hiểm tệ hơn báo nhầm):

| Lớp | Recall | Diễn giải |
|---|---|---|
| 0 Bình thường | 0.76 | |
| 1 Mâu thuẫn nhỏ | **0.9333** | lớp từng sập hoàn toàn ở run 2 (0.0) — hồi sinh sau class weight + thêm 63% dữ liệu |
| 2 Tẩy chay | 0.6377 | ⚠️ điểm yếu — xem mục 6 |
| 3 Đe dọa danh dự | **0.8125** | kích điều phối BGH |
| 4 Bạo lực vật lý | **0.875** | kích điều phối BGH |

**Hành trình 3 run** (data story — mỗi run sửa 1 lỗi thật):

| Run | Dataset | Macro-F1 | Phát hiện |
|---|---|---|---|
| 1 (01/11) | 409 câu | 0.3999 | bug tên tap `val`/`validation` → validation rỗng → model = epoch cuối |
| 2 (01/11) | 1.360 câu | 0.5601 | lớp 1 sập (75 câu train, cột dự đoán trống) |
| 3 (02/11) | 1.658 câu + class weight | **0.7453** | model chốt — recall 3/4 đều ≥ 0.81 |

Confusion matrix: `docs/chay_colab/run3_2026-11-02_confusion_matrix.png` (in kèm
Evidence Pack trang 3) + Drive `phobert-stegshield/confusion_matrix.png`.
metrics.json gốc: `docs/chay_colab/run3_2026-11-02_metrics.json`.

**Trung thực:** mục tiêu ≥ 0.85 CHƯA ĐẠT (0.7453). Bài toán 5 lớp có 2 ranh giới mờ
(1↔2 theo hướng người; 3↔4 theo thể chất/lời nói). Ưu tiên của nhóm là recall các lớp
xử lý khẩn (3/4 ≥ 0.81) thay vì tối đa F1 trung bình — mọi báo cáo bất kể AI dự đoán
mức nào vẫn vào dashboard có người duyệt, không báo cáo nào bị bỏ qua âm thầm.

## 5. Quy đổi UIT-ViHSD (khai báo minh bạch)

UIT-ViHSD gán nhãn `clean / offensive / hateful` cho bình luận Facebook người lớn —
KHÔNG trùng 1-1 với cấp độ bạo lực học đường. Quy đổi + kiểm soát:

- `clean` → **0** · `offensive` → **2**
- `hateful` lọc từ khóa đe dọa ("tung", "chờ mày", "tống tiền", "xóa sổ"…) → **73 dòng
  nghi nhãn 3 → ĐỌC TAY TỪNG DÒNG** → **72 dòng hạ về 2** (ViHSD là bình luận chính trị
  người lớn — "dám" = bình luận, "chém" = chém gió, KHÔNG phải đe dọa học đường),
  **giữ 1 dòng** thật sự đe dọa trực tiếp. Audit trail: `data/v2/vihsd_hate_soat.csv`
  (cột `soat_chot` + `ghi_chu`).
- Giảm mẫu tối đa 500 câu/nhãn (seed 2026) — nếu không, 33.400 câu ViHSD sẽ nhấn chìm
  dữ liệu nhãn 3/4 đúng domain của dự án.
- Hệ quả: nhãn 3 gần như chỉ đến từ domain học đường (seed + Excel + có thể Zalo) —
  chính xác hơn nhưng ít hơn; recall 0.8125 đạt được với 123 câu train.

## 6. Hạn chế đã biết

- **Recall lớp 2 (tẩy chay) 0.6377** — điểm yếu lớn nhất: 14/69 câu test bị dự đoán
  bình thường, 9 câu hạ về mâu thuẫn nhỏ. Nguyên nhân: class weight đẩy model tránh
  dự đoán lớp chiếm đa số (689/1658). Giải trình: đánh đổi có chủ đích theo recall-first
  cho lớp hiếm; lớp 2 vẫn nằm giữa thang — báo cáo rơi vào 1 hoặc 2 đều đến tay người
  xử lý (GVCN hoặc tổ tư vấn), không có tín hiệu nào biến mất khỏi hệ thống.
- **Dữ liệu nhãn 1 mở rộng do AI soạn** (298 câu, ghi minh bạch trong NOTES.md —
  "AI soạn, nhóm DATA duyệt"); nhóm DATA duyệt tay trước khi dùng làm số chính thức.
  Đây là khai báo trung thực về nguồn dữ liệu, không phải dữ liệu sinh máy ẩn danh.
- PhoBERT vốn huấn luyện trên văn bản **đã word-segment**; ở đây dùng văn bản thô vì
  tin nhắn Zalo ngắn — chấp nhận giảm nhẹ độ chính xác để đơn giản triển khai. Suy luận
  và huấn luyện dùng cùng kiểu đầu vào nên nhất quán.
- Không phát hiện được **bạo lực bằng hình ảnh** (chỉ phân tích văn bản); ảnh trong
  bằng chứng do giáo viên tự xem.
- Tiếng Việt teencode/lóng thay đổi nhanh → cần retrain định kỳ với dữ liệu feedback.
- Cảnh báo sai **kiểu false-negative lớp 3/4 là rủi ro cao nhất** → hệ thống luôn giữ
  nguyên tắc: AI chỉ tinh chỉnh **tăng**, không tự giảm cấp (đã cài ở
  `POST /reports/{id}/analyze`), và giáo viên vẫn xem bằng chứng gốc.
- Nhầm lẫn còn lại nằm chủ yếu ở hướng AN TOÀN: đe dọa→bạo lực 1/16, thường→cấp cao
  4/50 (báo động thừa — có người duyệt); bạo lực→đe dọa 2/16 vẫn kích cùng kênh điều
  phối BGH < 60s.

## 7. Triển khai

- Model final: Drive `MyDrive/STEG-SHIELD/phobert-stegshield/final` (run 3, 02/11).
- Bước tiếp theo: push lên HuggingFace Hub **private** (Cell 8 notebook) → Railway qua
  `HF_MODEL_ID`/`HF_TOKEN`; lỗi thì tự fallback rule-based (`ai_engine.py`, mục 3.7).
- **Runtime pilot:** rule-based trên client (pre-triage) + server `ai_engine.py`.
- Kiến trúc không gửi plaintext về server thường trực: text chỉ đi qua `/analyze` để
  chấm điểm rồi bị loại bỏ.

## 8. Sở hữu & đạo đức

- Dữ liệu seed/Excel nhóm DATA/viết tay: tự sở hữu. ViHSD: dùng theo giấy phép nghiên
  cứu — trích dẫn: Luu, Nguyen, Nguyen (2021), "A Large-Scale Dataset for Hate Speech
  Detection on Vietnamese Social Media Texts", Springer (bản gốc HF `uitnlp/vihsd`
  gated; dùng bản sao y byte `ura-hcmut/UIT-ViHSD`).
- Mục đích duy nhất: hỗ trợ phát hiện sớm bạo lực học đường trong trường thí điểm;
  không dùng để truy vết học sinh (báo cáo ẩn danh, server không thấy plaintext).
