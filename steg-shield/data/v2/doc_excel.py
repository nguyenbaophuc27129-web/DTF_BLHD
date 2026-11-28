"""
STEG-SHIELD — Chuyển Excel nhóm DATA gửi (thư mục BLHĐ/data/) thành CSV chuẩn
để build_training_set.py đọc được (cột text,label thường).

Cách chạy (từ thư mục steg-shield/):
    python data/v2/doc_excel.py <thu_muc_chua_excel>

Mặc định tìm ở ../data (tức BLHĐ/data/). File Excel nguồn KHÔNG bị sửa —
script chỉ ĐỌC và xuất CSV vào data/v2/.

Nguồn được chuyển:
    dataset_300_cau_chui_viet_tat_cuc_ngan.xlsx → cau_ngan_viet_tat.csv (300 câu, nhãn 1–4)
    text.xlsx                                   → cau_hoc_sinh_40.csv   (40 câu, đủ nhãn 0–4)

KHÔNG chuyển:
    tu_viet_tat_va_cau_chui_cuc_ngan.xlsx — sheet 70 câu là TẬP CON của file 300 (dedupe sẽ loại)
    tong_hop_du_lieu_3_file_4_cot.xlsx   — bảng tra nghĩa 4 cột, MỘT câu gán NHIỀU nhãn
                                           → không phải dữ liệu huấn luyện 1-nhãn-1-câu.
                                           Dùng để đối chiếu chuẩn nhãn (K2 đọc tay).
"""
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import pandas as pd

# (file_excel, sheet, cột_text, cột_label, file_csv_xuất)
DANH_SACH = [
    ("dataset_300_cau_chui_viet_tat_cuc_ngan.xlsx", "data_300_dong_cuc_ngan", "Text", "label", "cau_ngan_viet_tat.csv"),
    ("text.xlsx", "Sheet1", "Text", "Label", "cau_hoc_sinh_40.csv"),
]


def main():
    thu_muc_nguon = sys.argv[1] if len(sys.argv) > 1 else os.path.join("..", "data")
    for ten_file, sheet, cot_text, cot_label, ten_xuat in DANH_SACH:
        duong_dan = os.path.join(thu_muc_nguon, ten_file)
        if not os.path.exists(duong_dan):
            print(f"[CẢNH BÁO] Không thấy {duong_dan} — bỏ qua")
            continue
        df = pd.read_excel(duong_dan, sheet_name=sheet)
        xuat = df[[cot_text, cot_label]].copy()
        xuat.columns = ["text", "label"]
        xuat["text"] = xuat["text"].astype(str).str.strip()
        xuat["label"] = xuat["label"].astype(int)
        xuat = xuat.drop_duplicates(subset=["text"]).reset_index(drop=True)
        duong_xuat = os.path.join(os.path.dirname(__file__), ten_xuat)
        xuat.to_csv(duong_xuat, index=False, encoding="utf-8")
        print(f"[XUẤT] {duong_xuat}: {len(xuat)} câu")
        print(xuat["label"].value_counts().sort_index().to_string())


if __name__ == "__main__":
    main()
