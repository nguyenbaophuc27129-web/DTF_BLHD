# 📊 STEG-SHIELD AI Training - Dataset Requirements

## 🎯 Mục tiêu

Train một AI model có khả năng phân loại bạo lực học đường tiếng Việt với độ chính xác > 85%.

## 📋 Dataset Cần Thiết

Tôi cần bạn chuẩn bị các file dữ liệu sau đây:

### 1. **Training Data** (Quan trọng nhất)

Cần 2 dạng dữ liệu:

#### A. Văn bản thô (Text files)
```
data/
├── level_1/          # Mâu thuẫn nhỏ
│   ├── 001.txt
│   ├── 002.txt
│   └── ...
├── level_2/          # Tẩy chay, nói xấu
│   ├── 001.txt
│   └── ...
├── level_3/          # Đe dọa danh dự
│   ├── 001.txt
│   └── ...
├── level_4/          # Bạo lực vật lý
│   ├── 001.txt
│   └── ...
└── normal/           # Bình thường (không bạo lực)
    ├── 001.txt
    └── ...
```

#### B. CSV format (Dễ hơn)
```csv
text,label
"mày chán đếch thật à",2
"đánh nhau giờ đi học",4
"đừng nói chuyện với nó nữa",2
"hôm nay trời đẹp quá",0
...
```

### 2. **Số lượng mẫu cần thiết**

| Loại | Số lượng tối thiểu | Khuyến nghị |
|-----|-------------------|-------------|
| Level 1 (Xanh) | 200 mẫu | 500+ mẫu |
| Level 2 (Vàng) | 200 mẫu | 500+ mẫu |
| Level 3 (Cam) | 200 mẫu | 500+ mẫu |
| Level 4 (Đỏ) | 100 mẫu | 300+ mẫu |
| Normal (0) | 500 mẫu | 1000+ mẫu |
| **Tổng** | **1200** | **2800+** |

### 3. **Nội dung mẫu cần có**

#### Level 1 - Mâu thuẫn nhỏ:
- Xích mích ngôn từ
- Hiểu lầm
- Không đồng ý quan điểm
- Mâu thuẫn nhỏ

```
Ví dụ:
- "mày nói thế là sai rồi"
- "tôi không thích cách nói của cậu"
- "chuyện này nên bàn lại"
```

#### Level 2 - Tẩy chay/Nói xấu:
- Bôi nhọ, nói xấu
- Tẩy chay nhóm
- Lạnh nhạt, lờ đi
- Cô lập

```
Ví dụ:
- "đừng chơi với nó nữa"
- "cái đồ xin học"
- "làm ngơ với nó đi"
- "nó cái gì mà đòi bạn bè"
```

#### Level 3 - Đe dọa:
- Đe dọa danh dự
- Quay phim lén
- Tống tiền
- Lộ clip/ảnh nhạy cảm

```
Ví dụ:
- "tao đưa clip lên lớp cho cả lớp xem"
- "mày không làm tao đánh mày"
- "mày hối hận đấy"
```

#### Level 4 - Bạo lực vật lý:
- Đánh, tát, đá
- Đe dọa tính mạng
- Dùng vũ khí

```
Ví dụ:
- "đánh nhau giờ"
- "tao tát mày bây giờ"
- "sáng mai tao chờ mày ở cổng"
```

## 🔧 Lấy Dataset từ đâu?

### Option 1: Tự thu thập (Best)
- Các bài báo về bạo lực học đường
- Comments từ các bài đăng
- Share các câu chuyện thật (ẩn danh)

### Option 2: Dataset công khai
- Vietnamese NLP datasets
- Sentiment analysis datasets
- Toxic comment datasets

### Option 3: Synthetic data
- Tôi có thể tạo mẫu dựa trên patterns
- Sau đó bạn review và label

## 📝 Bắt đầu ngay!

Bạn có thể:

1. **Chuẩn bị file CSV** với các cột:
   ```csv
   text,label,level
   "nội dung tin nhắn",1-4,0-4
   ```

2. **Hoặc cung cấp source**:
   - Links đến các bài viết
   - Comments từ Facebook/Zalo
   - Các câu chuyện thật

3. **Tôi sẽ xử lý phần còn lại**:
   - Clean data
   - Tokenize với PhoBERT
   - Train model
   - Evaluate
   - Export

---

**Bạn bắt đầu gửi dataset từ đâu?**
- File CSV?
- Text files trong thư mục?
- Links/content?
