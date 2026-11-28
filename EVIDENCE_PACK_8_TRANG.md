# BỘ BẰNG CHỨNG CẦM TAY (EVIDENCE PACK) — 8 TRANG IN GIẤY

> **Mục đích**: khi giám khảo nghi ngờ bất kỳ con số nào, đội LẬT TỪNG TRANG GIẤY này ra —
> mọi con số đều có nguồn. In 2 bộ (chính + dự phòng), đóng bìa nhựa, mang ngày thi 07/11.
> Mọi chỗ `[ĐIỀN]` phải được điền trước 06/11 tối (snapshot). Số liệu GIỐNG NHAU tuyệt đối
> với slide và báo cáo Sở ("1 nguồn — 2 bản xuất" — Google Sheet ẩn danh).

---

## TRANG 1 — VẤN ĐỀ VÀ NGƯỜI DÙNG (tóm tắt 1 trang Người dùng–Đầu vào–Đầu ra)

| | Đầu vào | Hệ thống làm gì | Đầu ra |
|---|---|---|---|
| **Học sinh** (người gặp nguy) | Nội dung bắt nạt + ảnh/tin nhắn, mã hóa + giấu trong ảnh ngay trên máy | Nhận "ảnh bài tập" vô hình, bảo vệ 4 kẻ thù (trang 2) | Biên nhận + SHA-256, được liên hệ nếu em tự nguyện |
| **GVCN / Tổ tư vấn** | Báo cáo đã điều phối (không biết ai gửi) | Hàng đợi + SLA đồng hồ + AI tô đỏ tín hiệu rủi ro | Xử lý đúng hạn 24–48h theo NĐ 80/2017 |
| **BGH** | Cảnh báo cấp 3/4 | Email + SMS < 60 giây, dashboard thống kê | Quyết định theo thang độ lộ 0–3, không đối chất ban đầu |

- Vấn đề: `[ĐIỀN — % em "từng bị/chứng kiến nhưng không nói" theo khảo sát trường]`
- 3 nỗi sợ khiến em im lặng: sợ kẻ bắt nạt biết · sợ bạn bè biết · sợ phụ huynh/bị trách.

## TRANG 2 — BẢNG 4 KẺ THÙ (vì sao form ẩn danh thường là chưa đủ)

| Kẻ thù | Form ẩn danh thường | STEG-SHIELD |
|---|---|---|
| K1 — Người nhìn màn hình | Thấy ngay nút "BÁO CÁO BẠO LỰC" | Website trường bình thường, portal vô hình (giữ logo 3s) |
| K2 — Kẻ mượn máy | Lịch sử/đề xuất dữ liệu lộ | Panic mode xóa dấu vết (Ctrl+Shift+X) |
| K3 — Máy chung/xe cộ | Trong gallery thấy "bang-bao-cao.png" | Gallery chỉ thấy "ảnh bài tập" |
| K4 — Rò rỉ máy chủ | Server đọc được nội dung | Server KHÔNG có nội dung (AES-256-GCM client-side + LSB) |

## TRANG 3 — SỐ AI THẬT: F1 + CONFUSION MATRIX

- Model: PhoBERT-base fine-tune, Colab T4, seed 2026, max_length 128, class-weighted loss
- Dataset: **1.658 câu** (951 ViHSD quy đổi có soát tay + 707 tự thu thập: seed nhóm +
  Excel nhóm DATA + mẫu gán tay), 5 nhãn 0–4, stratified 80/10/10 seed 2026 —
  train 1326 / val 166 / test 166 (`data/training_v2/combined_dataset.csv`)
- **macro-F1: 0.7453** — **weighted-F1: 0.7423** — accuracy: **0.741** (test 166 câu, chấm MỘT LẦN)
- Recall lớp 3/4 (an toàn): **0.8125 / 0.875** — ưu tiên recall-first (bỏ sót nguy hiểm
  tệ hơn báo nhầm); recall lớp 1: 0.9333
- Hành trình 3 run (mỗi run sửa 1 lỗi thật — câu chuyện dữ liệu):
  0.3999 (bug validation rỗng, 409 câu) → 0.5601 (lớp hiếm sập, 1.360 câu)
  → **0.7453** (class weight + 1.658 câu)
- Confusion matrix: hình in kèm trang này —
  in từ `steg-shield/docs/chay_colab/run3_2026-11-02_confusion_matrix.png` `[DÁN ẢNH]`
- Hợp tác gán nhãn: kappa 2 người gán chéo 200 câu = `[ĐIỀN — chưa đo; nếu không kịp:
  KHÔNG nêu con số, thay bằng: "ranh giới nhãn do trưởng nhóm dữ liệu chốt thành văn bản
  (data/v2/NOTES.md) + soát tay 73 dòng nghi nhãn 3 của ViHSD có audit trail"]`
- Screenshot Colab chạy thật: `[DÁN ẢNH — chụp Cell 3 in tap sizes 1326/166/166 + Cell 4 in trọng số lớp]`
- Nguồn: `metrics.json` trên Drive `MyDrive/STEG-SHIELD/phobert-stegshield/` (bản lưu
  `docs/chay_colab/run3_2026-11-02_metrics.json`) + `docs/MODEL_CARD.md` (đã điền đủ)

## TRANG 4 — SỐ THÍ ĐIỂM CỦA CHÍNH TRƯỜNG (từ 20/10/2026)

- Ngày ra mắt toàn trường (khối 10–12): 20/10/2026 — snapshot chốt: 06/11/2026
- Tổng báo cáo hợp lệ: `[ĐIỀN]` (ngưỡng pilot ≥ 30)
- Theo cấp độ: L1 `[ĐIỀN]` · L2 `[ĐIỀN]` · L3 `[ĐIỀN]` · L4 `[ĐIỀN]`
- Lượt quét QR / mở cổng portal (Supabase metadata): `[ĐIỀN]`
- SLA xử lý đúng hạn: `[ĐIỀN]%` (cam kết ≥ 90%) · 0 rò rỉ thông tin
- Xu hướng 14 ngày: ảnh chụp dashboard `[DÁN ẢNH]`
- Nguồn: SQL đếm bảng `reports` Supabase — chỉ metadata, không nội dung.

## TRANG 5 — KHẢO SÁT ÁN PHÁP TOÀN TRƯỜNG (3 câu, ẩn danh, 0 đồng)

| Câu hỏi | "Không dám/Không" | "Có" | "Không chắc" |
|---|---|---|---|
| C1. Nếu có nút TO "BÁO CÁO BẠO LỰC" hiện giữa lớp, em có dám bấm? | `[ĐIỀN %]` | `[ĐIỀN]` | `[ĐIỀN]` |
| C2. Nếu bài nộp trông như ảnh bài tập thường, em có gửi chuyện thật? | `[ĐIỀN]` | `[ĐIỀN %]` | `[ĐIỀN]` |
| C3. Em từng chứng kiến/bị bắt nạt nhưng KHÔNG nói với ai — vì sợ bị phát hiện? | `[ĐIỀN]` | `[ĐIỀN %]` | `[ĐIỀN]` |

- Số phiếu: `[ĐIỀN ≥ 300]` — phát qua GVCN, 1 tiết sinh hoạt lớp, thu `[ĐIỀN ngày]`
- Form mẫu: `steg-shield/demo/khao-sat-an-phap.html` (kèm in minh chứng)

## TRANG 6 — CẢNH BÁO < 60 GIÂY: LOG THỜI GIAN THẬT

| Lần | Giờ nộp (điện thoại) | Giờ email đến | Giờ SMS đến | Số giây |
|---|---|---|---|---|
| 1 | `[ĐIỀN]` | `[ĐIỀN]` | `[ĐIỀN]` | `[ĐIỀN]` |
| 2 | `[ĐIỀN]` | `[ĐIỀN]` | `[ĐIỀN]` | `[ĐIỀN]` |
| 3 | `[ĐIỀN]` | `[ĐIỀN]` | `[ĐIỀN]` | `[ĐIỀN]` |

- Ảnh chụp kèm: hộp thư + tin SMS trên điện thoại thật `[DÁN ẢNH]`
- Video 30 giây dự phòng: USB + gửi mail cho chính mình.

## TRANG 7 — MÁY CHỦ BIẾT GÌ / KHÔNG BIẾT GÌ (vòng đời dữ liệu NĐ 13/2023)

**Máy chủ LƯU**: ảnh PNG trông như bài tập · SHA-256 · cấp độ pre-triage · thời điểm · trạng thái xử lý.
**Máy chủ KHÔNG lưu**: nội dung tin nhắn · ảnh gốc · giọng nói · tên/ lớp/ ai gửi (trừ khi em TỰ NGUYỆN điền liên hệ).
**Giải mã chỉ xảy ra trên máy người xử lý** — bằng AES key phái sinh từ mã bảo mật trường; server không có khóa.

Vòng đời: Tiếp nhận ẩn → Phân cấp (AI + con người) → Nạn nhân định tốc độ (Chỉ ghi nhận / Hành động)
→ Hành động theo thang độ lộ 0–3 → Theo dõi trả đũa 3/7/30 ngày. Xóa dữ liệu: ảnh + dòng reports
xóa khi trường chốt kết thúc vụ; feedback dùng retrain chỉ lưu khi GV tick đồng ý.

## TRANG 8 — CHỨNG NHẬN KỸ THUẬT + GIỚI HẠN (trung thực công bố)

- Kiểm thử tự động: **44** pytest + **39** vitest, tất cả ĐẠT (ngày chạy **03/11/2026**,
  chạy lại toàn bộ trước khi điền — TypeScript `tsc --noEmit` 0 lỗi)
- Kiểm chứng prod 10/10 hạng mục: `[ĐIỀN ngày + link bảng]`
- Trang `/verify` công khai: giám khảo tự dán SHA-256 → xác nhận tồn tại mà không xem được nội dung
- **Giới hạn trung thực**: (1) SHA-256 chứng minh toàn vẹn TỪ LÚC NỘP, không chứng minh thật/giả trước đó;
  (2) 1 khóa/trường — lộ trình Shamir 2-trong-3 khi nhân rộng; (3) F1 công bố là số thật trên tập test
  cố định seed 2026, không tune trên test; (4) cảnh báo là TIẾP NHẬN tự nguyện, KHÔNG giám sát —
  hệ thống không đọc máy ai, không theo dõi hành vi.
- Model Card đầy đủ: `steg-shield/docs/MODEL_CARD.md` · Mô hình bảo mật: `docs/SECURITY_MODEL.md`

---

### Quy tắc sử dụng trong phòng thi
1. Không tự lật trước — chỉ lật KHI giám khảo hỏi con số tương ứng.
2. Chỉ đọc số + chỉ vào nguồn in trên trang, KHÔNG giải thích dài.
3. Con số nào chưa điền = KHÔNG được nói trong bài (chỉ nói số có bằng chứng).
4. Sau thi: bộ này + biên bản SLA + phiếu khảo sát → hồ sơ bằng chứng Vòng Triển lãm.
