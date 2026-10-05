"""
STEG-SHIELD — Tổng hợp dataset fine-tune PhoBERT (5 lớp: 0=normal, 1..4=cấp độ)

Nguồn gộp lại:
  1. Synthetic từ templates (generate_training_data.py)   ~2.000 dòng
  2. UIT-ViHSD (tùy chọn, tải thủ công về data/external/vihsd/)
     — heuristic: clean→0; hateful/offensive→2, nếu trúng từ khóa L3→3
     (ghi rõ heuristic này trong MODEL_CARD)
  3. data/violence_template.csv (85 dòng thực địa)
  4. data/manual_examples.csv (tự viết giọng Zalo học đường — GIÁ TRỊ NHẤT)

Chạy (từ backend/):
    python scripts/prepare_dataset.py

Kết quả: ../data/training/combined_dataset.csv + train/val/test (80/10/10,
shuffle có seed, mỗi lớp cố gắng ≥800 dòng).
"""
import os
import sys

import pandas as pd

BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(BACKEND_DIR)
DATA_DIR = os.path.join(ROOT, "data")
OUT_DIR = os.path.join(DATA_DIR, "training")

# Từ khóa L3 dùng heuristic tách hateful → L2/L3 (đồng bộ ai_engine.py)
L3_KEYWORDS = [
    "đe dọa", "dọa nạt", "quay phim", "chụp hình", "blackmail", "tống tiền",
    "bêu rếu", "lộ clip", "nhục mạ", "xúc phạm", "vũ khục", "danh dự",
    "nhân phẩm", "giết", "chết", "tử", "dao", "súng", "hung khí",
    "mất dạy", "khốn", "ngu", "đần", "đồ chó", "chết đi",
]

MAX_PER_CLASS = 1000
SEED = 2026


def load_csv(path: str, text_col="text", label_col="label") -> pd.DataFrame:
    df = pd.read_csv(path)
    df = df.rename(columns={text_col: "text", label_col: "label"})
    df["text"] = df["text"].astype(str).str.strip()
    df["label"] = pd.to_numeric(df["label"], errors="coerce").astype("Int64")
    df = df.dropna(subset=["text", "label"])
    df = df[df["text"].str.len() > 3]
    df["label"] = df["label"].astype(int)
    return df[["text", "label"]]


def load_vihsd(path: str) -> pd.DataFrame:
    """UIT-ViHSD: nhãn chữ clean/hateful/offensive → heuristic sang 0/2/3."""
    df = pd.read_csv(path)
    df = df.rename(columns={"text": "text", "label": "vlabel"})
    df["text"] = df["text"].astype(str).str.strip()

    def map_label(row):
        vl = str(row["vlabel"]).lower()
        if vl == "clean":
            return 0
        text = row["text"].lower()
        if any(kw in text for kw in L3_KEYWORDS):
            return 3  # hateful + tín hiệu đe dọa/nhục mạ nặng → L3
        return 2  # hateful/offensive còn lại → L2 (ngôn từ độc hại có hệ thống)

    df["label"] = df.apply(map_label, axis=1)
    return df[["text", "label"]]


def cap_per_class(df: pd.DataFrame, cap: int) -> pd.DataFrame:
    samples = [
        g.sample(n=min(len(g), cap), random_state=SEED)
        for _, g in df.groupby("label")
    ]
    return pd.concat(samples).reset_index(drop=True)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    parts = []

    # 1. Synthetic
    for name in ("violence_large.csv", "violence_basic.csv"):
        p = os.path.join(BACKEND_DIR, "data", name)
        if os.path.exists(p):
            parts.append(("synthetic", load_csv(p)))
            break

    # 2. UIT-ViHSD (nếu đã tải)
    vihsd = os.path.join(DATA_DIR, "external", "vihsd", "train.csv")
    if os.path.exists(vihsd):
        parts.append(("uit-vihsd", load_vihsd(vihsd)))
    else:
        print(f"[!] Không thấy UIT-ViHSD tại {vihsd} — bỏ qua (xem docs/MODEL_CARD.md)")

    # 3. Template thực địa
    p = os.path.join(DATA_DIR, "violence_template.csv")
    if os.path.exists(p):
        parts.append(("template", load_csv(p)))

    # 4. Tự viết (giọng học đường thật)
    p = os.path.join(DATA_DIR, "manual_examples.csv")
    if os.path.exists(p):
        parts.append(("manual", load_csv(p)))
    else:
        print(f"[!] Chưa có {p} — NÊN viết thêm 100–200 ví dụ giọng Zalo học đường!")

    # 5. Feedback giáo viên (xuất bằng scripts/export_feedback.py)
    p = os.path.join(OUT_DIR, "feedback_dataset.csv")
    if os.path.exists(p):
        fb = load_csv(p)
        if len(fb):
            parts.append(("feedback", fb))
            print(f"  + feedback giáo viên: {len(fb)} dòng")

    if not parts:
        print("Không có nguồn dữ liệu nào. Chạy generate_training_data.py trước.")
        sys.exit(1)

    for name, df in parts:
        print(f"  + {name}: {len(df)} dòng")

    combined = pd.concat([df for _, df in parts], ignore_index=True)
    combined = combined.drop_duplicates(subset=["text"]).sample(
        frac=1.0, random_state=SEED
    ).reset_index(drop=True)
    combined = cap_per_class(combined, MAX_PER_CLASS)

    # Split 80/10/10 theo từng lớp (stratified)
    train_f, val_f, test_f = [], [], []
    for label, g in combined.groupby("label"):
        g = g.sample(frac=1.0, random_state=SEED)
        n = len(g)
        n_train = int(n * 0.8)
        n_val = int(n * 0.1)
        train_f.append(g.iloc[:n_train])
        val_f.append(g.iloc[n_train:n_train + n_val])
        test_f.append(g.iloc[n_train + n_val:])

    train, val, test = (pd.concat(x).sample(frac=1.0, random_state=SEED).reset_index(drop=True)
                        for x in (train_f, val_f, test_f))

    combined.to_csv(os.path.join(OUT_DIR, "combined_dataset.csv"), index=False)
    train.to_csv(os.path.join(OUT_DIR, "train.csv"), index=False)
    val.to_csv(os.path.join(OUT_DIR, "val.csv"), index=False)
    test.to_csv(os.path.join(OUT_DIR, "test.csv"), index=False)

    print(f"\n✅ Tổng: {len(combined)} dòng → {OUT_DIR}")
    print(f"   train={len(train)}  val={len(val)}  test={len(test)}")
    print("\nPhân bố lớp (combined):")
    print(combined["label"].value_counts().sort_index().to_string())


if __name__ == "__main__":
    main()
