# 02 — SỐ CHUẨN DUY NHẤT (SINGLE SOURCE OF TRUTH)

> **Nguyên tắc thép:** Mọi con số xuất hiện trong poster, tờ rơi, slide, lời nói trước BGK
> **PHẢI** khớp một dòng trong bảng này, và bảng này chỉ ghi số **có file bằng chứng** trong repo.
> Chưa đo được → nói "đang đo", KHÔNG bịa. Đây là bài học 21/11: biểu đồ viết tay sai số nhưng
> tổng trùng nên mắt không thấy — BGK đối chiếu PNG gốc sẽ nghi là bịa số, chết cả hồ sơ.

---

## 1. BẢNG SỐ CHUẨN (bản 29/11/2026)

### 1.1 Mô hình AI

| Chỉ số | Giá trị chuẩn | Bằng chứng trong repo |
|---|---|---|
| Mô hình | `vinai/phobert-base` fine-tuned (KHÔNG có "PhoBERT v4") | `steg-shield/docs/chay_colab/run3_2026-11-02_metrics.json` |
| Dữ liệu | 1.658 câu tiếng Việt thật (train 1.326 / val 166 / test 166, seed 2026) | file trên + `data/training_v2/combined_dataset.csv` (thư mục data ở BLHĐ) |
| **Macro F1** | **0.7453** (test 166, chấm 1 lần duy nhất) | metrics.json run3 |
| Weighted F1 | 0.7423 | metrics.json run3 |
| Accuracy | 0.7410 | metrics.json run3 |
| Recall lớp 0 Bình thường | 0.7600 | metrics.json run3 |
| Recall lớp 1 Mâu thuẫn nhỏ | 0.9333 | metrics.json run3 |
| Recall lớp 2 Tẩy chay/nói xấu | 0.6377 (**điểm yếu khai báo trung thực**) | metrics.json run3 |
| Recall lớp 3 Đe dọa/tống tiền | 0.8125 | metrics.json run3 |
| Recall lớp 4 Bạo lực vật lý | 0.8750 | metrics.json run3 |
| F1 từng lớp (%) | P: 71.70/53.85/88.00/68.42/77.78 — R: 76/93.33/63.77/81.25/87.5 — F1: 73.79/68.30/73.95/74.28/82.36 | `generate_bieu_do_kiem_dinh.py` (tính NGƯỢC từ ma trận, tự dừng nếu lệch) |
| Tiến trình 3 run | run1 0.3999 (409 câu) → run2 0.5601 (1.360 câu) → run3 0.7453 (1.658 câu) | metrics.json cả 3 run |
| Kiểm định chéo | macro-F1 tính NGƯỢC từ ma trận nhầm = 0.7454 ≈ 0.7453 khớp | `BAO_CAO_KIEM_DINH_21_11.md` (BLHĐ root) |

### 1.2 Bảo mật / Zero-Knowledge

| Chỉ số | Giá trị chuẩn | Bằng chứng |
|---|---|---|
| Phái sinh khóa | PBKDF2-HMAC-SHA256, **150.000 vòng**, salt riêng từng trường | `backend/scripts/check_widget_zk.py` khớp `frontend/lib/crypto.ts` |
| Mã hóa | AES-256-GCM, IV 12 byte đặt trước ciphertext, chạy trên máy học sinh (WebCrypto) | `frontend/lib/crypto.ts` |
| Giấu tin | LSB kênh RGB, MSB-first, container `SGSH` (magic 4B + độ dài 4B + cipher) | `frontend/lib/stego.ts` |
| Dung lượng chứa tối đa 1 ảnh 640×480 | 115.192 byte (~112,5 KB ciphertext) | check_widget_zk.py: `cap = (640*480*3)//8 - 8` |
| Bằng chứng toàn vẹn | SHA-256 của PNG + trang công khai `/verify/{sha256}` (chỉ metadata, rate 20/phút) | `backend/app/main.py`, `frontend/app/verify/page.tsx` |
| Chuỗi kiểm định | check_widget_zk.py **10/10 PASS** + check_teacher_decode.py **11/11 PASS** + check_doet_channel.py **10/10 PASS** (07/12/2026) | `backend/scripts/check_*.py`, `BAO_CAO_KIEM_DINH_17_11.md` |
| Kênh vượt cấp Sở GD&ĐT (LIVE 07/12) | Hybrid **RSA-2048-OAEP(SHA-256) + AES-256-GCM** khóa ngẫu nhiên mỗi báo cáo; trường bị chặn `403`, ép `target_class="VUOT-CAP"`, chỉ Thanh tra Sở giải mã bằng khóa riêng `.pem` thuần RAM | `backend/app/main.py` (`/api/v1/doet/*`), `frontend/lib/doetCrypto.ts`, `tests/test_doet_channel.py` |
| Chống spam & cờ khẩn cấp (07/12) | Rate-limit 2 lớp **10/phút/IP + 30/ngày/IP** (`daily_limiter`) + bắt buộc `challenge` (bcrypt) trên cả legacy & v1; cờ boolean `emergency` định tuyến L4 + SLA 2h không phá Zero-Knowledge | `backend/app/services/ratelimit.py`, `tests/test_legacy_submit_hardening.py` |
| Phiên mở khóa BGH thuần RAM (07/12) | Modal 2 lớp lưu thuần RAM **15 phút idle** (tự khóa + nút "Khóa ngay"); mỗi hồ sơ mở vẫn ghi Audit Trail riêng; xóa rò `private_key` khỏi `decrypt-request` | `frontend/public/giao-vien.html`, `backend/app/main.py` |

### 1.3 Chất lượng phần mềm

| Chỉ số | Giá trị chuẩn | Ghi chú |
|---|---|---|
| Backend pytest | **93/93** (73 cũ + 12 `test_doet_channel` + 8 `test_legacy_submit_hardening`) | ngày 07/12/2026 |
| Frontend vitest | **43/43** (40 cũ + 3 `doetCrypto.test.ts`) | ngày 07/12/2026 |
| TypeScript / Next static build | `next build` (STATIC_EXPORT=1) **15/15 route**, 0 lỗi | ngày 07/12/2026 |

### 1.4 Vận hành

| Chỉ số | Giá trị chuẩn | Bằng chứng |
|---|---|---|
| SLA xử lý (ma trận góp ý 03/12) | L1 24h · L2 12h · L3 2h · L4 2h — L4 điều phối tức thời < 15s (thực tế < 5s) | `frontend/lib/sla.ts` + `backend/app/main.py` `SLA_XU_LY_GIO` |
| Điều phối khẩn cấp L3/L4 | email BGH **< 60 giây** (thiết kế + demo); SMS eSMS.vn qua `SMS_SANDBOX=1` không tốn phí | `backend/app/services/notifier.py` |
| Vòng đời dữ liệu | tự hủy 90 ngày sau hồ sơ Resolved (thiết kế NĐ 13/2023) | `QUY_TRINH_5_BUOC_VA_VONG_DOI_DL.md` |
| Panic mode | giữ **3 ngón 800ms** hoặc Ctrl+Shift+X → đổi màn hình < 0,1s | `frontend/components/panic/PanicProvider.tsx` (touches.length === 3) |
| Chi phí vận hành | ~0đ/năm (Railway + Vercel + Supabase free + Brevo 300 email/ngày + eSMS sandbox) | `DEPLOYMENT.md` |

### 1.5 Thống kê có nguồn (thay cho số "84%"/"92%" không nguồn)

| Số | Nguồn (nói được năm + tổ chức) |
|---|---|
| ~1/3 học sinh (32%) bị bắt nạt ở trường ít nhất 1 lần/tháng | UNESCO, báo cáo *Behind the numbers: ending school violence and bullying*, 2019 |
| 21% thanh thiếu niên Việt Nam từng bị bắt nạt trên mạng; **75% trong số đó KHÔNG biết đường dây trợ giúp** | UNICEF U-Report Việt Nam, 2019 |
| 19,9% học sinh Việt Nam bị bắt nạt vài lần mỗi tháng | PISA (OECD), 2018 |
| Cứ 3 em tuổi 13–15 thì hơn 1 em bị bắt nạt; >150 triệu thanh thiếu niên thế giới bị BVLHĐ | UNICEF |

---

## 2. SỐ ĐO THÊM (đong bằng `tools/bench_zk.py` — 29/11/2026, laptop Windows, Python 3.13)

| Bước | Kết quả | Thời gian |
|---|---|---|
| PBKDF2-HMAC-SHA256 150.000 vòng | khóa 32B | 103 ms |
| AES-256-GCM mã hóa payload 537B | cipher 565B | 2,0 ms |
| LSB giấu 573B vào ảnh 640×480 | container 573B | 2,4 ms |
| **Gói tin PNG (cover bài tập canvas)** | **~3 KB** | — |
| Gói tin PNG (cover ảnh chụp nhiễu — xấu nhất) | ~1.200 KB | — |
| Trích LSB ngược + giải mã + kiểm payload | khớp byte tuyệt đối | 2,2 ms |
| SHA-256 toàn vẹn | hexdigest | 0,08 ms |
| Dung lượng LSB tối đa 1 ảnh 640×480 | 115.192 byte (~112 KB) | payload mẫu chỉ chiếm 0,5% |

**Câu dùng cho pitch:** *"Gói tin gửi lên server chỉ khoảng 3 KB — nhỏ hơn một tin nhắn Zalo kèm ảnh.
Mã hóa toàn bộ mất chưa tới 110 mili-giây trên máy học sinh."*
File bằng chứng: `tools/so_lieu_bench.md` (tự sinh, có ngày + cấu hình máy).

---

## 2.1 STEGANALYSIS — PSNR/SSIM (đo 01/12/2026, `tools/bench_steganalysis.py`, LSB sao y bench_zk)

| Ảnh cover | PSNR (RGB) | SSIM (RGB) |
|---|---|---|
| Canvas bài tập (cover chuẩn demo, payload thật 573B) | **74,22 dB** | **0,999991** |
| Ảnh nhiễu RGB ngẫu nhiên (xấu nhất thực tế) | **74,23 dB** | **1,000000** |
| Màn hình ứng dụng giả lập (gradient + dòng chữ) | **74,16 dB** | **0,999990** |
| Nhúng ĐẦY 100% dung lượng 115.192B (xấu nhất lý thuyết) | **51,15 dB** (≈ trần lý thuyết LSB 51,14) | 0,996 |

**Cách nói với BGK:** *"PSNR 74 dB, SSIM 0,99999 — lệch tối đa ±1 trên mỗi byte RGB, mắt người
và so sánh histogram không phân biệt được. Kể cả nhúng đầy 100% ảnh thì PSNR vẫn 51,15 dB,
vượt ngưỡng 40 dB của giấu tin học thuật."* ⚠️ KHÔNG nói "SSIM > 0,999 ở mọi trường hợp" —
trường hợp đầy 100% là 0,996 (vẫn gần tuyệt đối). File: `tools/so_lieu_steganalysis.md`.

## 2.2 AI CÓ ĐỐI CHỨNG — Rule-based vs PhoBERT (đo 01/12/2026, `tools/bench_ai_doi_chung.py`)

Cùng **1 tập test 166 câu** (đúng tập run 3):

| Bộ máy | Macro-F1 (5 nhãn 0-4) | Accuracy | Ghi chú |
|---|---|---|---|
| Bộ lọc từ khóa rule-based (106 từ) | **0,1541** | 0,1386 | đo 01/12, 23 ms/câu, engine thật `ai_engine.py` |
| PhoBERT-base fine-tuned (run 3) | **0,7453** | 0,7410 | Colab 02/11, metrics.json gốc |
| → Chênh lệch | **+59 điểm F1** | | lý do phải train AI |

- Nhị phân "có tín hiệu bạo lực hay không": Recall **100%** · Precision **69,9%** → từ khóa
  KHÔNG bỏ sót tin nhưng báo nhầm ~30% câu bình thường và không phân biệt được mức 1/2.
- KHÔNG có số "PhoBERT-base không tinh chỉnh = X%" (MLM không phân loại được nhãn 0-4 trực tiếp —
  nói lý do kiến trúc, không bịa số).
- "Chỉnh cấp theo AI" trong backend = rule-based + PhoBERT HF API chỉ khi đặt `HF_MODEL_ID`,
  chỉ nâng cấp không hạ cấp (`ai_engine.py:180-188`). File: `tools/so_lieu_ai_doi_chung.md`.

## 2.3 Chính sách gắn kèm (có văn bản nguồn)

| Văn bản | Dùng ở đâu |
|---|---|
| **QĐ 3442/QĐ-SGDĐT (16/10/2023)** — Sở GD&ĐT TP.HCM, Bộ tiêu chí Trường học Hạnh phúc: 18 tiêu chí/3 nhóm; Sở tinh gọn còn 9 tiêu chí (Thanh Niên 09/2026) | slide "Công cụ đo thực chất" + Q&A nhân rộng; STEG-SHIELD = bảng dữ liệu thực cho tiêu chí "Môi trường an toàn" |

---

## 3. CẤM DÙNG — các số đã từng bị ghi SAI trong tài liệu

| Số sai đã xuất hiện | Sai ở đâu | Số đúng |
|---|---|---|
| "PhoBERT v4, Macro F1 = 0.812" | `QUY_TRINH_5_BUOC_VA_VONG_DOI_DL.md` (đã sửa 29/11) | PhoBERT-base fine-tuned, F1 0.7453 |
| "SLA đếm ngược (4h → 48h)" | file trên (đã sửa) | L1 24h · L2 12h · L3 2h · L4 2h (ma trận 03/12 — L4 điều phối < 15s) |
| "47/47 Pytest" | `CHIENTHUAT_TOP30_QUOCTE_4TANG.md`, `CHUAN_DAU_RA_SAN_PHAM_DFL2026.md` (đã sửa) | **59/59** |
| "84% học sinh không dám lên tiếng", "92%" | `CHUAN_DAU_RA_SAN_PHAM_DFL2026.md`, `QUY_TRINH_5_BUOC...` (đã sửa) | dùng bảng 1.5 có nguồn |
| CM `[38,8,4,0,0...]`, F1 lớp `[76.8,77.8,...]` | script biểu đồ cũ (đã sửa 21/11) | `[38,2,6,2,2...]`, `[73.79,...]` |
| AES-NI "3–5 mili-giây" | `CHIENTHUAT_4TANG` → sửa thành "vài mili-giây" hoặc dùng số đo bench | đo bằng bench |
| "SSIM > 0,999 ở MỌI trường hợp" | (phòng ngừa 01/12) | payload thật 0,99999 · đầy 100% ảnh = 0,996 — nói đủ 2 số |
| "server PhoBERT đọc nội dung tố cáo" | hồ sơ PDF cũ (mâu thuẫn ZK) | nhãn định tuyến do CLIENT gửi sẵn (`frontend/lib/preTriage.ts`); AI tinh chỉnh chỉ chạy SAU khi BGH decode |

**Quy tắc 3 câu khi BGK hỏi số:**
1. Mọi số đều sinh từ file bằng chứng trong repo `DTF_BLHD` — mở file cho xem ngay.
2. Chưa đo được → trả lời thẳng "chúng em chưa đo, mục tiêu X, phương pháp đo là Y".
3. Không làm tròn lên, không đổi đơn vị cho đẹp.
