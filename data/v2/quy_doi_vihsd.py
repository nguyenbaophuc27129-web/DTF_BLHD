"""
STEG-SHIELD — D4: Quy đổi nhãn ViHSD (clean/offensive/hate) → nhãn 5 mức 0–4
theo CAM_NANG_MANG_DATA.md Phần 5.1.

Cách chạy (từ thư mục steg-shield/, truyền 1 hoặc nhiều file ViHSD gốc):
    python data/v2/quy_doi_vihsd.py duong_dan/ViHSD_train.csv
    python data/v2/quy_doi_vihsd.py vihsd/ViHSD_train.csv vihsd/ViHSD_validation.csv vihsd/ViHSD_test.csv --max-moi-nhan 500

Định dạng nhận được CẢ HAI biến thể (tự nhận):
    - cột `text,label`         với nhãn chữ  clean/offensive/hate   (định dạng cẩm nang)
    - cột `free_text,label_id` với nhãn số  0/1/2                   (bản HF uitnlp/vihsd:
          0 = CLEAN, 1 = OFFENSIVE, 2 = HATE)

Quy đổi:
    clean     → 0
    offensive → 2   (miệt thị/nói xấu, không đe dọa)
    hate      → 3 nếu khớp TỪ KHÓA ĐE DỌA, còn lại → 2
    (ViHSD hầu như KHÔNG có nhãn 4 — bạo lực thể xác phải đến từ seed + nhóm DATA + Zalo)

--max-moi-nhan N (TÙY CHỌN nhưng KHUYÊN DÙNG = 500): giới hạn N câu mỗi nhãn MỚI sau quy đổi
    (seed 2026). KHÔNG giảm mẫu → 33.400 câu ViHSD sẽ nhấn chìm ~100 câu nhãn 4 của dự án
    (nhãn 4 chiếm 0,3% → model gần như không bao giờ đoán 4). Cẩm nang: tổng 1.500–2.500
    câu, cân bằng 100–500 câu/nhãn. File soát tay vihsd_hate_soat.csv vẫn chứa TOÀN BỘ
    dòng hate được gán 3 TRƯỚC khi giảm mẫu — không bỏ sót dòng nào cần đọc tay.

Xuất:
    data/v2/vihsd_converted.csv   — toàn bộ dòng đã quy đổi (text,label)
    data/v2/vihsd_hate_soat.csv   — CHỈ các dòng hate được gán 3, kèm từ khóa trúng
                                    → người giữ chuẩn nhãn ĐỌC TAY chốt: đúng 3 hay hạ về 2

Nguồn dữ liệu: ViHSD — Luu, S.T., Nguyen, K.V., Nguyen, N.L-T. (2021), "A Large-Scale
Dataset for Hate Speech Detection on Vietnamese Social Media Texts", Springer LNCS.
Chỉ dùng cho mục đích nghiên cứu.
"""
import argparse
import os
import sys

# Windows console mặc định cp1252 — ép UTF-8 để in tiếng Việt không lỗi
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import pandas as pd

SEED = 2026   # khớp với build_training_set.py — KHÔNG đổi

# Từ khóa đe dọa (cẩm nang 5.1.3 + bổ sung rõ ràng) — phương pháp được ghi ở NOTES.md
TU_KHOA_DE_DOA = [
    "dám", "chờ mày", "tung", "xóa sổ", "báo thù", "tìm nhau", "chém",
    "tống tiền", "đập chết", "giết mày", "đánh mày", "đấm mày", "gặp tao",
    "ra sân", "cổng trường", "hẹn nhau",
]

# Chuẩn hóa nhãn gốc về clean/offensive/hate — nhận cả chữ lẫn số (bản HF)
NHAN_CHU = {"clean": "clean", "offensive": "offensive", "hate": "hate",
            "0": "clean", "1": "offensive", "2": "hate"}

BANG_QUY_DOI = {"clean": 0, "offensive": 2}


def tu_khoa_trung(text: str):
    t = str(text).lower()
    return [kw for kw in TU_KHOA_DE_DOA if kw in t]


def quy_doi_file(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, encoding="utf-8")
    df.columns = [c.strip().lower() for c in df.columns]
    if {"free_text", "label_id"}.issubset(df.columns):
        df = df.rename(columns={"free_text": "text", "label_id": "label"})
    if "text" not in df.columns or "label" not in df.columns:
        raise SystemExit(f"{path}: phải có 2 cột text,label hoặc free_text,label_id "
                         f"(thấy: {list(df.columns)})")
    df = df[["text", "label"]].copy()
    df["label_goc"] = df["label"].astype(str).str.strip().str.lower().map(NHAN_CHU)
    if df["label_goc"].isna().any():
        bi_lai = df.loc[df["label_goc"].isna(), "label"].unique()[:5]
        raise SystemExit(f"{path}: nhãn lạ {list(bi_lai)} — ViHSD chỉ có "
                         f"clean/offensive/hate (hoặc 0/1/2)")
    df["text"] = df["text"].astype(str)

    ket_qua = []
    for _, r in df.iterrows():
        goc = r["label_goc"]
        if goc in BANG_QUY_DOI:
            nhan = BANG_QUY_DOI[goc]
            tu = []
        else:  # hate
            tu = tu_khoa_trung(r["text"])
            nhan = 3 if tu else 2
        ket_qua.append({"text": r["text"], "label": nhan, "label_goc": goc,
                        "tu_khoa": "|".join(tu)})

    return pd.DataFrame(ket_qua)


def giam_mau(df: pd.DataFrame, max_moi_nhan: int) -> pd.DataFrame:
    """Giữ tối đa max_moi_nhan câu mỗi nhãn MỚI (seed 2026) — chống 1 nguồn nhấn chìm lớp hiếm."""
    if not max_moi_nhan:
        return df
    phan = []
    for nhan, nhom in df.groupby("label"):
        if len(nhom) > max_moi_nhan:
            truoc = len(nhom)
            nhom = nhom.sample(n=max_moi_nhan, random_state=SEED)
            print(f"[GIẢM MẪU] nhãn {nhan}: giữ {max_moi_nhan}/{truoc} câu (seed {SEED})")
        phan.append(nhom)
    return pd.concat(phan, ignore_index=True)


def main():
    bo_phan_tach = argparse.ArgumentParser(description="Quy đổi nhãn ViHSD → 0–4")
    bo_phan_tach.add_argument("files", nargs="+", help="file CSV ViHSD gốc")
    bo_phan_tach.add_argument("--max-moi-nhan", type=int, default=0,
                              help="giới hạn N câu mỗi nhãn sau quy đổi (vd 500; 0 = giữ hết)")
    tham = bo_phan_tach.parse_args()

    bang = [quy_doi_file(f) for f in tham.files]
    df = pd.concat(bang, ignore_index=True)
    print(f"\n[QUY ĐỔI] {len(df)} dòng từ {len(tham.files)} file")

    hate_3 = df[df["label"] == 3].copy()

    df = giam_mau(df, tham.max_moi_nhan)

    print("\n=== THỐNG KÊ QUY ĐỔI (label_goc → nhãn mới, sau giảm mẫu) ===")
    print(df.groupby(["label_goc", "label"]).size())

    os.makedirs("data/v2", exist_ok=True)
    df[["text", "label"]].to_csv("data/v2/vihsd_converted.csv", index=False, encoding="utf-8")
    hate_3[["text", "label", "tu_khoa"]].to_csv(
        "data/v2/vihsd_hate_soat.csv", index=False, encoding="utf-8"
    )
    print(f"\n[GHI] data/v2/vihsd_converted.csv ({len(df)} câu)")
    print(f"[GHI] data/v2/vihsd_hate_soat.csv ({len(hate_3)} dòng gán 3 — soát tay, "
          f"file này CHƯA giảm mẫu)")
    print("LƯU Ý: dòng nào đọc tay thấy CHỈ là ngôn từ (không đe dọa) → sửa 3→2 "
          "trong vihsd_converted.csv rồi chạy lại build_training_set.py.")


if __name__ == "__main__":
    main()
