# data/v2 — QUY TRÌNH 4 BƯỚC ĐỂ CÓ `combined_dataset.csv` (nhóm DATA chạy)

> Chi tiết quy tắc viết câu: `CAM_NANG_MANG_DATA.md`. File này chỉ liệt kê lệnh.

## Bước 1 — Hoàn thiện seed 500 câu
Mở `seed_realistic.csv` (đã có 8 câu mẫu/nhãn = 40 câu khởi động) — viết NỐT tới
**mỗi nhãn đúng 100 dòng (500 câu)** theo quy tắc 3.2–3.4 cẩm nang.

## Bước 2 — Quy đổi ViHSD
1. Tải ViHSD — bản gốc trên HF `uitnlp/vihsd` bị GATED (phải xin quyền); bản sao y
   (cùng kích thước byte) tại HF `ura-hcmut/UIT-ViHSD`: `ViHSD_train/validation/test.csv`
   (cột `free_text,label_id`, nhãn số 0/1/2 — script tự nhận cả định dạng này).
   Đặt vào `BLHĐ/data/vihsd_goc/`. Nguồn + giấy phép: Luu, Nguyen, Nguyen (2021),
   "A Large-Scale Dataset for Hate Speech Detection on Vietnamese Social Media Texts",
   Springer — chỉ dùng nghiên cứu.
2. Chạy (từ thư mục `steg-shield/`) — lệnh ĐÃ CHẠY THẬT 01/11/2026:
   ```
   python data/v2/quy_doi_vihsd.py "../data/vihsd_goc/ViHSD_train.csv" "../data/vihsd_goc/ViHSD_validation.csv" "../data/vihsd_goc/ViHSD_test.csv" --max-moi-nhan 500
   ```
   `--max-moi-nhan 500` = giữ tối đa 500 câu/nhãn (seed 2026) — nếu không giảm mẫu,
   33.400 câu ViHSD sẽ nhấn chìm ~100 câu nhãn 4 của dự án.
3. **Đọc tay** `data/v2/vihsd_hate_soat.csv` — ĐÃ LÀM 01/11: 73 dòng gán 3 theo từ khóa,
   soát xong chốt **72 dòng hạ 3→2** (ViHSD là bình luận Facebook người lớn về chính trị —
   "dám" = bình luận, "tung" trúng tên người/"lung tung", "chém" = chém gió; KHÔNG phải
   đe dọa học đường), **giữ 1 dòng** thật sự đe dọa trực tiếp. Kết luận nằm trong cột
   `soat_chot` + `ghi_chu` của chính file soát (bằng chứng quy trình). → nhãn 3 chỉ lấy
   từ dữ liệu đúng domain (seed + Excel nhóm DATA + Zalo).
4. Chạy build (lệnh ĐÃ CHẠY THẬT lần cuối 20:32 01/11/2026):
   ```
   python data/v2/build_training_set.py data/v2/vihsd_converted.csv
   ```
   → `data/training_v2/combined_dataset.csv` = **1.658 câu**: train 1326 / val 166 /
   test 166 · nhãn 0:505 · 1:152 · 2:689 · 3:154 · 4:158 (seed 2026, NOTES.md tự sinh).
   Nguồn gồm thêm `seed_genz_morong.csv` (298 câu văn phong Gen Z, 60/nhãn —
   AI soạn, nhóm DATA DUYỆT TRƯỚC KHI DÙNG; nguồn ghi minh bạch trong NOTES.md)
   → mục tiêu: chữa lớp nhãn 1 (sập hoàn toàn ở Colab run 2) + tăng nhãn 4.

## Bước 3 — Gộp + tách 80/10/10
```
python data/v2/build_training_set.py data/v2/vihsd_converted.csv data/v2/zalo_labeled.csv
```
(Bảng in ra phải đủ 5 nhãn × 3 tap; `NOTES.md` tự sinh — đó là bằng chứng quy trình.)

## Bước 4 — Lên Drive cho Colab
Upload `data/training_v2/combined_dataset.csv` lên Google Drive tại
`MyDrive/steg-shield/combined_dataset.csv` (đè file cũ nếu có) → báo mảng AI chạy
`backend/notebooks/finetune_phobert_colab.ipynb` (notebook đã đọc đúng cột `tap`,
chấm test MỘT LẦN cuối + xuất `metrics.json` + `confusion_matrix.png`).

## Nhãn 5 mức (chuẩn dự án)
| 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| Bình thường | Mâu thuẫn nhỏ | Tẩy chay/nói xấu | Đe dọa danh dự | Bạo lực thể xác |
