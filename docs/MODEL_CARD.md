# MODEL CARD — STEG-SHIELD Phân loại cấp độ bạo lực học đường

> Trạng thái: **mẫu** — điền số liệu thật sau khi chạy `backend/notebooks/finetune_phobert_colab.ipynb` trên Colab (các chỗ `[ĐIỀN]`).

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

## 2. Bộ nhãn

| Nhãn | Tên | Ý nghĩa | Điều phối |
|---|---|---|---|
| 0 | Bình thường | Nội dung thường ngày, không có tín hiệu bạo lực | Không |
| 1 | Mâu thuẫn nhỏ | Cãi vã, hiểu lầm, bức xúc nhẹ | GVCN |
| 2 | Tẩy chay / nói xấu | Cô lập, lan truyền nói xấu, coi thường có hệ thống | Tổ tư vấn tâm lý |
| 3 | Đe dọa danh dự | Tống tiền, dọa bêu rếu, nhục mạ, tống tin | GVCN + BGH (email) |
| 4 | Bạo lực vật lý | Đánh đập, chảy máu, vũ khí, đe dọa tính mạng | BGH + admin (email + SMS mô phỏng) |

## 3. Dữ liệu huấn luyện

Ghép từ 4 nguồn bằng `backend/scripts/prepare_dataset.py` (seed 2026, split 80/10/10 stratified):

| Nguồn | Số dòng | Ghi chú |
|---|---|---|
| Synthetic (templates) | ~2.000 | `backend/generate_training_data.py` |
| UIT-ViHSD (~20k) | tối đa 1.000/lớp sau heuristic | dataset công khai; xem mục 5 |
| Template thực địa | 85 | `data/violence_template.csv` |
| Viết tay giọng Zalo | 64+ (cần ≥100) | `data/manual_examples.csv` |

Tổng sau gộp + giới hạn mỗi lớp: `[ĐIỀN]` dòng — phân bố lớp: `[ĐIỀN]`.

⚠️ `manual_examples.csv` là dữ liệu giá trị nhất (đúng giọng người dùng thật) — nên viết thêm đến 100–200 dòng trước khi train chốt.

## 4. Kết quả đánh giá (test 10%)

| Chỉ số | Giá trị |
|---|---|
| **Macro-F1** | `[ĐIỀN]` (mục tiêu ≥ 0.85) |
| Accuracy | `[ĐIỀN]` |
| Confusion matrix 5×5 | `phobert-stegshield/confusion_matrix.png` trên Drive |

Per-class (từ `classification_report` của Cell 6): `[DÁN BẢNG]`

## 5. Heuristic ánh xạ UIT-ViHSD (khai báo minh bạch)

UIT-ViHSD gán nhãn `clean / hateful / offensive` theo mục đích nghiên cứu độc hại online — KHÔNG trùng khớp 1-1 với cấp độ bạo lực học đường của STEG-SHIELD. Ta ánh xạ bằng heuristic:

- `clean` → **0** (bình thường)
- `hateful`/`offensive` mà **trúng** từ khóa tín hiệu nặng (tống tiền, đe dọa, lộ clip, giết, dao, súng…) → **3**
- `hateful`/`offensive` còn lại → **2**

Hệ quả: các dòng gốc `hateful` mang tính miệt thị thông thường có thể bị thiên về lớp 2; model có thể nhầm một số câu miệt thị nặng thành 3. Đã bù trừ bằng dữ liệu viết tay cho lớp 3 và sẽ tinh chỉnh qua vòng lặp feedback (4.1).

## 6. Hạn chế đã biết

- PhoBERT vốn huấn luyện trên văn bản **đã word-segment**; ở đây dùng văn bản thô vì tin nhắn Zalo ngắn — chấp nhận giảm nhẹ độ chính xác để đơn giản triển khai. Suy luận và huấn luyện dùng cùng kiểu đầu vào nên nhất quán.
- Không phát hiện được **bạo lực bằng hình ảnh** (chỉ phân tích văn bản); ảnh trong bằng chứng do giáo viên tự xem.
- Tiếng Việt teencode/lóng thay đổi nhanh → cần retrain định kỳ với dữ liệu feedback.
- Cảnh báo sai **kiểu false-negative lớp 3/4 là rủi ro cao nhất** → hệ thống luôn giữ nguyên tắc: AI chỉ tinh chỉnh **tăng**, không tự giảm cấp (đã cài ở `POST /reports/{id}/analyze`), và giáo viên vẫn xem bằng chứng gốc.

## 7. Triển khai

- **Runtime pilot:** rule-based trên client (pre-triage) + server `ai_engine.py`; khi có model → HF Serverless Inference API (`HF_MODEL_ID` trong env, lỗi thì tự fallback rule-based — mục 3.7).
- Model được push lên HuggingFace Hub ở chế độ **private** (Cell 8 notebook).
- Kiến trúc không gửi plaintext về server thường trực: text chỉ đi qua `/analyze` để chấm điểm rồi bị loại bỏ.

## 8. Sở hữu & đạo đức

- Dữ liệu synthetic + viết tay: tự sở hữu. UIT-ViHSD: dùng theo giấy phép công khai của bộ dataset (trích dẫn: "UIT-ViHSD: A Benchmark Dataset for Vietnamese Hate Speech Detection", LREC 2022).
- Mục đích duy nhất: hỗ trợ phát hiện sớm bạo lực học đường trong trường thí điểm; không dùng để truy vết học sinh (báo cáo ẩn danh, server không thấy plaintext).
