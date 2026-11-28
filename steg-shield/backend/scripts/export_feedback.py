"""
STEG-SHIELD — Xuất feedback giáo viên thành CSV retrain (4.1)

Chạy (từ backend/, cần .env có SUPABASE_URL/KEY):
    python scripts/export_feedback.py

Nhãn quy ước:
  - is_correct=True  → nhãn = cấp độ AI đã chốt trên báo cáo
  - is_correct=False → nhãn = suggested_level của giáo viên (sự thật mặt đất)

Kết quả: ../data/training/feedback_dataset.csv (text,label)
→ được prepare_dataset.py tự nhận làm nguồn thứ 5 lần chạy sau.
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import db_service  # noqa: E402

BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(BACKEND_DIR)
OUT = os.path.join(ROOT, "data", "training", "feedback_dataset.csv")


def main():
    rows = db_service.list_feedback_for_export()
    usable = []
    skipped_no_text = 0
    for r in rows:
        text = (r.get("sample_text") or "").strip()
        if len(text) <= 3:
            skipped_no_text += 1
            continue
        ai_level = int(((r.get("reports") or {}).get("level")) or 0)
        label = ai_level if r["is_correct"] else int(r.get("suggested_level") or 0)
        if not 0 <= label <= 4:
            continue
        usable.append((text, label))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["text", "label"])
        w.writerows(usable)

    print(f"Feedback tổng: {len(rows)}")
    print(f"  - bỏ qua (không có sample_text): {skipped_no_text}")
    print(f"  - ghi ra CSV: {len(usable)} dòng")
    print(f"File: {os.path.relpath(OUT, ROOT)}")
    print("→ Chạy lại prepare_dataset.py để gộp vào dataset huấn luyện.")


if __name__ == "__main__":
    main()
