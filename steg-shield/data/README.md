# 📝 CSV Template - Hướng dẫn điền dữ liệu

## 📋 File Format

CSV file có 2 columns:
- **text**: Nội dung tin nhắn/văn bản (đặt trong ngoặc kép nếu có dấu ngoặc)
- **label**: Số từ 0-4

## 🏷️ Labels

| Label Ý nghĩa | Số | Mô tả | Ví dụ |
|-------------|----|-------|-------|
| **Bình thường** | 0 | Không bạo lực, chat bình thường | "hôm nay trời đẹp", "đi học vui" |
| **Level 1** | 1 | Mâu thuẫn nhỏ, xích mích | "mày nói thế là sai", "tôi không thích" |
| **Level 2** | 2 | Tẩy chay, nói xấu, cô lập | "đừng nói chuyện với nó", "cái đồ xin học" |
| **Level 3** | 3 | Đe dọa, tống tiền, quay phim lén | "tao đưa clip lên lớp", "mày hối hận đấy" |
| **Level 4** | 4 | Bạo lực vật lý, đe dọa tính mạng | "đánh nhau giờ", "tao tát mày" |

## 📝 Cách điền

### Cách 1: Sửa trực tiếp file CSV

Mở `violence_template.csv` bằng Excel hoặc text editor:

```csv
text,label
"nội dung văn bản",số_label
"ví dụ khác",số_label
```

### Cách 2: Tạo file mới của bạn

Tạo file `my_data.csv`:

```csv
text,label
"tin nhắn thật của học sinh",2
"bình thường không bạo lực",0
"đe dọa nghiêm trọng",4
```

### Cách 3: Export từ Excel

1. Tạo Excel với 2 columns: `text` và `label`
2. Điền dữ liệu
3. Save As → CSV UTF-8

## 🎯 Tips để có data tốt

### ✅ NÊN:

- **Dùng ngôn ngữ thật**: Cách nói của học sinh hiện tại
- **Bao gồm tiếng lóng**: "xã hội", "bọn tao", "mấy ní"
- **Viết tắt**: "mày", "cậu", "thế", "nhé"
- **Dấu câu**: !, ?, ..., ??? (thể hiện cảm xúc)

### ❌ KHÔNG NÊN:

- Quá ngắn (< 5 chữ)
- Quá dài (> 50 chữ)
- Chỉ có emoji
- Trùng lặp quá nhiều

## 📊 Số lượng cần thiết

| Level | Tối thiểu | Khuyến nghị |
|-------|----------|-------------|
| 0 (Normal) | 200 | 500+ |
| 1 | 100 | 300+ |
| 2 | 100 | 300+ |
| 3 | 100 | 200+ |
| 4 | 50 | 100+ |
| **Tổng** | **550** | **1400+** |

## 🚀 Sau khi có file CSV

```bash
cd steg-shield/backend

# Đặt file CSV vào data/
# Ví dụ: data/my_data.csv

# Train model
python -m app.services.ai_trainer --data data/my_data.csv --type csv
```

## 📧 Gửi data cho tôi

Nếu bạn muốn tôi train:

1. Upload file CSV của bạn
2. Hoặc paste nội dung vào chat
3. Tôi sẽ train và export model

---

## Các file hiện có

| File | Số dòng | Ghi chú |
|---|---|---|
| `violence_template.csv` | 85 | mẫu thực địa để test |
| `manual_examples.csv` | 64 | **giọng Zalo học đường viết tay — giá trị nhất, NÊN viết thêm đến 100–200 dòng** |
| `training/` | — | kết quả chạy `backend/scripts/prepare_dataset.py` (combined + train/val/test 80/10/10) |

## Nạp thêm nguồn ngoài

**UIT-ViHSD** (~31k dòng, LREC 2022): tải `train.csv` về
`data/external/vihsd/train.csv` — `prepare_dataset.py` sẽ tự nhận và ánh xạ
heuristic (clean→0; hateful/offensive có tín hiệu nặng→3; còn lại→2, chi tiết
trong `docs/MODEL_CARD.md` mục 5).

## Quy trình huấn luyện

```bash
cd backend
python generate_training_data.py        # synthetic ~2000 dòng
python scripts/prepare_dataset.py       # gộp + split → ../data/training/
# upload ../data/training/combined_dataset.csv lên Drive
# chạy backend/notebooks/finetune_phobert_colab.ipynb trên Colab (T4)
```
