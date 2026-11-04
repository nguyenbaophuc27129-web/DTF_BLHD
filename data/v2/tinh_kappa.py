"""
STEG-SHIELD — Đo Kappa (2 người gán chéo 200 câu) — điền số vào Evidence Pack trang 3.

Dùng 2 lệnh (từ thư mục steg-shield/):

BƯỚC 1 — sinh bảng chấm điểm (chạy 1 lần):
    python data/v2/tinh_kappa.py tao
  → data/v2/kappa_200_cau.csv gồm 200 câu rút từ dataset (seed 2026), cột:
      text, nhan_chuan, k1, k2  (k1 = người gán 1 điền, k2 = người gán 2 điền)
  2 người gán RIÊNG TỪNG NGƯỜI (không bàn bạc) điền 0–4 vào cột k1 / k2. ~60 phút/người.

BƯỚC 2 — tính kappa (sau khi đủ 200 dòng k1,k2):
    python data/v2/tinh_kappa.py tinh
  → in % trùng khớp + Cohen's kappa + bảng nhầm lẫn 2 người; ghi rõ 1 dòng kết luận
  chép thẳng vào Evidence Pack trang 3. Kappa ≥ 0.7 = nhất quán tốt.

Định nghĩa: Cohen's kappa đo mức đồng thuận HAI NGƯỜI có trừ đi "trùng khớp ngẫu nhiên".
"""
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import csv

SO_CAU = 200
SEED = 2026
FILE_CHAM = "data/v2/kappa_200_cau.csv"
FILE_DATASET = "data/training_v2/combined_dataset.csv"


def tao_bang():
    """Rút 200 câu từ dataset (phân tầng nhẹ: quay vòng theo nhãn để đủ mặt 0–4)."""
    with open(FILE_DATASET, encoding="utf-8") as f:
        dong = list(csv.DictReader(f))
    if len(dong) < SO_CAU:
        raise SystemExit(f"Dataset chỉ có {len(dong)} câu — thiếu {SO_CAU}.")

    import random

    rng = random.Random(SEED)
    rng.shuffle(dong)
    # Chia đều đều: mỗi nhãn lấy gần bằng nhau (dataset 1.658 câu → ~40/nhãn)
    theo_nhan = {}
    for r in dong:
        theo_nhan.setdefault(r["label"], []).append(r)
    boc = []
    while len(boc) < SO_CAU:
        for nhan in sorted(theo_nhan):
            if theo_nhan[nhan] and len(boc) < SO_CAU:
                boc.append(theo_nhan[nhan].pop())
    boc.sort(key=lambda r: int(r["label"]))  # gom theo nhãn cho dễ chấm

    with open(FILE_CHAM, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["text", "nhan_chuan", "k1", "k2"])
        for r in boc:
            w.writerow([r["text"], r["label"], "", ""])
    print(f"[GHI] {FILE_CHAM}: {len(boc)} câu — K1 điền cột k1, K2 điền cột k2 (0–4).")
    print("QUAN TRỌNG: 2 người gán RIÊNG, không nhìn bảng của nhau, không bàn bạc.")


def doc_bang():
    with open(FILE_CHAM, encoding="utf-8") as f:
        doc = list(csv.DictReader(f))
    hop = [r for r in doc if r["k1"].strip() != "" and r["k2"].strip() != ""]
    thieu = len(doc) - len(hop)
    if thieu:
        print(f"[CẢNH BÁO] {thieu} dòng chưa đủ k1/k2 — chỉ tính {len(hop)} dòng đã điền.")
    if not hop:
        raise SystemExit("Chưa có dòng nào đủ 2 người gán.")
    return hop


def tinh(hop):
    N = len(hop)
    giong = sum(1 for r in hop if r["k1"].strip() == r["k2"].strip())
    po = giong / N

    cac_nhan = sorted({r["k1"].strip() for r in hop} | {r["k2"].strip() for r in hop})
    dem_k1 = {n: sum(1 for r in hop if r["k1"].strip() == n) for n in cac_nhan}
    dem_k2 = {n: sum(1 for r in hop if r["k2"].strip() == n) for n in cac_nhan}
    pe = sum(dem_k1[n] * dem_k2[n] for n in cac_nhan) / (N * N)
    kappa = (po - pe) / (1 - pe) if pe < 1 else float("nan")

    print(f"\nSố dòng chấm: {N}")
    print(f"Trùng khớp thô: {giong}/{N} = {po:.1%}")
    print(f"Trùng khớp ngẫu nhiên kỳ vọng: {pe:.1%}")
    print(f"COHEN'S KAPPA = {kappa:.3f}  (≥ 0.7 = nhất quán tốt)")

    # Bảng nhầm lẫn 2 người — tìm ranh giới đang mờ
    print("\nNhầm lẫn giữa 2 người (k1 hàng × k2 cột):")
    print("     " + "  ".join(f"{n:>4}" for n in cac_nhan))
    for n1 in cac_nhan:
        hang = [
            sum(1 for r in hop if r["k1"].strip() == n1 and r["k2"].strip() == n2)
            for n2 in cac_nhan
        ]
        print(f"{n1:>4} " + "  ".join(f"{v:>4}" for v in hang))

    chuan = "ĐẠT — nhất quán tốt, khoe được trên Evidence Pack trang 3" if kappa >= 0.7 else (
        "CHƯA ĐẠT 0.7 — gặp nhau rà lại các cặp k1≠k2 nhiều nhất (thường là ranh giới 1↔2), "
        "cập nhật chuẩn trong NOTES.md rồi chấm thêm 1 đợt nhỏ"
    )
    print(f"\nKẾT LUẬN: {chuan}")
    print(
        f'Chép vào trang 3: "Kappa 2 người gán chéo {N} câu = {kappa:.3f} '
        f'(trùng khớp {po:.0%}) — mức {"tốt (≥0.7)" if kappa >= 0.7 else "trung bình"}"'
    )


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] == "tao":
        tao_bang()
    elif sys.argv[1] == "tinh":
        tinh(doc_bang())
    else:
        raise SystemExit("Cú pháp: python data/v2/tinh_kappa.py [tao|tinh]")
