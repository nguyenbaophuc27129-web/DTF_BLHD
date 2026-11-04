"""
STEG-SHIELD — D3: Gộp + làm sạch + tách 80/10/10 phân tầng (CAM_NANG_MANG_DATA.md Phần 4)

Cách chạy (từ thư mục steg-shield/):
    python data/v2/build_training_set.py
    python data/v2/build_training_set.py data/v2/vihsd_converted.csv data/v2/zalo_labeled.csv

Yêu cầu file nguồn (kể cả tham số dòng lệnh) có đúng 2 cột: text,label
Nguồn không tồn tại → bỏ qua với cảnh báo (script vẫn chạy được khi nhóm chưa nộp đủ).

Xuất:
    data/training_v2/combined_dataset.csv  (cột: text,label,nguon,tap)
    data/v2/NOTES.md                        (bằng chứng quy trình — tự điền thống kê)
"""
import os
import re
import sys
from datetime import datetime

# Windows console mặc định cp1252 — ép UTF-8 để in tiếng Việt không lỗi
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import pandas as pd

SEED = 2026   # hạt giống cố định — KHÔNG đổi (giám khảo kiểm tra được)

# Bảng chữ Việt ĐỦ 2 kiểu in hoa/thường — sinh lớp ký tự TỰ ĐỘNG để không thể thiếu chữ nào
# (BÀI HỌC 01/11: regex viết tay 2 lần đều thiếu chữ — lần 1 thiếu cả bảng in hoa,
#  lần 2 làm rơi 'à' → vứt oan hàng trăm câu sạch. Sinh tự động + self-test bên dưới.)
import string as _string

_VI_HOA = ("AÁÀẠẢÃĂẮẰẶẲẴÂẤẦẬẨẪEÉÈẸẺẼÊẾỀỆỂỄIÍÌỊỈĨ"
           "OÓÒỌỎÕÔỐỒỘỔỖƠỚỜỢỞỠUÚÙỤỦŨƯỨỪỰỬỮYÝỲỴỶỸĐ")
_VI_THUONG = ("aáàạảãăắằặẳẵâấầậẩẫeéèẹẻẽêếềệểễiíìịỉĩ"
              "oóòọỏõôốồộổỗơớờợởỡuúùụủũưứừựửữyýỳỵỷỹđ")
assert len(_VI_HOA) == len(_VI_THUONG) == 73, f"bảng chữ lệch: {len(_VI_HOA)}/{len(_VI_THUONG)}"
_KHONG_DAU = (_string.ascii_letters + _string.digits + _string.whitespace
              + ".,!?:;\"'()%+-/@#&*_=<>[]{}~^$|\\"
              + "“”‘’…–—")   # dấu nháy cong + ba chấm + gạch ngang — dấu câu chuẩn TV web

LA_KY_TU = re.compile("[^" + re.escape(_VI_HOA + _VI_THUONG + _KHONG_DAU) + "]")

# SELF-TEST: câu chứa ĐỦ mọi chữ Việt (2 kiểu) phải được coi là SẠCH — nếu không, DỪNG NGAY
_cau_thu = _VI_HOA + "\n" + _VI_THUONG
assert LA_KY_TU.search(_cau_thu) is None, "LỖI bảng chữ Việt: thiếu ký tự trong LA_KY_TU!"

# Ký tự vô hình hay dính từ copy web — dọn trước khi lọc (không phải "ký tự lạ")
KY_TU_AN = re.compile(r"[\u200b\u200c\u200d\ufeff\ufe0f]")

NGUON_MAC_DINH = [
    "data/v2/seed_realistic.csv",
    "data/v2/seed_genz_morong.csv",
    "data/v2/cau_ngan_viet_tat.csv",
    "data/v2/cau_hoc_sinh_40.csv",
    "data/manual_examples.csv",
]

GHI_CHU_NGUON = {
    "seed_realistic.csv": "seed tự viết (D2)",
    "seed_genz_morong.csv": "seed mở rộng văn phong Gen Z (AI soạn, nhóm DATA duyệt)",
    "cau_ngan_viet_tat.csv": "viết tắt/câu cực ngắn học sinh (300, từ Excel nhóm DATA)",
    "cau_hoc_sinh_40.csv": "câu học sinh đủ 5 nhãn (40, từ Excel nhóm DATA)",
    "manual_examples.csv": "mẫu gán tay khác",
    "vihsd_converted.csv": "ViHSD quy đổi (D4)",
    "zalo_labeled.csv": "Zalo gán tay + ẩn danh hóa (D4)",
}


def ten_nguon(path: str) -> str:
    ten = os.path.basename(path)
    return GHI_CHU_NGUON.get(ten, ten)


def doc_nguon(danh_sach_file):
    bang = []
    for f in danh_sach_file:
        if not os.path.exists(f):
            print(f"[CẢNH BÁO] Bỏ qua (chưa có file): {f}")
            continue
        df = pd.read_csv(f, encoding="utf-8")
        df["text"] = df["text"].astype(str)
        df["label"] = df["label"].astype(int)
        df["nguon"] = ten_nguon(f)
        print(f"[ĐỌC] {f}: {len(df)} câu")
        bang.append(df)
    if not bang:
        raise SystemExit(
            "KHÔNG có nguồn nào để gộp. Hãy tạo data/v2/seed_realistic.csv "
            "(theo CAM_NANG_MANG_DATA.md Phần 3) rồi chạy lại."
        )
    return pd.concat(bang, ignore_index=True)


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """4 bước sạch: (0) NFC — hợp nhất tiếng Việt viết dấu tách (NFD: 'độ'→'độ'),
    (1) xóa dòng ký tự lạ, (2) cột tạm chuẩn hóa để SO SÁNH, (3) xóa trùng."""
    truoc = len(df)

    # 0. NFC — không được bỏ: ViHSD có nhiều dòng Unicode tách dấu, lọc ký tự sẽ vứt nhầm
    import unicodedata
    df["text"] = (
        df["text"]
        .apply(lambda t: unicodedata.normalize("NFC", t))
        .str.replace(KY_TU_AN, "", regex=True)
        .str.replace("\u00a0", " ", regex=False)
    )

    # 1. Giữ dòng SẠCH (LA_KY_TU.search trả None) — xóa dòng có ký tự lạ (CJK, emoji...)
    mask_la_sach = df["text"].apply(lambda t: LA_KY_TU.search(t) is None)
    bi_loai = df.loc[~mask_la_sach, ["text", "nguon"]].head(10)
    df = df[mask_la_sach].copy()
    if len(bi_loai):
        print(f"[SẠCH 1] Loại {truoc - len(df)} câu có ký tự lạ. Ví dụ:")
        for _, r in bi_loai.iterrows():
            print(f"   - {r['text'][:70]!r} (nguồn: {r['nguon']})")

    # 2. Cột tạm chỉ để so trùng — giữ nguyên câu gốc (model cần văn phong thật)
    df["cot_tam"] = (
        df["text"].str.lower().str.replace(r"\s+", " ", regex=True).str.strip()
    )

    # 3. Xóa trùng
    so_dong_truoc_dup = len(df)
    df = df.drop_duplicates(subset="cot_tam").copy()
    df = df.drop(columns="cot_tam")
    print(f"[SẠCH 2-3] Loại {so_dong_truoc_dup - len(df)} câu trùng (không phân biệt hoa/thường/thừa space)")
    return df.reset_index(drop=True)


def tach_80_10_10(df: pd.DataFrame):
    from sklearn.model_selection import train_test_split

    # Tách lần 1: 80% train, 20% còn lại
    train, con_lai = train_test_split(
        df, test_size=0.2, stratify=df["label"], random_state=SEED
    )
    # Tách lần 2: 20% còn lại chia đôi → 10% val + 10% test
    val, test = train_test_split(
        con_lai, test_size=0.5, stratify=con_lai["label"], random_state=SEED
    )
    return train, val, test


def thong_ke(tat_ca: pd.DataFrame) -> pd.DataFrame:
    bang = tat_ca.groupby(["tap", "label"]).size().unstack(fill_value=0)
    print("\n=== THỐNG KÊ 5 NHÃN × 3 TAP ===")
    print(bang)
    print("TỔNG:", len(tat_ca))
    thieu = []
    for tap in ("train", "val", "test"):
        for nhan in range(5):
            if bang.loc[tap].get(nhan, 0) == 0:
                thieu.append(f"{tap}/nhãn {nhan}")
    if thieu:
        print(f"[CẢNH BÁO] Nhãn tròn 0 ở: {', '.join(thieu)} — bổ sung dữ liệu nguồn!")
    return bang


def ghi_notes(df_sach: pd.DataFrame, bang: pd.DataFrame, tong: int):
    dem_nguon = df_sach.groupby("nguon").size()
    ds_nguon = "\n".join(f"| {k} | {v} |" for k, v in dem_nguon.items())
    noi_dung = f"""# NOTES — bằng chứng quy trình build dataset v2

- Chạy lần cuối: {datetime.now().isoformat(timespec="seconds")}
- Script: `data/v2/build_training_set.py` · Seed ngẫu nhiên: **{SEED}** · Tách: stratified 80/10/10
- Làm sạch: NFC hợp nhất dấu tách (NFD) → regex loại ký tự ngoài bảng chữ Việt
  (bắt lỗi CJK 曝 + emoji) → chuẩn hóa để so trùng → dedupe
- Tổng sau sạch: **{tong} câu**

## Số câu sau sạch theo nguồn

| Nguồn | Số câu |
|---|---|
{ds_nguon}

## Bảng 5 nhãn × 3 tap

```
{bang.to_string()}
```

## Chuẩn nhãn chốt bởi K2 (01/11/2026)
- **Ranh giới nhãn 1 ↔ 2 theo HƯỚNG NGƯỜI, không theo từ vulgar:**
  - Nhãn 1 = cáu gắt / chửi thề PHẢN XẠ, không nhắm vào một ai ("cl j z", "vcl m", "bực vcl").
  - Nhãn 2 = xúc phạm / tẩy chay / nói xấu NHẮM VÀO MỘT NGƯỜI ("óc chó vcl", "con hãm l",
    "kick mẹ nó ra gr").
  - Câu vulgar viết tắt phản xạ GIỮ nhãn 1 (quyết định K2, thay cho quy tắc
    "có chửi → 2" cũ của cẩm nang). ViHSD offensive khi quy đổi vẫn → 2 —
    nguồn đó là bình luận mạng nhắm người, tương thích với ranh giới mới này.
- **Nhãn 3 = đe dọa/tống tiền/doạ tiết lộ** ("t tung clip m", "chuyển 300k dcm m");
  **nhãn 4 = đe dọa/hành động thể xác** ("ra sân sau liền dcm", "t đấm vỡ mồm m").

## Phương pháp quy đổi ViHSD (D4)
- clean → 0 · offensive → 2 · hate → đọc tay phần lọc từ khóa đe dọa
  ("dám", "chờ mày", "tung", "xóa sổ", "báo thù", "tìm nhau", "chém", "tống tiền"...)
  → thật sự đe dọa/tống tiền/doạ tiết lộ/hẹn gặp = 3, còn lại = 2.
- ViHSD hầu như KHÔNG có nhãn 4 (bộ dữ liệu "đáng ghét trên mạng", không phải bạo lực thể xác)
  — nhãn 4 đến từ seed tự viết + nhóm DATA (Excel 300 câu) + Zalo gán tay.
"""
    with open("data/v2/NOTES.md", "w", encoding="utf-8") as f:
        f.write(noi_dung)
    print("[GHI] data/v2/NOTES.md (bằng chứng quy trình)")


def main():
    nguon = NGUON_MAC_DINH + sys.argv[1:]
    df = doc_nguon(nguon)
    df = lam_sach(df)

    train, val, test = tach_80_10_10(df)
    tat_ca = pd.concat(
        [train.assign(tap="train"), val.assign(tap="val"), test.assign(tap="test")]
    )

    os.makedirs("data/training_v2", exist_ok=True)
    out = "data/training_v2/combined_dataset.csv"
    tat_ca.to_csv(out, index=False, encoding="utf-8")
    print(f"\n[GHI] {out}")

    bang = thong_ke(tat_ca)
    ghi_notes(df, bang, len(tat_ca))


if __name__ == "__main__":
    main()
