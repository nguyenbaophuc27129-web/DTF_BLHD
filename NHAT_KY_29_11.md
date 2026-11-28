# NHẬT KÝ LÀM VIỆC — 29/11/2026 (đại phẫu tranh giải TOP 30)

## Bối cảnh
Vào TOP 30 quốc tế Data for Life mùa 4 → Triển lãm TECHFEST Phố đi bộ Hồ Gươm (đầu 12/2026),
BGK đi từng gian hàng chấm trực tiếp → TOP 10 → Chung kết VTV. Đối thủ: startup có doanh thu,
đơn vị công an chuyên nghiệp. Mục tiêu: CÓ GIẢI (ưu tiên giải phụ, Ba là kỳ tích).

## Đã làm hôm nay
1. **Chuyển kho sang `DFL_TOP30/`** — clone giữ nguyên lịch sử git, code vào `steg-shield/`,
   đồng bộ working tree chưa commit + `.env.local` (script `tools/sync_tu_thu_muc_cu.sh`).
   Commit chuyển đổi + commit bộ tài liệu tranh giải → **push thành công lên GitHub DTF_BLHD**.
   pytest chạy lại tại vị trí mới: **59/59 xanh**.
2. **Kiểm định code thật trước khi nói với BGK**: panic 3 ngón CÓ (giữ 800ms), SMS eSMS.vn
   có sẵn + SANDBOX=1 không phí, rule-based ~106 từ khóa ("100+" là đúng), HF_MODEL_ID chờ token.
3. **Chốt bia số chuẩn duy nhất** `02_SO_CHUAN_DUY_NHAT.md` + bảng CẤM DÙNG các số đã từng ghi sai.
4. **Sửa 7 chỗ sai số** trong 3 tài liệu thi (0.812→0.7453, "PhoBERT v4"→base, SLA 4h→24/48/72,
   47→59 tests, "84%/92%"→số có nguồn UNESCO/UNICEF/PISA, "3–5ms"→2,0ms đo được).
5. **Bench số liệu cứng** `tools/bench_zk.py`: gói tin PNG ~3 KB, PBKDF2 150k = 103 ms,
   AES-GCM 2,0 ms, trích ngược 2,2 ms, LSB cap 115.192B. Self-test round-trip PASS.
6. **Viết bộ tài liệu tranh giải** (xem README.md mục lục): trả lời Google Form, kế hoạch
   4 cửa giải + ngân sách hybrid 0đ, poster A0 + tờ rơi A4 (HTML in được), 5 thang đo +
   script khảo sát (self-test PASS, delta +25% đúng toán), pitch booth 5 phút + 16 Q&A,
   storyboard clip 3 phút.

## Việc nhóm tự làm tiếp (không chờ AI — chi tiết trong 00_KE_HOACH_GIANH_GIAI.md mục 4)
- Khoá khảo sát toàn trường (TD1) → chạy `khao-sat/tong_hop_khao_sat.py` → chèn số Delta vào
  01 + poster + pitch. Đây là con số chốt đòn Google Form.
- Kappa 200 câu (k1/k2 gán nhãn độc lập) → `data/v2/tinh_kappa.py`.
- Quay clip theo `video/KICHBAN_CLIP_DEMO.md`; in poster + tờ rơi (mở HTML bằng Chrome → Ctrl+P).
- Tổng duyệt offline kit ×2 trước ngày thi; điền các chỗ "n = __" trong slide/QA bằng số thật.

## Bài học kỹ thuật hôm nay
- Shell môi trường mất biến `$` → viết script vào file rồi `bash file.sh`, không inline.
- robocopy hiểu `/` trong đường dẫn là switch → dùng `cp`.
- Clone git KHÔNG mang: git config local (phải set lại user.name/email), working tree chưa
  commit, file bị ignore (.env.local) → luôn sync tay + chạy lại test sau khi chuyển kho.
- Số liệu trong tài liệu mới (do công cụ khác viết) phải đối chiếu metrics.json trước khi tin —
  phát hiện 4 nhóm số sai, nếu không audit sẽ bị BGK vạch khi đối chiếu bằng chứng.
