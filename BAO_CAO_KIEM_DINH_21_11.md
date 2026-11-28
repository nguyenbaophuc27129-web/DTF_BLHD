# BÁO CÁO KIỂM ĐỊNH TOÀN HỆ THỐNG — 21/11/2026

Phạm vi: (I) model AI PhoBERT, (II) vận hành hệ thống, (III) toàn bộ test tự động,
(IV) bộ biểu đồ kiểm chứng chuẩn xuất bản (tạp chí + báo cáo Sở GD&ĐT).

## Kết luận tổng: ĐẠT — hệ thống ổn định, 0 lỗi test, số liệu model nhất quán tuyệt đối.

---

## I. Kiểm định model AI — chuỗi bằng chứng khép kín

| Bước kiểm tra | Kết quả |
|---|---|
| `combined_dataset.csv` | **1.658 dòng**, đủ 4 cột `text,label,nguon,tap`; **0 trùng lặp, 0 ký tự CJK, 0 ô trống** |
| Tách tap | train 1326 / val 166 / test 166 — khớp metrics.json run3 |
| Test set | 166 câu = đúng tổng 5 hàng ma trận (50+15+69+16+16) |
| Ma trận nhầm lẫn run3 (đọc từ PNG gốc Colab) | Tính ngược macro-F1 từ ma trận = **0.7454 ≈ 0.7453 khớp tuyệt đối** metrics.json |
| Recall từng lớp từ ma trận | 0:76% · 1:93.33% · 2:63.77% · 3:81.25% · 4:87.5% — khớp 5/5 metrics.json |
| Weighted-F1 tính lại từ CM | 0.74234 ≈ 0.7423 khớp |
| Accuracy tính lại | 123/166 = 0.74096 ≈ 0.741 khớp |
| Số 0.7453 nhất quán toàn repo | grep khớp 10+ file (MODEL_CARD, EVIDENCE_PACK trang 3, README, BAO_CAO_KIEM_DINH_17_11, NHAT_KY_01_11...) — không có chỗ nào lệch |

Chỉ số chính thức (run 3, test 166, chấm MỘT LẦN, seed 2026):

| Lớp | Support | Precision | Recall | F1 |
|---|---|---|---|---|
| Cấp 0 Bình thường | 50 | 71.70% | 76.00% | 73.79% |
| Cấp 1 Mâu thuẫn nhỏ | 15 | 53.85% | **93.33%** | 68.30% |
| Cấp 2 Tẩy chay/Nói xấu | 69 | 88.00% | 63.77% | 73.95% |
| Cấp 3 Đe dọa/Tống tiền | 16 | 68.42% | 81.25% | 74.28% |
| Cấp 4 Bạo lực thể xác | 16 | 77.78% | **87.50%** | 82.36% |
| **Macro** | 166 | 71.95% | 80.37% | **74.53%** |

Đọc theo hướng an toàn: 2 mẫu C4 duy nhất trượt xuống C3 (vẫn kích điều phối BGH <60s — không
tin nguy hiểm nào thoát vòng cảnh báo); sai lệch của C0 là báo động nhầm (hướng an toàn);
giới hạn trung thực đã khai báo: 20.3% C2 trượt về C0.

## II. Vận hành hệ thống

| Hạng mục | Trạng thái |
|---|---|
| Backend boot + toàn bộ endpoint | OK (pytest 59/59 qua TestClient) |
| Chuỗi ZK đầu-cuối (widget → submit → verify) | **PASS** `check_widget_zk.py`: AES-GCM round-trip khớp byte, `/verify/{sha256}` level=2, server không biết nội dung |
| Giải mã dashboard giáo viên | **PASS** `check_teacher_decode.py`: magic SGSH, mã bảo mật trường + MK cấp 2, không rò rỉ plaintext |
| SQLite local `stegshield.db` | 491KB, đã seed đầy đủ (~120 tài khoản + posts) |
| Model runtime backend | Kiến trúc 2 chế độ: `HF_MODEL_ID` đặt thì gọi HF Inference API (mapping nhãn robust cả LABEL_n và tên), lỗi/bỏ trống → rule-based fallback không crash. **LƯU Ý P0: model final đang ở Drive, CHƯA push HF Hub + CHƯA gắn HF_MODEL_ID/HF_TOKEN vào Railway** |
| `.env` | Chỉ có `.env.example` — máy này không có key prod (SMS/Supabase) — đúng theo nguyên tắc quản lý key |

## III. Test tự động toàn bộ (21/11/2026)

| Bộ test | Kết quả |
|---|---|
| pytest backend | **59/59 PASS** (3'13") |
| vitest frontend | **40/40 PASS** (6 file) |
| tsc --noEmit | **0 lỗi** |
| check_widget_zk.py | **PASS toàn chuỗi** |
| check_teacher_decode.py | **PASS toàn chuỗi** |

## IV. Phát hiện + xử lý LỖI SỐ LIỆU trong bộ biểu đồ cũ (quan trọng nhất phiên)

`generate_report_charts.py` và `generate_final_ai_pipeline_chart.py` (sinh ra 6 PNG cũ ở root)
chứa số liệu KHÔNG khớp bằng chứng Colab:
1. Ma trận nhầm lẫn ghi `[38,8,4,0,0 / 0,14,1,0,0 / 14,9,44,2,0 / 0,0,2,13,1 / 0,0,0,2,14]`
   — thật: `[38,2,6,2,2 / 0,14,0,1,0 / 14,9,44,1,1 / 1,1,0,13,1 / 0,0,0,2,14]`
   (tổng hàng trùng khớp nên mắt thường không phát hiện được — nguy hiểm khi đối chiếu với PNG gốc).
2. F1 từng lớp ghi `[76.8, 77.8, 65.7, 72.2, 80.0]` — thật: `[73.8, 68.3, 74.0, 74.3, 82.4]`.
3. Nhãn lớp không chuẩn ("2: Cô lập", "3: Tống tiền") — đã đổi theo định nghĩa NĐ 80.

Xử lý:
- Viết script mới **`generate_bieu_do_kiem_dinh.py`** (root) — đọc thẳng metrics.json + CSV,
  self-test dừng nếu lệch, xuất PNG 300dpi + PDF vector vào `bieu_do_kiem_dinh/`.
- **Ghi đè 5 PNG cũ ở root bằng bản đúng** (cùng tên file — mọi chỗ đã chèn ảnh theo đường dẫn cũ tự được sửa).
- Sửa hằng số sai trong 2 script cũ (nếu chạy nhầm không còn tái tạo số sai).
- Xóa/ghi đè = bản sai không còn tồn tại ở root; chi tiết lịch sử lỗi trong `bieu_do_kiem_dinh/README_BIEU_DO.md`.

## V. Việc còn mở (không chặn kiểm định máy này, chờ người)

1. **P0** Push model run3 từ Drive lên HF Hub (private) → đặt `HF_MODEL_ID` + `HF_TOKEN` trên Railway.
2. Kappa đồng thuận 200 câu (K1+K2) — `data/v2/tinh_kappa.py` đã sẵn.
3. Key SMS gateway + Supabase prod → nạp `.env` phía deploy.
4. Số liệu pilot thật cho báo cáo Sở (sau 23/11) — nguyên tắc "1 nguồn — 2 bản xuất".

---
*Kiểm định thực hiện tự động 21/11/2026 · script: `generate_bieu_do_kiem_dinh.py` · bằng chứng: `steg-shield/docs/chay_colab/run{1,2,3}_*`*
