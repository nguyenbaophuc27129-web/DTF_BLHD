# SỐ LIỆU STEGANALYSIS (PSNR/SSIM) — sinh tự động tools/bench_steganalysis.py
Ngày đo: 01/12/2026 · LSB 1-bit RGB · ảnh RGBA 640x480 · container SGSH 573B

| Ảnh cover | PSNR (RGB) | SSIM (RGB) |
|---|---|---|
| Canvas bài tập (nền trắng + dải đề bài) | 74.22 dB | 0.999991 |
| Ảnh nhiễu RGB ngẫu nhiên (xấu nhất) | 74.23 dB | 1.000000 |
| Màn hình ứng dụng giả lập (gradient + dòng chữ) | 74.16 dB | 0.999990 |
| Nhúng ĐẦY dung lượng (xấu nhất lý thuyết) | 51.15 dB | 0.996000 |

- Gói tin thật 573B: PSNR 74,16–74,23 dB · SSIM 0,99999 (vô hình).
- Đầy 100% dung lượng (xấu nhất lý thuyết): PSNR 51.15 dB (≈ trần lý thuyết LSB 51,14 dB) · SSIM 0.996 — vẫn > 40 dB.
- Byte RGB chỉ lệch ±1 → không phân biệt bằng mắt/histogram.
- Thuật toán LSB sao y tools/bench_zk.py = thuật toán lib/stego.ts của widget thật.
