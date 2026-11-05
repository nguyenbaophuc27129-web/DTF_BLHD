import sys
import io
import os

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
elif hasattr(sys.stdout, 'buffer'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Ensure backend root in sys.path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

import asyncio
from app.services.ai_engine import AIAnalysisEngine
from app.models.schema import EvidenceData

engine = AIAnalysisEngine()
test_cases = [
    ("Hẹn nhau mang tuýp sắt ra bãi đất trống sau trường lúc 5h chiều nay", 4, "Bạo lực vật lý khẩn cấp"),
    ("Mỗi tuần chuyển 200k nếu không tao tung clip nhạy cảm lên mạng", 3, "Tống tiền / Đe dọa danh dự"),
    ("Cả lớp lập nhóm chat riêng tẩy chay cô lập nó không cho ai chơi cùng", 2, "Bạo lực tinh thần / Cô lập"),
    ("Mày bị hâm à bực vcl cãi nhau tí thôi", 1, "Mâu thuẫn nhỏ / Chửi thề phản xạ"),
    ("Mai nộp bài tập Toán giải tích hay hình học thế bạn", 1, "Bình thường / Học tập")
]

async def run_all():
    print("=" * 65)
    print("  KẾT QUẢ KIỂM THỬ MÔ HÌNH THỰC TẾ TRÊN MÁY CHỦ (PHOBERT + RULE)")
    print("=" * 65)

    for i, (text, expected_lvl, desc) in enumerate(test_cases, 1):
        ev = EvidenceData(messages=[text], description="", additional_context="")
        res = await engine.analyze_report(ev)
        lvl_val = int(res.level.value)
        status = "CHÍNH XÁC (MATCH)" if lvl_val == expected_lvl else f"LỆCH ({lvl_val} vs {expected_lvl})"
        print(f"[{i}] Đầu vào: \"{text}\"")
        print(f"    - Kỳ vọng: Cấp {expected_lvl} ({desc})")
        print(f"    - Kết quả AI: Cấp {lvl_val} | Độ tin cậy: {res.confidence*100:.1f}% | Trạng thái: {status}")
        print(f"    - Cụm từ nhận diện: {res.key_phrases}")
        print(f"    - Loại bạo lực: {res.violence_type.value if hasattr(res.violence_type, 'value') else res.violence_type}")
        print(f"    - Đề xuất can thiệp: {res.recommendation[:80]}...")
        print("-" * 65)

asyncio.run(run_all())
