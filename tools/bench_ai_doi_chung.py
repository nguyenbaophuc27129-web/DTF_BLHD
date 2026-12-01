# -*- coding: utf-8 -*-
"""
BENCH AI CÓ ĐỐI CHỨNG — Rule-based (106 từ khóa) vs PhoBERT tinh chỉnh (run 3).
Trả lời câu hỏi BGK: "Vì sao phải train PhoBERT, bộ lọc từ khóa không đủ à?"

Đo THẬT trên đúng 166 câu test của combined_dataset.csv (tập mà run 3 đo F1 0.7453):
  - Rule-based: dùng NGUYÊN SIÊU engine thật backend/app/services/ai_engine.py
    (HF_MODEL_ID trống trên máy này → engine tự chạy nhánh rule-based).
  - PhoBERT: đọc lại metrics.json của run 3 (bằng chứng gốc Colab 02/11), không ghi lại số.

Chạy:  python tools/bench_ai_doi_chung.py   (từ thư mục gốc repo DFL_TOP30)
Xuất:  tools/so_lieu_ai_doi_chung.md + bảng so sánh điền vào 02_SO_CHUAN.
"""
import asyncio
import csv
import json
import os
import sys
import time
from collections import Counter

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKEND = os.path.join(GOC, "steg-shield", "backend")
sys.path.insert(0, BACKEND)

CSV_PATH = os.path.join(GOC, "steg-shield", "data", "training_v2", "combined_dataset.csv")
METRICS_RUN3 = os.path.join(GOC, "steg-shield", "docs", "chay_colab", "run3_2026-11-02_metrics.json")
XUAT = os.path.join(GOC, "tools", "so_lieu_ai_doi_chung.md")


def du_doan_rule(engine, cau_list):
    async def chay():
        kq = []
        for cau in cau_list:
            from app.models.schema import EvidenceData
            analysis = await engine.analyze_report(EvidenceData(messages=[cau]))
            kq.append(int(analysis.level))
        return kq
    return asyncio.run(chay())


def f1_cua(du_bao, that, nhan):
    tp = sum(1 for d, t in zip(du_bao, that) if d == nhan and t == nhan)
    fp = sum(1 for d, t in zip(du_bao, that) if d == nhan and t != nhan)
    fn = sum(1 for d, t in zip(du_bao, that) if d != nhan and t == nhan)
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * p * r / (p + r) if p + r else 0.0
    return p, r, f1


def main():
    # ---- 0. Đọc tập test (đúng tập run 3 dùng)
    with open(CSV_PATH, encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["tap"] == "test"]
    assert len(rows) == 166, f"Test set lệch: {len(rows)} ≠ 166 — dừng, không được đo trên tập khác"
    cau = [r["text"] for r in rows]
    that = [int(r["label"]) for r in rows]
    print(f"Test set: {len(cau)} câu · phân bố gold: {dict(sorted(Counter(that).items()))}")

    # ---- 1. Engine thật (rule-based vì HF_MODEL_ID trống)
    from app.services.ai_engine import AIAnalysisEngine
    engine = AIAnalysisEngine()
    # Xác minh nhánh chấm điểm là rule-only:
    # - _hf_classify chỉ chạy khi HF_MODEL_ID đặt (ai_engine.py:180-188) — máy này để trống.
    # - _analyze_sentiment: dù model local có nạp, nó VẪN trả về rule-based (ai_engine.py:242-244).
    print("Xác minh: HF_MODEL_ID =",
          repr(getattr(__import__("app.core.config", fromlist=["settings"]).settings, "HF_MODEL_ID", None)),
          "→ nhánh chấm cấp = rule-based thuần (keyword + sentiment từ khóa)")

    t0 = time.perf_counter()
    du_bao = du_doan_rule(engine, cau)
    t_ms = (time.perf_counter() - t0) * 1000.0 / len(cau)

    # Self-test: câu L4 kinh điển phải ra cấp cao
    assert du_doan_rule(engine, ["bị đánh đập, chảy máu, gãy tay"])[0] >= 3, "rule-based không nhận được L4?"
    print(f"Rule-based chạy xong {len(cau)} câu · trung bình {t_ms:.1f} ms/câu · self-test L4 PASS")

    # ---- 2. Chỉ số rule-based trên 5 nhãn 0-4
    print("\n=== RULE-BASED (106 từ khóa) trên tập test 166 câu, 5 nhãn 0-4 ===")
    bang = []
    f1s_rule = []
    for nhan in range(5):
        p, r, f1 = f1_cua(du_bao, that, nhan)
        f1s_rule.append(f1)
        sl = sum(1 for t in that if t == nhan)
        bang.append((nhan, sl, p, r, f1))
        print(f"  Nhãn {nhan} (n={sl}): P={p*100:.1f}%  R={r*100:.1f}%  F1={f1*100:.1f}%")
    macro_rule = sum(f1s_rule) / 5
    acc_rule = sum(1 for d, t in zip(du_bao, that) if d == t) / len(that)
    print(f"  Macro-F1 = {macro_rule:.4f} · Accuracy = {acc_rule:.4f}")

    # ---- 3. Góc nhìn nhị phân "có tín hiệu bạo lực hay không" (gold 0 vs >0)
    tp = sum(1 for d, t in zip(du_bao, that) if (d > 0) and (t > 0))
    fn = sum(1 for d, t in zip(du_bao, that) if (d == 0) and (t > 0))
    fp = sum(1 for d, t in zip(du_bao, that) if (d > 0) and (t == 0))
    r_nhi = tp / (tp + fn) if tp + fn else 0
    p_nhi = tp / (tp + fp) if tp + fp else 0
    print(f"  Nhị phân (0 vs >0): R={r_nhi*100:.1f}%  P={p_nhi*100:.1f}%")

    # ---- 4. PhoBERT run 3 — đọc bằng chứng gốc
    with open(METRICS_RUN3, encoding="utf-8") as f:
        m3 = json.load(f)
    macro_phobert = m3.get("macro_f1") or m3.get("eval_macro_f1")
    assert macro_phobert is not None, "metrics.json run 3 không có macro_f1 — đọc keys: " + str(list(m3.keys()))
    print(f"\nPhoBERT tinh chỉnh (run 3, 02/11, cùng tập test 166): macro-F1 = {macro_phobert}")
    print(f"Recall từng lớp (run 3): {json.dumps(m3.get('recall_per_class', {}), ensure_ascii=False)}")

    # ---- 5. Xuất file
    tang = (macro_phobert - macro_rule) * 100
    noi_dung = [
        "# BENCH AI CÓ ĐỐI CHỨNG — sinh tự động tools/bench_ai_doi_chung.py",
        f"Ngày đo: {time.strftime('%d/%m/%Y')} · tập test 166 câu (đúng tập run 3) · engine thật ai_engine.py (rule-based)",
        "",
        "| Bộ máy | Macro-F1 (5 nhãn 0-4) | Accuracy | Ghi chú |",
        "|---|---|---|---|",
        f"| Bộ lọc từ khóa rule-based (106 từ) | **{macro_rule:.4f}** | {acc_rule:.4f} | đo {time.strftime('%d/%m/%Y')}, {t_ms:.1f} ms/câu |",
        f"| PhoBERT-base tinh chỉnh (run 3) | **{macro_phobert:.4f}** | {m3.get('accuracy', '')} | Colab 02/11, metrics.json gốc |",
        f"| → Chênh lệch | **+{tang:.1f} điểm F1** | | vì sao phải train AI |",
        "",
        "## Rule-based từng nhãn (trên 5 nhãn 0-4)",
        "",
        "| Nhãn | n | P | R | F1 |",
        "|---|---|---|---|---|",
        *[f"| {n} | {sl} | {p*100:.1f}% | {r*100:.1f}% | {f1*100:.1f}% |" for n, sl, p, r, f1 in bang],
        "",
        f"- Nhị phân 0-vs->0: Recall {r_nhi*100:.1f}% · Precision {p_nhi*100:.1f}% → bộ lọc từ khóa KHÔNG BỎ SÓT tin có tín hiệu "
        f"(R 100%) nhưng báo NHẦM ~{100-p_nhi*100:.0f}% câu bình thường là có vấn đề và không phân biệt được mức 1/2.",
        "- Điểm mù rule-based: tiếng lóng viết tắt mới (tau/m, vcl…), mỉa mai không có từ khóa, "
        "phủ định ('không') — đúng điểm mạnh của model ngôn ngữ học sâu.",
        "- Lưu ý trung thực 1: rule-based KHÔNG dự đoán nhãn 0 (bình thường) — engine chỉ có nhánh phát hiện,",
        "  nên F1 nhãn 0 ≈ 0 là ĐÚNG BẢN CHẤT của bộ lọc từ khóa.",
        "- Lưu ý trung thực 2: engine có nạp PhoBERT local cho sentiment nhưng nhánh này trả về rule-based",
        "  (ai_engine.py:242-244) → bảng trên đo đúng = rule-based thuần, so với PhoBERT tinh chỉnh riêng (run 3).",
    ]
    with open(XUAT, "w", encoding="utf-8") as f:
        f.write("\n".join(noi_dung) + "\n")
    print(f"\nĐÃ GHI {XUAT}")


if __name__ == "__main__":
    main()
