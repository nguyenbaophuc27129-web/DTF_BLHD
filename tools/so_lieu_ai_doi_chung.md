# BENCH AI CÓ ĐỐI CHỨNG — sinh tự động tools/bench_ai_doi_chung.py
Ngày đo: 01/12/2026 · tập test 166 câu (đúng tập run 3) · engine thật ai_engine.py (rule-based)

| Bộ máy | Macro-F1 (5 nhãn 0-4) | Accuracy | Ghi chú |
|---|---|---|---|
| Bộ lọc từ khóa rule-based (106 từ) | **0.1541** | 0.1386 | đo 01/12/2026, 23.3 ms/câu |
| PhoBERT-base tinh chỉnh (run 3) | **0.7453** | 0.741 | Colab 02/11, metrics.json gốc |
| → Chênh lệch | **+59.1 điểm F1** | | vì sao phải train AI |

## Rule-based từng nhãn (trên 5 nhãn 0-4)

| Nhãn | n | P | R | F1 |
|---|---|---|---|---|
| 0 | 50 | 0.0% | 0.0% | 0.0% |
| 1 | 15 | 10.2% | 100.0% | 18.5% |
| 2 | 69 | 0.0% | 0.0% | 0.0% |
| 3 | 16 | 66.7% | 12.5% | 21.1% |
| 4 | 16 | 37.5% | 37.5% | 37.5% |

- Nhị phân 0-vs->0: Recall 100.0% · Precision 69.9% → bộ lọc từ khóa KHÔNG BỎ SÓT tin có tín hiệu (R 100%) nhưng báo NHẦM ~30% câu bình thường là có vấn đề và không phân biệt được mức 1/2.
- Điểm mù rule-based: tiếng lóng viết tắt mới (tau/m, vcl…), mỉa mai không có từ khóa, phủ định ('không') — đúng điểm mạnh của model ngôn ngữ học sâu.
- Lưu ý trung thực 1: rule-based KHÔNG dự đoán nhãn 0 (bình thường) — engine chỉ có nhánh phát hiện,
  nên F1 nhãn 0 ≈ 0 là ĐÚNG BẢN CHẤT của bộ lọc từ khóa.
- Lưu ý trung thực 2: engine có nạp PhoBERT local cho sentiment nhưng nhánh này trả về rule-based
  (ai_engine.py:242-244) → bảng trên đo đúng = rule-based thuần, so với PhoBERT tinh chỉnh riêng (run 3).
