# 03 — AUDIT GÓP Ý NGOÀI + CHỐT VIỆC CÒN LẠI (01/12/2026)

> Đối chiếu 100% góp ý "KH cải thiện" (2 email góp ý + bộ lỗ hổng kỹ thuật) với **CODE THẬT
> trong repo `DTF_BLHD`** — không tin mô tả trong PDF hồ sơ cũ (đã lỗi thời so với code).
> Kết luận tổng: **góp ý chất lượng, nhưng 2/4 "lỗ hổng" là SAI so với hệ thống thực tế**
> (góp ý chỉ nhìn hồ sơ cũ) — 2 lỗ hổng còn lại ĐÚNG và đã có hướng xử lý. Đàn em đã vá
> bằng TÀI LIỆU + SỐ THỰC NGHIỆM, KHÔNG đụng code trước freeze 18h 02/12.

---

## 1. BẢNG PHÁN ĐỊNH TỪNG GÓP Ý

### Lỗ hổng 1 — "ZK mâu thuẫn PhoBERT trên server" → ❌ SAI với code hiện tại (đã làm đúng từ trước)
**Kiểm chứng:** góp ý nói server PhoBERT đọc nội dung để điều phối — thực tế code là đúng
mô hình **Split-Pipeline** mà góp ý yêu cầu:
- `frontend/lib/preTriage.ts` — bộ pre-triage chạy **trên trình duyệt học sinh**, sinh nhãn
  1–4 + từ khóa, gửi kèm metadata (docstring file nói rõ "server điều phối ngay mà KHÔNG cần
  đọc nội dung — zero-knowledge").
- `backend/app/main.py:901-983` (`POST /api/v1/reports/submit`) — server chỉ nhận: ảnh stego +
  challenge + `pre_level` + metadata. **Không có một cột plaintext nào.** Điều phối <60s chạy
  theo `pre_level` của client (`main.py:962`).
- AI tinh chỉnh (`/api/v1/reports/{id}/analyze`, `main.py:1233`) chỉ chạy **sau khi GV/BGH đã
  decode client-side** (giao-vien.html giải mã bằng canvas trên máy GV, `check_teacher_decode.py`
  11/11 PASS), nhận text từ người có thẩm quyền + audit, và **chỉ lưu kết quả nhãn** (`main.py:1261-1266`).

**Hành động đã làm:** câu trả lời chuẩn 1 câu → Q&A **Q17** (mới, 01/12); sửa câu chữ sơ đồ
Tầng 3 trong hồ sơ khi in lại; thêm dòng CẤM DÙNG "server AI đọc nội dung". **Không đổi code.**

### Lỗ hổng 2 — "school_id công khai → tạo lại khóa giải mã tất cả" → ❌ SAI hoàn toàn với hệ thống
**Kiểm chứng:** khóa AES = `PBKDF2-HMAC-SHA256(150.000 vòng, MÃ BẢO MẬT TRƯỜNG, kdf_salt trường)`
— KHÔNG dẫn xuất từ school_id/slug. Thuộc tính `data-school` chỉ chứa **slug để định tuyến**;
`kdf_salt` công khai là thiết kế chuẩn PBKDF2. Mã bảo mật in giấy, không nằm trong HTML
(checklist go-live mục BM-5 còn bắt gỡ hint demo).
**Rủi ro THẬT còn lại (nói được, đừng né):** nếu HS chia sẻ mã trường ra ngoài → người có mã
giải mã được nội dung báo cáo của trường đó. Giáp: mã phổ biến nội bộ + xoay qua `key_version`
(có sẵn trong schema) + tầng thẩm quyền/audit khi xem dashboard. Hybrid RSA-OAEP = lộ trình V3
(Q&A Q18). **KHÔNG đổi crypto trước freeze** — đổi = vỡ chuỗi kiểm định 10/10 + 11/11 PASS.

### Lỗ hổng 3 — "LSB tràn khi đính video 15MB" → ⚠️ ĐÚNG HỆ TRỌNG — hệ thống ĐÃ có giáp
**Kiểm chứng:** `frontend/lib/stego.ts:54-56` **NÉM LỖI** khi payload vượt capacity (tính trước,
không tràn âm thầm); server chặn ảnh >3MB (`MAX_STEGO_IMAGE_BYTES`); capacity ảnh 640×480 =
115.192B (bench). Luồng hiện tại: văn bản + ảnh + **ghi âm** (`EvidenceUploader.tsx` dùng
MediaRecorder — CÓ THẬT, demo được). **Video KHÔNG có trong luồng** — đúng như góp ý lo.
**Hành động:** không demo video; Q&A Q23 giải thích + lộ trình V3 ".enc + object storage,
nhúng URL vào stego" (chấp nhận hướng đề xuất cho V3, không làm bây giờ).

### Lỗ hổng 4a — chính tả "STEG-SHILED" → ✅ SẠCH trong repo mới
`grep SHILED DFL_TOP30` = **0 kết quả**. Lỗi chỉ nằm trong PDF đề xuất đã nộp (không sửa được
bản nộp). **Quy tắc:** mọi ấn phẩm mới (poster, PPT, standee) phải soát chính tả STEG-SHIELD.

### Lỗ hổng 4b — "hộp thư phản hồi 2 chiều + mã tra cứu" → ⚠️ GAP THẬT, nền đã có, xếp V3
**Kiểm chứng:** trang công khai `/verify/{sha256}` đã có (`main.py:1131`, metadata-only, rate
20/phút) — **SHA-256 chính là mã tra cứu của HS** (đã có sẵn, chi phí 0). Bảng `feedback` tồn tại.
**Hành động:** nói đúng Q&A Q21; thêm cột `public_reply` (lời nhắn BGH hiển thị trên /verify) —
**code sau freeze/TOP 10**, giờ chỉ thiết kế trong tài liệu.

### Góp ý "Trường học Hạnh phúc QĐ 3442" → ✅ NÊN — ĐÃ XÁC MINH NGUỒN + LÀM
QĐ 3442/QĐ-SGDĐT, Sở GD&ĐT TP.HCM, 16/10/2023, 18 tiêu chí/3 nhóm; báo Thanh Niên 09/2026:
tinh gọn còn 9. Đã thêm vào bia số mục 2.3 + slide PPT + Q&A Q24 ("công cụ đo thực chất").

### 3 chốt chặn nghiệp vụ (vu khống / công an phường / hậu kỳ thị) → ⚠️ NỀN CÓ SẴN, lời giải trình mới thêm
| Góp ý | Trong hệ thống đã có | Bổ sung |
|---|---|---|
| Vu khống/triangulation | Trust-Score + shadow-ban (`main.py:956-967`) · "Chỉ ghi nhận" + pattern_count (4.1/4.2) · audit log · heatmap lớp | Q&A **Q19** — "xác minh chéo": gộp mẫu hình → cờ xác minh thực địa → bổ sung chứng cứ qua mã tra cứu |
| Công an phường C4 | dispatch <60s + SHA-256 chứng cứ + NĐ 80/2017 + QUY_TRINH_XU_LY_AN_TOAN | Q&A **Q20** — BGH gọi trực ban + hồ sơ hash; Phiếu tin báo điện tử 1-click = V3 (OpenAPI sẵn `/docs`) |
| Hậu kỳ thị | "theo dõi trả đũa **3/7/30 ngày**" trong QUY_TRINH_XU_LY_AN_TOAN_NAN_NHAN.md | Q&A **Q22** — nói đúng số mình (3/7/30), 90 ngày là mở rộng V3 |

### Bước 2 — benchmark có đối chứng → ✅ ĐÃ LÀM NGAY HÔM NAY (2 script mới + số thật)
| Góp ý yêu cầu | Trạng thái |
|---|---|
| Bảng so sánh bộ lọc từ khóa vs PhoBERT | ✅ **Đo thật 01/12**: rule-based macro-F1 **0,1541** vs PhoBERT **0,7453** (+59 điểm) trên **cùng 166 câu test** — `tools/so_lieu_ai_doi_chung.md`. Bonus: nhị phân R=100%/P=69,9% ("không bỏ sót nhưng 30% báo nhầm") |
| PhoBERT GỐC (không tinh chỉnh) | Không đo được offline → nói lý do kiến trúc (MLM không phân loại nhãn 0-4), **KHÔNG bịa số** |
| PSNR > 45 dB, SSIM > 0,999 | ✅ **Đo thật 01/12**: PSNR 74,16–74,23 dB · SSIM 0,99999 (payload thật); đầy 100% ảnh: PSNR 51,15 dB · SSIM 0,996 — `tools/so_lieu_steganalysis.md` |
| Stress test Android 3GB RAM | ❌ chưa có máy → **cần 1 điện thoại Android tầm thường** (ai trong nhóm có mượn được là được); trước giờ nói "đo laptop, cấu hình X" theo quy tắc bench |

### Bước 3 — pilot + pre/post → ⚠️ PILOT ĐÃ CHẠY THẬT, còn thiếu GIẤY
- Thí điểm THẬT đã chạy **toàn trường DVT GĐ4 20/10→13/11, đánh giá 16–20/11** (góp ý viết
  "chưa pilot" là nhìn hồ sơ cũ).
- **Còn thiếu (việc người):** (1) Biên bản xác nhận thí điểm + đánh giá của BGH + ý kiến Tổ tư
  vấn tâm lý — in từ `KH_Hoat_dong.docx` + checklist nghiệm thu xin ký; (2) khảo sát pre/post
  2 đợt — bộ câu hỏi đã có (`khao-sat/BO_CAU_HOI_HS/GV_GOOGLE_FORM.md`, TD1 = "sẵn sàng báo
  cáo" chính là thang đo pre/post); số điền vào bia số khi có phiếu.

### Bước 4 — Deployment Kit tại booth → ✅ XONG (hôm nay)
`bo-cai/` đóng gói (commit 6c7b895) + FastAPI tự sinh OpenAPI tại `/docs` (nói được với BGK
công an: "chuẩn tích hợp liên thông có sẵn"). Standee QR + video loop 2,5' = checklist booth.

### Kịch bản demo 5 phút → ✅ ĐÃ CÓ (29/11), hiệu chỉnh nhẹ từ góp ý
`slide/KICHBAN_BOOTH_VA_QA.md` mục 1 đã pitch đúng giây. Bổ sung chất liệu: câu lóng Gen Z
"bơ nó đi" (preTriage nhận được), ghi âm 3 giây (có thật), soi DB "chỉ là 1 tấm ảnh" (BM-6),
nhập sai mã bị từ chối (BM-3). **Đổi cách gọi:** "XAI key_phrases tô đỏ" (KHÔNG nói
"attention map" — đã vào danh sách đỏ).

---

## 2. CHECKLIST CÒN LẠI (sau audit — thứ tự theo giờ, freeze 18h 02/12)

### Việc máy (đã xong 01/12)
- [x] bo-cai/ đóng gói + push (commit 6c7b895)
- [x] `tools/bench_steganalysis.py` — PSNR/SSIM (mục 2.1 bia số)
- [x] `tools/bench_ai_doi_chung.py` — rule vs PhoBERT (mục 2.2 bia số)
- [x] 8 Q&A mới (Q17-Q24) + 4 mục danh sách đỏ
- [x] Audit này + bia số cập nhật
- [ ] **PowerPoint deck** (đang làm — commit cuối trước freeze)
- [ ] Chạy lại `check_widget_zk.py` + `check_teacher_decode.py` + pytest 59 ngay trước khi đóng thùng kit

### Việc người (KHÔNG AI làm thay — chia ngay tối nay)
| # | Việc | Ai | Hạn |
|---|---|---|---|
| N1 | Biên bản thí điểm BGH ký + ý kiến Tổ tư vấn | Phúc xin BGH | 02/12 |
| N2 | Khảo sát pre/post: gửi 2 Google Form (HS + GV), đếm phiếu | Cả nhóm | 03/12 |
| N3 | Tạo token HF + nạp `HF_MODEL_ID/HF_TOKEN` vào Railway (P0 từ BAO_CAO_KIEM_DINH) | Phúc | 02/12 |
| N4 | Quay clip 3' theo `video/KICHBAN_CLIP_DEMO.md` + clip loop 2,5' cho màn hình phụ | Cả nhóm | 03/12 |
| N5 | In poster A0 + tờ rơi A4 + standee QR (192.168.137.1 cho offline kit) + in checklist nghiệm thu giấy | Phúc | 04/12 |
| N6 | Mượn 1 Android RAM thấp → đo stress test thật (thay số vào bia số) | Bạn 2 | 04/12 |
| N7 | Học thuộc cùng 1 bộ số: F1 0,7453 · R-L4 87,5% · dataset 1.658 · 59/59 + 40/40 · 3KB/103ms · PSNR 74dB · rule 0,1541 | Cả 3 | trước khi vào booth |
| N8 | Kappa 200 câu (K1+K2, ~2h) — nếu kịp; không kịp dùng bằng chứng quy trình trang 3 | K1+K2 | 05/12 |

### CODE FREEZE — 18h00 ngày 02/12/2026
Sau commit PPT: **không sửa code**, chỉ fix bug trắng chặn demo (bug fix phải chạy lại
`bo-cai/kiem_tra_bo_cai.py` + pytest trước khi đóng thùng).

---

## 3. NHỮNG GÌ GÓP Ý NÓI ĐÚNG VÀ ĐÃ CÓ TRƯỚC ĐÓ (ghi lại để tự tin khi BGK hỏi)
- "Định vị đúng chiến trường: không đua quy mô với startup — đánh bằng kiến trúc ZK +
  câu chuyện 3 HS lớp 12 + chi phí 0đ" — đúng chiến lược `00_KE_HOACH_GIANH_GIAI.md`.
- "Chủ động thừa nhận điểm yếu AI (lớp 2 recall 0,64) + triết lý Recall-First" — đã khai
  báo trung thực trong MODEL_CARD + Evidence Pack trang 3 từ 02/11.
- Kịch bản demo 2 thiết bị + panic <0,1s + soi DB + ting ting — khớp KICHBAN mục 1 đã viết 29/11.
- "Lịch sử commit là hành trình thật" — đúng quy tắc README mục Quy tắc làm việc.
