"""
STEG-SHIELD — Sinh ảnh cover PNG 1200×900 (trông như tài liệu học tập).

Chạy (từ backend/):
    python scripts/generate_covers.py

Ảnh cover phải:
  - PNG (lossless) — JPEG phá hủy bit LSB
  - Đục hoàn toàn (alpha 255) — tránh color profile làm hỏng LSB
  - Nhiễu màu tự nhiên → LSB trông như nhiễu ảnh thường
"""
import os
import random

from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1200, 900
OUT_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "frontend", "public", "covers",
)

FONTS = [
    r"C:\Windows\Fonts\arial.ttf",
    r"C:\Windows\Fonts\times.ttf",
    r"C:\Windows\Fonts\calibri.ttf",
    r"C:\Windows\Fonts\segoeui.ttf",
]


def load_font(size):
    for path in FONTS:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def noise_texture(img: Image.Image, strength: int = 4, density: float = 0.12):
    """Nhiễu nhẹ rải rác (~12% pixel) — PNG vẫn nén được, file nhẹ."""
    px = img.load()
    rng = random.Random(2026)
    for y in range(img.height):
        for x in range(img.width):
            if rng.random() > density:
                continue
            r, g, b = px[x, y][:3]
            px[x, y] = (
                max(0, min(255, r + rng.randint(-strength, strength))),
                max(0, min(255, g + rng.randint(-strength, strength))),
                max(0, min(255, b + rng.randint(-strength, strength))),
            )


def draw_notebook(title: str, subtitle: str, lines, accent=(30, 64, 175)):
    img = Image.new("RGB", (WIDTH, HEIGHT), (252, 250, 240))
    draw = ImageDraw.Draw(img)

    # Bìa sổ: viền trái
    draw.rectangle([0, 0, 26, HEIGHT], fill=accent)
    draw.rectangle([26, 0, 30, HEIGHT], fill=(255, 255, 255))

    f_title = load_font(40)
    f_sub = load_font(22)
    f_body = load_font(24)

    draw.text((70, 50), title, fill=(30, 30, 30), font=f_title)
    draw.text((70, 110), subtitle, fill=(110, 110, 110), font=f_sub)

    # Đường kẻ ngang như vở
    y = 180
    while y < HEIGHT - 40:
        draw.line([(60, y), (WIDTH - 50, y)], fill=(210, 215, 230), width=1)
        if lines and y > 220 and (y - 220) // 55 < len(lines):
            draw.text((80, y - 40), lines[(y - 220) // 55], fill=(45, 45, 55), font=f_body)
        y += 55

    # Góc phải: "điểm" như bảng điểm
    draw.rectangle([WIDTH - 320, HEIGHT - 200, WIDTH - 60, HEIGHT - 60],
                   outline=(200, 200, 200), width=2)
    draw.text((WIDTH - 300, HEIGHT - 180), "STEG-SHIELD", fill=(190, 195, 210),
              font=load_font(20))

    return img


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    covers = {
        "cover-baitap.png": draw_notebook(
            "BÀI TẬP VẬT LÝ 11", "Chương 2: Động học chất điểm — BT trắc nghiệm",
            [
                "Bài 1: Một vật chuyển động thẳng đều với v = 12 m/s.",
                "Bài 2: Xe rơi tự do từ độ cao h = 45 m. Lấy g = 10 m/s².",
                "Bài 3: Vẽ đồ thị quãng đường – thời gian của chuyển động.",
                "Bài 4: Tính gia tốc trung bình trong 5 giây đầu.",
                "Bài 5: Một hòn đá ném ngang từ độ cao 20 m với v0 = 5 m/s.",
                "Họp nhóm ôn tập: Chủ nhật 7h, thư viện quận.",
            ],
            accent=(21, 94, 239),
        ),
        "cover-tkb.png": draw_notebook(
            "THỜI KHÓA BIỂU LỚP 11A4", "Học kỳ I — Năm học 2026–2027",
            [
                "Thứ 2: Toán – Văn – Anh – Lý – Sinh",
                "Thứ 3: Sử – Địa – Toán – GDCD – TD",
                "Thứ 4: Văn – Hoá – Anh – Tin – Hoạt động ngoài giờ",
                "Thứ 5: Toán – Lý – Hoá – Văn – Anh",
                "Thứ 6: Sinh – Sử – Toán – CN – SHL",
                "Sinh hoạt lớp: Thứ 7 tiết 1 — GVCN chủ trì.",
            ],
            accent=(5, 150, 105),
        ),
        "cover-ghichu.png": draw_notebook(
            "GHI CHÚ ÔN TẬP", "Tổng hợp kiến thức giữa kỳ — 11A4",
            [
                "• Định luật II Newton: F = m·a (áp dụng bài 2, 5).",
                "• Công: A = F·s·cos(alpha) — chú ý dấu cos.",
                "• Công suất: P = A/t = F·v.",
                "• Năng lượng: động Ec = ½mv², thế Ep = mgh.",
                "• Bài tập khó: 3a, 3b SGK tr.58 — hỏi lại cô Châu.",
                "Lịch kiểm tra: Toán thứ 5, Lý thứ 6 tuần sau.",
            ],
            accent=(217, 119, 6),
        ),
    }
    for name, img in covers.items():
        noise_texture(img)
        path = os.path.join(OUT_DIR, name)
        img.save(path, "PNG", optimize=True)
        print(f"[OK] {name} ({os.path.getsize(path) // 1024}KB, {WIDTH}x{HEIGHT}, RGB)")


if __name__ == "__main__":
    main()
