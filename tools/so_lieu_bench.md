# SỐ LIỆU BENCH ZK — sinh tự động tools/bench_zk.py
Ngày đo: 29/11/2026 · CPU: AMD64 Family 25 Model 116 Stepping 1, AuthenticAMD · Python 3.13.7 · máy laptop Windows

| Bước | Kết quả | Thời gian (ms) |
|---|---|---|
| PBKDF2-HMAC-SHA256 150.000 vòng | khóa 32B | **103.1** |
| AES-256-GCM mã hóa payload 537B | cipher 565B | **2.00** |
| LSB giấu 573B vào ảnh 640x480 | container 573B | **2.4** |
| Dung lượng gói tin PNG (cover dạng bài tập nén tốt) | **3 KB** | — |
| Dung lượng gói tin PNG (cover ảnh chụp nhiễu, xấu nhất) | **1201 KB** | — |
| Trích LSB ngược + giải mã AES + kiểm payload | khớp byte tuyệt đối | **2.2** |
| SHA-256 toàn vẹn | ccfde7d38aebb423… | **0.08** |

- Dung lượng LSB tối đa 1 ảnh 640x480: **115,192 byte** (~112 KB).
- Payload mẫu 537B chỉ chiếm **0.5%** dung lượng ảnh — đủ chỗ cho ảnh chứng cứ + ghi âm.
- Self-test round-trip: PASS (trích ngược + giải mã khớp tuyệt đối).
- Lưu ý trung thực: số đo trên PYTHON máy laptop (Windows). Trên điện thoại qua WebCrypto/Canvas
  có thể chậm hơn — khi trình bày nói rõ 'đo tại chỗ cấu hình X', không đổi thành số điện thoại.
