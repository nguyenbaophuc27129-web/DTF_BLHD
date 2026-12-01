# -*- coding: utf-8 -*-
"""
Sinh bộ PowerPoint trình bày STEG-SHIELD 2.0 (16:9, navy-cam-white).
Mọi số KHỚP 02_SO_CHUAN_DUY_NHAT.md — sửa số phải sửa cả 2 nơi.

Chạy:  python slide/tao_ppt.py    (từ thư mục gốc repo DFL_TOP30)
Xuất:  slide/BO_TRINH_BAY_STEGSHIELD.pptx
"""
import os
import sys

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Inches, Pt

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

NAVY = RGBColor(0x0B, 0x4F, 0x8A)
NAVY_DAM = RGBColor(0x08, 0x33, 0x5C)
CAM = RGBColor(0xF9, 0x73, 0x16)
TRANG = RGBColor(0xFF, 0xFF, 0xFF)
XAM = RGBColor(0x44, 0x44, 0x44)
XAM_NHAT = RGBColor(0xE8, 0xEE, 0xF5)
XANH_LA = RGBColor(0x16, 0xA3, 0x4A)

FONT = "Segoe UI"
SW, SH = Inches(13.333), Inches(7.5)
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
XUAT = os.path.join(GOC, "slide", "BO_TRINH_BAY_STEGSHIELD.pptx")

prs = Presentation()
prs.slide_width, prs.slide_height = SW, SH
BLANK = prs.slide_layouts[6]


def slide_moi():
    return prs.slides.add_slide(BLANK)


def hinh_cn(s, left, top, w, h, mau):
    shp = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, w, h)
    shp.fill.solid()
    shp.fill.fore_color.rgb = mau
    shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def tieu_de(s, chu, phu=None):
    hinh_cn(s, 0, 0, SW, Inches(1.12), NAVY)
    hinh_cn(s, 0, Inches(1.12), SW, Inches(0.07), CAM)
    tb = s.shapes.add_textbox(Inches(0.5), Inches(0.14), SW - Inches(1.0), Inches(0.62))
    p = tb.text_frame.paragraphs[0]
    r = p.add_run(); r.text = chu
    r.font.name, r.font.size, r.font.bold, r.font.color.rgb = FONT, Pt(28), True, TRANG
    if phu:
        tb2 = s.shapes.add_textbox(Inches(0.5), Inches(0.70), SW - Inches(1.0), Inches(0.38))
        r2 = tb2.text_frame.paragraphs[0].add_run(); r2.text = phu
        r2.font.name, r2.font.size, r2.font.color.rgb = FONT, Pt(13), XAM_NHAT


def gach(s, items, left=Inches(0.6), top=Inches(1.5), w=Inches(12.1), h=Inches(5.6),
         size=16, khoang_cach=None):
    tb = s.shapes.add_textbox(left, top, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    first = True
    for item in items:
        if len(item) == 4:
            chu, dam, mau, kich = item
            cap = 0
        else:
            chu, cap, dam, mau, kich = item
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        if khoang_cach:
            p.space_after = Pt(khoang_cach)
        p.level = cap
        prefix = ("• " if cap == 0 else "– ") if not dam else ""
        r = p.add_run(); r.text = prefix + chu
        r.font.name = FONT
        r.font.size = Pt(kich)
        r.font.bold = dam
        r.font.color.rgb = mau
    return tb


def the_so(s, so, chu_thich, left, top, w=Inches(2.85), h=Inches(1.55), mau=NAVY):
    hinh_cn(s, left, top, w, h, XAM_NHAT)
    hinh_cn(s, left, top, Inches(0.09), h, mau)
    tb = s.shapes.add_textbox(left + Inches(0.22), top + Inches(0.12), w - Inches(0.4), h - Inches(0.24))
    tf = tb.text_frame
    tf.word_wrap = True
    r = tf.paragraphs[0].add_run(); r.text = so
    r.font.name, r.font.size, r.font.bold, r.font.color.rgb = FONT, Pt(26), True, mau
    p2 = tf.add_paragraph()
    r2 = p2.add_run(); r2.text = chu_thich
    r2.font.name, r2.font.size, r2.font.color.rgb = FONT, Pt(11.5), XAM


def bang(s, du_lieu, left, top, w, h, kich=12.5, cot_dam_dau=True):
    rows, cols = len(du_lieu), len(du_lieu[0])
    gt = s.shapes.add_table(rows, cols, left, top, w, h).table
    for i, hang in enumerate(du_lieu):
        for j, o in enumerate(hang):
            cell = gt.cell(i, j)
            cell.text = ""
            p = cell.text_frame.paragraphs[0]
            r = p.add_run(); r.text = str(o)
            r.font.name = FONT
            r.font.size = Pt(kich)
            dam = (i == 0) or (cot_dam_dau and j == 0)
            r.font.bold = dam
            r.font.color.rgb = TRANG if i == 0 else XAM
            cell.fill.solid()
            cell.fill.fore_color.rgb = NAVY if i == 0 else (XAM_NHAT if i % 2 == 0 else TRANG)
    return gt


def chan_trang(s, n):
    tb = s.shapes.add_textbox(SW - Inches(1.1), SH - Inches(0.42), Inches(0.8), Inches(0.3))
    r = tb.text_frame.paragraphs[0].add_run(); r.text = f"STEG-SHIELD · {n}/16"
    r.font.name, r.font.size, r.font.size = FONT, Pt(9), Pt(9)
    r.font.color.rgb = RGBColor(0x99, 0x99, 0x99)


# ============================== SLIDE 1 — BÌA ==============================
s = slide_moi()
hinh_cn(s, 0, 0, SW, SH, NAVY_DAM)
hinh_cn(s, 0, Inches(4.9), SW, Inches(0.09), CAM)
tb = s.shapes.add_textbox(Inches(0.9), Inches(1.6), SW - Inches(1.8), Inches(1.7))
tf = tb.text_frame; tf.word_wrap = True
r = tf.paragraphs[0].add_run(); r.text = "STEG-SHIELD 2.0"
r.font.name, r.font.size, r.font.bold, r.font.color.rgb = FONT, Pt(60), True, TRANG
p = tf.add_paragraph()
r = p.add_run(); r.text = "Cổng tiếp nhận tự nguyện VÔ HÌNH chống bạo lực học đường"
r.font.name, r.font.size, r.font.color.rgb = FONT, Pt(24), XAM_NHAT
tb2 = s.shapes.add_textbox(Inches(0.9), Inches(5.2), SW - Inches(1.8), Inches(1.9))
tf2 = tb2.text_frame; tf2.word_wrap = True
for i, (chu, kich, mau) in enumerate([
        ("Data for Life 2026 — Bộ Công an · Chủ đề Build Together · TOP 30 quốc tế", 16, CAM),
        ("Nhóm STEG-SHIELD — 3 học sinh lớp 12, THPT Dương Văn Thì (TP. Thủ Đức, TP.HCM)", 14, TRANG),
        ("Mã nguồn + bằng chứng đo lường mở: github.com/nguyenbaophuc27129-web/DTF_BLHD", 12, XAM_NHAT)]):
    p = tf2.paragraphs[0] if i == 0 else tf2.add_paragraph()
    r = p.add_run(); r.text = chu
    r.font.name, r.font.size, r.font.color.rgb = FONT, Pt(kich), mau

# ============================== SLIDE 2 — NỖI ĐAU ==============================
s = slide_moi()
tieu_de(s, "Nỗi đau: nạn nhân KHÔNG DÁM nói — số liệu quốc tế có nguồn")
the_so(s, "~1/3", "học sinh bị bắt nạt ở trường ≥1 lần/tháng (UNESCO 2019: 32%)", Inches(0.6), Inches(1.55))
the_so(s, "21%", "thanh thiếu niên VN từng bị bắt nạt trên mạng (UNICEF U-Report 2019)", Inches(3.65), Inches(1.55))
the_so(s, "75%", "trong số đó KHÔNG BIẾT hotline trợ giúp (UNICEF U-Report 2019)", Inches(6.7), Inches(1.55))
the_so(s, "19,9%", "HS Việt Nam bị bắt nạt vài lần mỗi tháng (PISA 2018)", Inches(9.75), Inches(1.55))
gach(s, [
    ("Vì sao im lặng? Ba nỗi sợ thật:", True, XAM, 18),
    ("Sợ BỊ NHÌN THẤY khi báo cáo — portal nằm trong web trường, không có app lạ", 1, XAM, 15),
    ("Sợ BỊ NHÌN MÀN HÌNH — kẻ bắt nạt ngồi cạnh, mượn máy, máy chung nhà", 1, XAM, 15),
    ("Sợ DỮ LIỆU RÒ — form gửi về server có thể bị đọc bởi admin, hacker", 1, XAM, 15),
    ("Google Form giải quyết được nỗi sợ nào trong 3 nỗi trên? KHÔNG nỗi nào.", True, CAM, 17),
], top=Inches(3.45), h=Inches(3.6))
chan_trang(s, 2)

# ============================== SLIDE 3 — THỎA THUẬN MÔ HÌNH ==============================
s = slide_moi()
tieu_de(s, "Thỏa thuận mô hình (nói đầu tiên, luôn luôn)", "Bài học từ buổi mentoring: đừng để BGK ghép nhầm với hệ thống giám sát")
hinh_cn(s, Inches(0.6), Inches(1.6), Inches(5.9), Inches(2.2), XAM_NHAT)
tb = s.shapes.add_textbox(Inches(0.85), Inches(1.75), Inches(5.4), Inches(1.9))
tf = tb.text_frame; tf.word_wrap = True
r = tf.paragraphs[0].add_run(); r.text = "KHÔNG phải hệ thống GIÁM SÁT"
r.font.name, r.font.size, r.font.bold, r.font.color.rgb = FONT, Pt(20), True, RGBColor(0xB4, 0x23, 0x18)
p = tf.add_paragraph(); r = p.add_run()
r.text = "Không quét máy, không theo dõi tài khoản, không đọc dữ liệu HS, không có agent."
r.font.name, r.font.size, r.font.color.rgb = FONT, Pt(14), XAM
hinh_cn(s, Inches(6.85), Inches(1.6), Inches(5.9), Inches(2.2), XAM_NHAT)
tb = s.shapes.add_textbox(Inches(7.1), Inches(1.75), Inches(5.4), Inches(1.9))
tf = tb.text_frame; tf.word_wrap = True
r = tf.paragraphs[0].add_run(); r.text = "LÀ cổng TIẾP NHẬN TỰ NGUYỆN"
r.font.name, r.font.size, r.font.bold, r.font.color.rgb = FONT, Pt(20), True, XANH_LA
p = tf.add_paragraph(); r = p.add_run()
r.text = "HS chủ động gửi khi muốn — ẩn danh tuyệt đối với kẻ bắt nạt, minh bạch với nhà trường."
r.font.name, r.font.size, r.font.color.rgb = FONT, Pt(14), XAM
gach(s, [
    ('"Ẩn DANH TÍNH NGƯỜI BÁO CÁO ≠ giấu DANH TÍNH NGƯỜI GẶP NGUY HIỂM —',
     True, NAVY, 17),
    ('trường hành động trên SỰ VIỆC, không cần biết AI NÓI."', True, NAVY, 17),
    ("Hệ thống ÉP trường xử lý khéo (quy trình 4 quy tắc BGH ký) thay vì lời hứa 'trường sẽ khéo'.", 0, XAM, 15),
], top=Inches(4.2), h=Inches(2.6), size=16)
chan_trang(s, 3)

# ============================== SLIDE 4 — VÌ SAO KHÔNG GOOGLE FORM ==============================
s = slide_moi()
tieu_de(s, "Tại sao KHÔNG dùng Google Form?", "Trả lời đòn chất vấn chính thức của BGK vòng Top 60")
bang(s, [
    ["Kẻ thù thật của học sinh", "Google Form", "STEG-SHIELD"],
    ["K1: Người lớn nhìn màn hình", "Thấy ngay tab/form", "Ngụy trang CỔNG HỌC TẬP + panic 3 ngón <0,1s"],
    ["K2: Bạn bè mượn máy", "Lịch sử trình duyệt lộ", "Gửi bằng 'ảnh bài tập'; portal ẩn giữ 3s"],
    ["K3: Rò rỉ server/admin", "Form lưu plaintext", "AES-256-GCM trên máy HS — server chỉ thấy ảnh"],
    ["K4: Hacker chiếm server", "Đọc được toàn bộ", "Không có khóa trên server — zero-knowledge"],
    ["Bằng chứng xác thực", "Không chống giả mạo", "SHA-256 + trang công khai /verify + Trust-Score"],
], Inches(0.6), Inches(1.5), Inches(12.1), Inches(4.4), kich=13)
tb = s.shapes.add_textbox(Inches(0.6), Inches(6.15), Inches(12.1), Inches(0.9))
r = tb.text_frame.paragraphs[0].add_run()
r.text = 'Một câu chốt: "Form ẩn danh giải quyết chuyện KHÔNG BIẾT AI GỬI — nhưng không giải quyết chuyện AI GỬI BẰNG GÌ và GỬI XONG CHẾT NGƯỜI THẾ NÀO."'
r.font.name, r.font.size, r.font.italic, r.font.bold, r.font.color.rgb = FONT, Pt(14), True, True, CAM
chan_trang(s, 4)

# ============================== SLIDE 5 — 3 TRỤ CỘT ==============================
s = slide_moi()
tieu_de(s, "Giải pháp: 3 trụ cột công nghệ", "Hai lớp bảo vệ client + AI điều phối nghiệp vụ NĐ 80/2017")
gach(s, [
    ("1 — Cổng tiếp nhận VÔ HÌNH", True, NAVY, 17),
    ("Web ngụy trang cổng học tập thật của trường · easter egg giữ logo 3 giây · panic mode Ctrl+Shift+X / giữ 3 ngón 800ms → đổi màn hình < 0,1 giây", 1, XAM, 14),
    ("2 — Steganography Zero-Knowledge (chạy trên MÁY học sinh)", True, NAVY, 17),
    ("PBKDF2 150.000 vòng → AES-256-GCM → nhúng LSB vào ảnh PNG 'bài tập' → server chỉ nhận ~3 KB ảnh, không plaintext, không khóa", 1, XAM, 14),
    ("3 — AI + điều phối nghiệp vụ", True, NAVY, 17),
    ("Nhãn định tuyến do CLIENT pre-triage gửi sẵn (server mù) · AI tinh chỉnh SAU khi BGH mở khóa (human-in-the-loop, audit) · L3/L4 → email + SMS BGH < 60 giây theo NĐ 80/2017", 1, XAM, 14),
], top=Inches(1.5), h=Inches(4.6), size=15, khoang_cach=10)
tb = s.shapes.add_textbox(Inches(0.6), Inches(6.3), Inches(12.1), Inches(0.8))
r = tb.text_frame.paragraphs[0].add_run()
r.text = "Chi phí vận hành ~0đ/năm: Railway + Vercel + Supabase free + Brevo + eSMS sandbox — bộ cài đóng gói, trường thứ 2 cài trong 1 buổi."
r.font.name, r.font.size, r.font.bold, r.font.color.rgb = FONT, Pt(13), True, CAM
chan_trang(s, 5)

# ============================== SLIDE 6 — SỐ BENCH ZK ==============================
s = slide_moi()
tieu_de(s, "Bench Zero-Knowledge — đo thật 29/11 (laptop, Python 3.13)", "tools/bench_zk.py — mở file cho BGK xem ngay tại booth")
the_so(s, "~3 KB", "gói tin PNG — nhỏ hơn 1 tin Zalo kèm ảnh", Inches(0.6), Inches(1.55))
the_so(s, "103 ms", "PBKDF2-HMAC-SHA256 150.000 vòng", Inches(3.65), Inches(1.55))
the_so(s, "2,0 ms", "AES-256-GCM mã hóa payload", Inches(6.7), Inches(1.55))
the_so(s, "115 KB", "dung lượng LSB tối đa/ảnh 640×480 (payload thật chỉ 0,5%)", Inches(9.75), Inches(1.55))
gach(s, [
    ("Chuỗi trên máy học sinh (WebCrypto + Canvas, khớp widget thật):", True, XAM, 16),
    ("Mã bảo mật trường + salt  →  PBKDF2 (103ms)  →  khóa AES-256  →  mã hóa AES-GCM (2ms)", 1, XAM, 14.5),
    ("→  container SGSH  →  nhúng LSB vào ảnh PNG (2,4ms)  →  SHA-256 toàn vẹn  →  gửi  →  trích ngược khớp byte tuyệt đối (2,2ms)", 1, XAM, 14.5),
    ("Server lưu gì? Chỉ 1 tấm ảnh PNG + SHA-256 + nhãn cấp từ client + metadata. Mở bảng reports cho BGK soi trực tiếp.", True, NAVY, 15),
], top=Inches(3.45), h=Inches(3.4), khoang_cach=8)
chan_trang(s, 6)

# ============================== SLIDE 7 — STEGANALYSIS ==============================
s = slide_moi()
tieu_de(s, "Steganalysis — ảnh stego vô hình về mặt toán học (đo 01/12)", "tools/bench_steganalysis.py — PSNR/SSIM giữa ảnh gốc và ảnh đã nhúng")
bang(s, [
    ["Ảnh cover", "PSNR (RGB)", "SSIM (RGB)"],
    ["Canvas bài tập (cover demo, payload thật 573B)", "74,22 dB", "0,999991"],
    ["Ảnh nhiễu RGB (xấu nhất thực tế)", "74,23 dB", "1,000000"],
    ["Màn hình ứng dụng giả lập", "74,16 dB", "0,999990"],
    ["Nhúng ĐẦY 100% dung lượng (xấu nhất lý thuyết)", "51,15 dB", "0,996"],
], Inches(0.6), Inches(1.5), Inches(7.6), Inches(3.3), kich=12.5)
gach(s, [
    ("Ngưỡng giấu tin học thuật: > 40 dB", True, NAVY, 15),
    ("Mỗi byte RGB chỉ lệch ±1 → mắt người + histogram không phân biệt", 0, XAM, 14),
    ("Ngưỡng đề bài BGK từng hỏi: PSNR > 45 dB — VƯỢT xa ở mọi trường hợp", 0, XAM, 14),
], left=Inches(8.5), top=Inches(1.6), w=Inches(4.3), h=Inches(3.2), size=14, khoang_cach=8)
tb = s.shapes.add_textbox(Inches(0.6), Inches(5.3), Inches(12.1), Inches(1.6))
tf = tb.text_frame; tf.word_wrap = True
r = tf.paragraphs[0].add_run()
r.text = "Công bố trung thực: payload thật = vô hình hoàn toàn; kể cả nhúng đầy 100% ảnh (115 KB), PSNR vẫn 51,15 dB ≈ trần lý thuyết LSB."
r.font.name, r.font.size, r.font.italic, r.font.color.rgb = FONT, Pt(13), True, XAM
p = tf.add_paragraph(); r = p.add_run()
r.text = "Widget chặn payload vượt capacity ngay tại máy học sinh (stego.ts:54) — không thể tràn âm thầm."
r.font.name, r.font.size, r.font.italic, r.font.color.rgb = FONT, Pt(13), True, XAM
chan_trang(s, 7)

# ============================== SLIDE 8 — TIẾN TRÌNH 3 RUN ==============================
s = slide_moi()
tieu_de(s, "Bằng chứng AI: hành trình 3 run, F1 0,3999 → 0,7453", "Metrics.json gốc Colab — 1.658 câu tiếng Việt thật, test 166 chấm 1 lần duy nhất")
s.shapes.add_picture(os.path.join(ASSETS, "hinh_1_tien_trinh_3run.png"), Inches(0.5), Inches(1.45), width=Inches(7.9))
the_so(s, "0,7453", "macro-F1 test 166 (run 3, 02/11) — số duy nhất dùng mọi nơi", Inches(8.8), Inches(1.7), w=Inches(4.0))
the_so(s, "+59 điểm", "so với bộ lọc từ khóa rule-based: 0,1541 vs 0,7453 (đo 01/12, cùng tập test)", Inches(8.8), Inches(3.5), w=Inches(4.0))
the_so(s, "R=100%", "nhị phân 'có tín hiệu' của từ khóa — nhưng P=69,9%: báo nhầm 30% câu thường", Inches(8.8), Inches(5.3), w=Inches(4.0))
chan_trang(s, 8)

# ============================== SLIDE 9 — MA TRẬN NHẦM LẪN ==============================
s = slide_moi()
tieu_de(s, "Recall-first: sai thì sai về phía AN TOÀN của học sinh", "Recall từng lớp (run 3) — điểm yếu lớp 2 công bố trung thực")
the_so(s, "93,3%", "L1 mâu thuẫn nhỏ (hồi sinh từ 0% ở run 2 nhờ class-weight)", Inches(0.6), Inches(1.55))
the_so(s, "81,3%", "L3 đe dọa/tống tiền — vẫn kích điều phối BGH", Inches(3.65), Inches(1.55))
the_so(s, "87,5%", "L4 bạo lực vật lý — sai sót hiếm hoi ở cấp nguy hiểm nhất", Inches(6.7), Inches(1.55))
the_so(s, "63,8%", "L2 tẩy chay/nói xấu — ĐIỂM YẾU khai báo thẳng (14/69 trượt về 'bình thường')", Inches(9.75), Inches(1.55))
gach(s, [
    ("Nhầm hướng an toàn: AI chỉ bao giờ NÂNG cấp, không bao giờ hạ cấp (ai_engine.py:180-188) —", 0, XAM, 15),
    ("L4 nhận nhầm thành L3 vẫn kích điều phối khẩn cấp cho BGH. Không tin số nói? Mở metrics.json + ma trận cho xem.", 0, XAM, 15),
    ("Nhận xét BGK từng đưa: 'Dự án định vị đúng, chủ động thừa nhận điểm yếu và hóa giải bằng Recall-First.'", True, NAVY, 15),
], top=Inches(3.5), h=Inches(3.2), khoang_cach=8)
s.shapes.add_picture(os.path.join(ASSETS, "hinh_3_ma_tran_nham_lan.png"), Inches(8.6), Inches(3.4), width=Inches(4.3))
chan_trang(s, 9)

# ============================== SLIDE 10 — AN TOÀN NẠN NHÂN ==============================
s = slide_moi()
tieu_de(s, "An toàn nạn nhân: hệ thống ÉP trường xử lý khéo", "QUY_TRINH_XU_LY_AN_TOAN_NAN_NHAN.md — 5 nguyên tắc vàng + thang ĐỘ LỘ 0-3")
gach(s, [
    ("5 nguyên tắc vàng:", True, NAVY, 16),
    ("Tách tin khỏi hành động · biện pháp ít lộ đi trước · không đối chất ban đầu · nạn nhân định tốc độ · theo dõi trả đũa 3/7/30 ngày", 1, XAM, 14.5),
    ("Chế độ 'Chỉ ghi nhận' (4.1):", True, NAVY, 16),
    ("Tin không kèm bằng chứng chỉ được THEO DÕI + đếm mẫu hình lặp — không kích bất kỳ hành động lộ ra nào", 1, XAM, 14.5),
    ("Thang ĐỘ LỘ 0→3:", True, NAVY, 16),
    ("0 vô hình (quan sát/chặn online) → 3 đối chất có kiểm soát: bắt buộc đủ 3 điều kiện + BGH phê duyệt + gặp riêng từng bên", 1, XAM, 14.5),
    ("Trước đây: 'trường sẽ khéo' (lời hứa) — giờ: hệ thống ÉP trường khéo (bằng chứng quy trình).", True, CAM, 15),
], top=Inches(1.5), h=Inches(5.4), khoang_cach=8)
chan_trang(s, 10)

# ============================== SLIDE 11 — PILOT THẬT ==============================
s = slide_moi()
tieu_de(s, "Thí điểm THẬT tại THPT Dương Văn Thì — toàn trường khối 10-12", "KH_Hoat_dong.docx của trường + nhật ký vận hành")
the_so(s, "20/10→13/11", "Giai đoạn 4: vận hành thật toàn trường (ra mắt 20/10, nén chuẩn bị 11-19/10)", Inches(0.6), Inches(1.55), w=Inches(4.3))
the_so(s, "16-20/11", "Giai đoạn 5: đánh giá độc lập sau thí điểm", Inches(5.1), Inches(1.55), w=Inches(3.4))
the_so(s, "≥30/≥90%/0", "Ngưỡng nghiệm thu: ≥30 báo cáo hợp lệ · SLA ≥90% · 0 rò rỉ", Inches(8.7), Inches(1.55), w=Inches(4.0))
gach(s, [
    ("Sắp tới: khảo sát pre/post 2 đợt (bộ câu hỏi HS + GV đã sẵn trong repo) — đo % HS sẵn sàng báo cáo TRƯỚC và SAU khi có cổng ngụy trang + panic mode.", 0, XAM, 15),
    ("Số phiếu thật sẽ thay vào bia số 02_SO_CHUAN — không nói số chưa có.", True, NAVY, 15),
    ("Bộ cài đóng gói bo-cai/: quy trình cài trường thứ 2 trong 1 buổi + checklist nghiệm thu 30 mục + biên bản mẫu — bằng chứng NHÂN RỘNG được.", True, NAVY, 15),
], top=Inches(3.5), h=Inches(3.2), khoang_cach=8)
chan_trang(s, 11)

# ============================== SLIDE 12 — TRƯỜNG HỌC HẠNH PHÚC ==============================
s = slide_moi()
tieu_de(s, 'Gắn với chính sách địa phương: "Trường học Hạnh phúc"', "QĐ 3442/QĐ-SGDĐT (Sở GD&ĐT TP.HCM, 16/10/2023) — 18 tiêu chí, Sở tinh gọn còn 9")
gach(s, [
    ("Vấn đề: tiêu chí 'môi trường an toàn, không bạo lực' và 'chăm sóc sức khỏe tâm thần' hiện chấm bằng CẢM TÍNH trên giấy.", True, XAM, 16),
    ("STEG-SHIELD = công cụ ĐO THỰC CHẤT:", True, NAVY, 16),
    ("Tỷ lệ báo cáo theo tuần · SLA phản hồi từng cấp · xu hướng 14 ngày · heatmap lớp — dashboard BGH + bản xuất cho Sở ('1 nguồn — 2 bản xuất')", 1, XAM, 14.5),
    ("Build Together (chủ đề mùa 4): kết nối quy chuẩn Bộ Công an (Đề án 06/VNeID) + Bộ tiêu chí Sở GD&ĐT TP.HCM — dự án là 1 mắt xích của hệ sinh thái quản trị giáo dục số, không phải sản phẩm đơn lẻ.", True, CAM, 15),
], top=Inches(1.6), h=Inches(5.0), khoang_cach=10)
chan_trang(s, 12)

# ============================== SLIDE 13 — BUILD TOGETHER & NHÂN RỘNG ==============================
s = slide_moi()
tieu_de(s, "Nhân rộng: đóng gói sẵn để trường thứ 2 cài trong 1 buổi", "bo-cai/ trong repo — quy trình, checklist, script tự kiểm tra")
bang(s, [
    ["Trong bộ cài", "Nội dung"],
    ["Quy trình trường mới", "Bảng địa phương hóa 8 chỗ + seed + QR (?school=slug) + biên bản mẫu"],
    ["Checklist nghiệm thu", "30 mục P0 tick được: ZK, điều phối, panic, offline, hồ sơ"],
    ["Preflight tự động", "python bo-cai/kiem_tra_bo_cai.py — 21 PASS · 0 FAIL"],
    ["Demo offline 1-click", "chay_demo_offline.bat — không phụ thuộc Wi-Fi triển lãm"],
    ["Tích hợp liên thông", "OpenAPI/Swagger tự sinh tại /docs — sẵn sàng nối VNeID/cổng Sở"],
], Inches(0.6), Inches(1.5), Inches(12.1), Inches(3.7), kich=13)
tb = s.shapes.add_textbox(Inches(0.6), Inches(5.6), Inches(12.1), Inches(1.2))
r = tb.text_frame.paragraphs[0].add_run()
r.text = "Mục tiêu nhân rộng: 5-10 trường TP. Thủ Đức (đề xuất gửi Sở GD&ĐT sau pilot) — chi phí 0đ/năm/trường."
r.font.name, r.font.size, r.font.bold, r.font.color.rgb = FONT, Pt(14), True, CAM
chan_trang(s, 13)

# ============================== SLIDE 14 — LỘ TRÌNH TRUNG THỰC ==============================
s = slide_moi()
tieu_de(s, "Lộ trình V3 — công bố trung thực những gì CHƯA làm", "Không tuyệt đối hóa: bằng chứng toán học giảm rủi ro tối đa + quy trình con người")
gach(s, [
    ("Hộp thư phản hồi 2 chiều: nhãn SHA-256 hiện là mã tra cứu trên /verify — V3 thêm lời nhắn BGH không danh tính", 0, XAM, 15),
    ("Mã hóa lai RSA-OAEP: khóa công khai trường + khóa phiên ngẫu nhiên mỗi báo cáo (mã trường chỉ phổ biến nội bộ, xoay qua key_version)", 0, XAM, 15),
    ("Tệp lớn (video): mã hóa .enc → object storage, chỉ nhúng URL + khóa vào ảnh stego", 0, XAM, 15),
    ("Phiếu tin báo điện tử 1-click cho công an phường (Thông tư liên tịch, NĐ 80/2017)", 0, XAM, 15),
    ("Stress test Android RAM thấp + kappa ≥ 0,7 + HF token PhoBERT up lên Railway (đang chờ nạp)", 0, XAM, 15),
    ("OTP 2FA qua VNeID cho BGH (Đề án 06) — sau vòng pilot", 0, XAM, 15),
], top=Inches(1.6), h=Inches(4.6), khoang_cach=10)
tb = s.shapes.add_textbox(Inches(0.6), Inches(6.3), Inches(12.1), Inches(0.8))
r = tb.text_frame.paragraphs[0].add_run()
r.text = 'Mọi thứ "chưa làm" đều có chỗ đứng thiết kế trong schema hiện tại — không rewrite, chỉ mở rộng.'
r.font.name, r.font.size, r.font.italic, r.font.color.rgb = FONT, Pt(13), True, XAM
chan_trang(s, 14)

# ============================== SLIDE 15 — BỘ SỐ THUỘC LÒNG ==============================
s = slide_moi()
tieu_de(s, "BỘ SỐ CẢ 3 THÀNH VIÊN PHẢI THUỘC LÒNG (khớp 02_SO_CHUAN_DUY_NHAT.md)")
bang(s, [
    ["Chỉ số", "Giá trị", "Chỉ số", "Giá trị"],
    ["Macro-F1 PhoBERT (test 166)", "0,7453", "Gói tin PNG", "~3 KB"],
    ["Rule-based (đối chứng 01/12)", "0,1541", "PBKDF2 / AES / LSB", "103 / 2,0 / 2,4 ms"],
    ["Recall L1 · L3 · L4", "93,3 · 81,3 · 87,5%", "PSNR · SSIM (payload thật)", "74,2 dB · 0,99999"],
    ["Dataset", "1.658 câu", "PSNR nhúng đầy 100%", "51,15 dB"],
    ["pytest / vitest", "59/59 · 40/40", "Điều phối L3/L4", "< 60 giây"],
    ["Chi phí vận hành", "~0đ/năm", "Panic đổi màn hình", "< 0,1 giây"],
], Inches(0.6), Inches(1.5), Inches(12.1), Inches(4.6), kich=13.5)
tb = s.shapes.add_textbox(Inches(0.6), Inches(6.4), Inches(12.1), Inches(0.7))
r = tb.text_frame.paragraphs[0].add_run()
r.text = "Quy tắc 3 câu khi bị hỏi số: (1) số nào cũng sinh từ file bằng chứng trong repo — mở cho xem; (2) chưa đo → nói 'chúng em chưa đo' + phương pháp; (3) không làm tròn cho đẹp."
r.font.name, r.font.size, r.font.italic, r.font.color.rgb = FONT, Pt(12.5), True, XAM
chan_trang(s, 15)

# ============================== SLIDE 16 — CHỐT ==============================
s = slide_moi()
hinh_cn(s, 0, 0, SW, SH, NAVY_DAM)
hinh_cn(s, 0, Inches(1.9), SW, Inches(0.07), CAM)
tb = s.shapes.add_textbox(Inches(0.9), Inches(0.7), SW - Inches(1.8), Inches(1.1))
r = tb.text_frame.paragraphs[0].add_run()
r.text = "Ba học sinh lớp 12 · một cổng vô hình · chi phí 0đ"
r.font.name, r.font.size, r.font.bold, r.font.color.rgb = FONT, Pt(32), True, TRANG
tb = s.shapes.add_textbox(Inches(0.9), Inches(2.2), SW - Inches(1.8), Inches(2.6))
tf = tb.text_frame; tf.word_wrap = True
for i, chu in enumerate([
        "Chúng em không hứa cứu được tất cả — nhưng mỗi em biết mình CÓ THỂ nói mà không bị nhìn thấy.",
        "Mã nguồn, số liệu, nhật ký kiểm định: github.com/nguyenbaophuc27129-web/DTF_BLHD",
        "Trải nghiệm ngay 30 giây tại booth: quét QR → cổng ẩn → gửi → soi server mù → ting ting BGH.",
]):
    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
    r = p.add_run(); r.text = chu
    r.font.name, r.font.size, r.font.color.rgb = FONT, Pt(17 if i == 0 else 14), CAM if i == 0 else XAM_NHAT
    p.space_after = Pt(14)
tb = s.shapes.add_textbox(Inches(0.9), Inches(5.6), SW - Inches(1.8), Inches(1.2))
r = tb.text_frame.paragraphs[0].add_run()
r.text = "TRÂN TRỌNG CẢM ƠN BAN GIÁM KHẢO — Nhóm STEG-SHIELD · THPT Dương Văn Thì"
r.font.name, r.font.size, r.font.bold, r.font.color.rgb = FONT, Pt(16), True, TRANG

prs.save(XUAT)
print(f"ĐÃ TẠO {XUAT} — {len(prs.slides._sldIdLst)} slide")
