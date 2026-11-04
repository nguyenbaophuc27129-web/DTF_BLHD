# NOTES — bằng chứng quy trình build dataset v2

- Chạy lần cuối: 2026-11-01T20:32:36
- Script: `data/v2/build_training_set.py` · Seed ngẫu nhiên: **2026** · Tách: stratified 80/10/10
- Làm sạch: NFC hợp nhất dấu tách (NFD) → regex loại ký tự ngoài bảng chữ Việt
  (bắt lỗi CJK 曝 + emoji) → chuẩn hóa để so trùng → dedupe
- Tổng sau sạch: **1658 câu**

## Số câu sau sạch theo nguồn

| Nguồn | Số câu |
|---|---|
| ViHSD quy đổi (D4) | 951 |
| câu học sinh đủ 5 nhãn (40, từ Excel nhóm DATA) | 5 |
| mẫu gán tay khác | 64 |
| seed mở rộng văn phong Gen Z (AI soạn, nhóm DATA duyệt) | 298 |
| seed tự viết (D2) | 40 |
| viết tắt/câu cực ngắn học sinh (300, từ Excel nhóm DATA) | 300 |

## Bảng 5 nhãn × 3 tap

```
label    0    1    2    3    4
tap                           
test    50   15   69   16   16
train  404  122  551  123  126
val     51   15   69   15   16
```

## Chuẩn nhãn chốt bởi K2 (01/11/2026)
- **Ranh giới nhãn 1 ↔ 2 theo HƯỚNG NGƯỜI, không theo từ vulgar:**
  - Nhãn 1 = cáu gắt / chửi thề PHẢN XẠ, không nhắm vào một ai ("cl j z", "vcl m", "bực vcl").
  - Nhãn 2 = xúc phạm / tẩy chay / nói xấu NHẮM VÀO MỘT NGƯỜI ("óc chó vcl", "con hãm l",
    "kick mẹ nó ra gr").
  - Câu vulgar viết tắt phản xạ GIỮ nhãn 1 (quyết định K2, thay cho quy tắc
    "có chửi → 2" cũ của cẩm nang). ViHSD offensive khi quy đổi vẫn → 2 —
    nguồn đó là bình luận mạng nhắm người, tương thích với ranh giới mới này.
- **Nhãn 3 = đe dọa/tống tiền/doạ tiết lộ** ("t tung clip m", "chuyển 300k dcm m");
  **nhãn 4 = đe dọa/hành động thể xác** ("ra sân sau liền dcm", "t đấm vỡ mồm m").

## Phương pháp quy đổi ViHSD (D4)
- clean → 0 · offensive → 2 · hate → đọc tay phần lọc từ khóa đe dọa
  ("dám", "chờ mày", "tung", "xóa sổ", "báo thù", "tìm nhau", "chém", "tống tiền"...)
  → thật sự đe dọa/tống tiền/doạ tiết lộ/hẹn gặp = 3, còn lại = 2.
- ViHSD hầu như KHÔNG có nhãn 4 (bộ dữ liệu "đáng ghét trên mạng", không phải bạo lực thể xác)
  — nhãn 4 đến từ seed tự viết + nhóm DATA (Excel 300 câu) + Zalo gán tay.
