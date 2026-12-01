# -*- coding: utf-8 -*-
"""
Sinh PowerPoint TỜ TRÌNH BGH (nghi thức, 8 slide) — buổi họp 02/12/2026.
Mọi số KHỚP 02_SO_CHUAN_DUY_NHAT.md — sửa số phải sửa cả 2 nơi.
Khác deck thi (BO_TRINH_BAY_STEGSHIELD.pptx): deck BGH tập trung 4 quyết định,
không pitch thi đấu.

Chạy:  python ho-so-bgh/tao_ppt_bgh.py    (từ thư mục gốc repo DFL_TOP30)
Xuất:  ho-so-bgh/BO_TRINH_BGH.pptx
"""
import os
import sys

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt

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
DO = RGBColor(0xB4, 0x23, 0x18)

FONT = "Segoe UI"
SW, SH = Inches(13.333), Inches(7.5)
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XUAT = os.path.join(GOC, "ho-so-bgh", "BO_TRINH_BGH.pptx")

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
    r = tb.text_frame.paragraphs[0].add_run()
    r.text = f"STEG-SHIELD · Tờ trình BGH · {n}/8"
    r.font.name = FONT
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor(0x99, 0x99, 0x99)


# ============================== SLIDE 1 — BÌA ==============================
s = slide_moi()
hinh_cn(s, 0, 0, SW, SH, NAVY_DAM)
hinh_cn(s, 0, Inches(4.9), SW, Inches(0.09), CAM)
tb = s.shapes.add_textbox(Inches(0.9), Inches(1.4), SW - Inches(1.8), Inches(1.9))
tf = tb.text_frame; tf.word_wrap = True
r = tf.paragraphs[0].add_run(); r.text = "TỜ TRÌNH BAN GIÁM HIỆU"
r.font.name, r.font.size, r.font.bold, r.font.color.rgb = FONT, Pt(44), True, TRANG
p = tf.add_paragraph()
r = p.add_run()
r.text = "Tiếp tục triển khai cổng tiếp nhận tự nguyện STEG-SHIELD — THPT Dương Văn Thì"
r.font.name, r.font.size, r.font.color.rgb = FONT, Pt(22), XAM_NHAT
tb2 = s.shapes.add_textbox(Inches(0.9), Inches(5.2), SW - Inches(1.8), Inches(1.9))
tf2 = tb2.text_frame; tf2.word_wrap = True
for i, (chu, kich, mau) in enumerate([
        ("Buổi họp 02/12/2026 — trình xin phản biện + 4 quyết định", 18, CAM),
        ("Nhóm học sinh STEG-SHIELD · GVHD 【điền】", 14, TRANG),
        ("Đính kèm: Tờ trình 2 trang · Biên bản đánh giá thí điểm · Cẩm nang vận hành", 12, XAM_NHAT)]):
    p = tf2.paragraphs[0] if i == 0 else tf2.add_paragraph()
    r = p.add_run(); r.text = chu
    r.font.name, r.font.size, r.font.color.rgb = FONT, Pt(kich), mau

# ============================== SLIDE 2 — BẢN CHẤT ==============================
s = slide_moi()
tieu_de(s, "Bản chất giải pháp — nói trước để tránh hiểu nhầm")
hinh_cn(s, Inches(0.6), Inches(1.6), Inches(5.9), Inches(2.3), XAM_NHAT)
tb = s.shapes.add_textbox(Inches(0.85), Inches(1.75), Inches(5.4), Inches(2.0))
tf = tb.text_frame; tf.word_wrap = True
r = tf.paragraphs[0].add_run(); r.text = "KHÔNG phải hệ thống GIÁM SÁT"
r.font.name, r.font.size, r.font.bold, r.font.color.rgb = FONT, Pt(20), True, DO
p = tf.add_paragraph(); r = p.add_run()
r.text = "Không quét máy · không theo dõi tài khoản · không đọc dữ liệu học sinh · không cài phần mềm vào thiết bị nào."
r.font.name, r.font.size, r.font.color.rgb = FONT, Pt(14), XAM
hinh_cn(s, Inches(6.85), Inches(1.6), Inches(5.9), Inches(2.3), XAM_NHAT)
tb = s.shapes.add_textbox(Inches(7.1), Inches(1.75), Inches(5.4), Inches(2.0))
tf = tb.text_frame; tf.word_wrap = True
r = tf.paragraphs[0].add_run(); r.text = "LÀ cổng TIẾP NHẬN TỰ NGUYỆN"
r.font.name, r.font.size, r.font.bold, r.font.color.rgb = FONT, Pt(20), True, XANH_LA
p = tf.add_paragraph(); r = p.add_run()
r.text = "Học sinh chủ động gửi khi muốn — nằm ẩn trong cổng học tập hiện có, mã hóa AES-256 ngay trên máy học sinh; server không giữ khóa, không đọc được nội dung."
r.font.name, r.font.size, r.font.color.rgb = FONT, Pt(14), XAM
gach(s, [
    ("Trường giữ quyền quyết định tuyệt đối:", True, NAVY, 17),
    ("Mọi báo cáo chỉ là TÍN HIỆU — việc xử lý theo quy trình BGH phê duyệt.", 1, XAM, 15),
    ("Tin không kèm bằng chứng chỉ ở chế độ “Chỉ ghi nhận — theo dõi”.", 1, XAM, 15),
    ("Chi phí ~0 đồng/năm (hạ tầng free) · không mua sắm thiết bị · không thêm biên chế.", True, CAM, 16),
], top=Inches(4.35), h=Inches(2.7))

# ============================== SLIDE 3 — THÍ ĐIỂM ĐÃ CHẠY THẬT ==============================
s = slide_moi()
tieu_de(s, "Thí điểm đã chạy THẬT tại trường", "Kế hoạch hoạt động ngày 12/10/2026 của nhà trường — toàn trường khối 10–12")
bang(s, [
    ["Giai đoạn", "Thời gian", "Nội dung"],
    ["Chuẩn bị", "11–19/10/2026", "Họp BGH · in poster · tập huấn GVCN toàn trường · tổng duyệt"],
    ["Ra mắt + vận hành", "20/10 → 13/11/2026", "Cổng tiếp nhận hoạt động toàn trường; điều phối L4 <60 giây"],
    ["Đánh giá", "16–20/11/2026", "Tổng hợp số liệu, lấy ý kiến GVCN + Tổ tư vấn tâm lý"],
    ["Ngưỡng kế hoạch", "—", "≥30 báo cáo hợp lệ · SLA ≥90% · 0 rò rỉ dữ liệu — kết quả thực tế 【điền】"],
], Inches(0.6), Inches(1.5), Inches(12.1), Inches(3.1), kich=13.5)
gach(s, [
    ("Thang độ lộ 0–3 khi xử lý: biện pháp ÍT LỘ ĐI TRƯỚC (quan sát, điều lịch) —", True, NAVY, 15),
    ("nạn nhân định tốc độ; không đối chất ban đầu; đăng ký tâm lý theo dõi trả đũa 3/7/30 ngày.", True, NAVY, 15),
], top=Inches(5.0), h=Inches(1.6))

# ============================== SLIDE 4 — BẰNG CHỨNG KỸ THUẬT ==============================
s = slide_moi()
tieu_de(s, "Bằng chứng kỹ thuật — kiểm định chạy lại ngày 01/12/2026", "Mã nguồn + biên bản kiểm định mở: github.com/nguyenbaophuc27129-web/DTF_BLHD")
the_so(s, "59/59", "test backend (pytest) — xanh", Inches(0.6), Inches(1.55))
the_so(s, "40/40", "test frontend (vitest) — xanh", Inches(3.65), Inches(1.55))
the_so(s, "10/10 + 11/11", "2 chuỗi kiểm định Zero-Knowledge (widget + giải mã GV) PASS", Inches(6.7), Inches(1.55))
the_so(s, "0,7453", "macro-F1 AI phân loại 5 mức (test 166 câu, metrics.json công khai)", Inches(9.75), Inches(1.55))
bang(s, [
    ["Hạng mục", "Giá trị đo (nguồn: 02_SO_CHUAN_DUY_NHAT.md)"],
    ["Mã hóa tại máy học sinh", "PBKDF2 150.000 vòng = 103 ms · AES-256-GCM 2,0 ms · LSB 2,4 ms"],
    ["Chất lượng ảnh ngụy trang", "PSNR 74,16–74,23 dB · SSIM 0,99999 (payload thật — đo 01/12)"],
    ["Cảnh báo khẩn cấp", "Cấp 3/4 → email + SMS BGH <60 giây · panic 3 ngón <0,1 giây"],
    ["Chi phí vận hành", "~0 đồng/năm trên hạ tầng free — không mua domain, không thiết bị"],
], Inches(0.6), Inches(3.5), Inches(12.1), Inches(2.9), kich=13.5)

# ============================== SLIDE 5 — VẬN HÀNH + AN TOÀN NẠN NHÂN ==============================
s = slide_moi()
tieu_de(s, "Quy trình vận hành đề xuất phê duyệt", "Phụ lục A — cẩm nang đã bàn giao; SLA: L4 24h · L1 24h · L2/L3 48h")
gach(s, [
    ("Quy trình 5 bước: tiếp nhận → phân cấp → thẩm định thực địa → xử lý theo độ lộ 0–3 → kết thúc + tự hủy 90 ngày", True, NAVY, 16),
    ("5 nguyên tắc an toàn nạn nhân:", True, NAVY, 16),
    ("Tách tin khỏi hành động · biện pháp ít lộ đi trước · không đối chất ban đầu ·", 1, XAM, 15),
    ("nạn nhân định tốc độ · theo dõi trả đũa mốc 3/7/30 ngày trên dashboard.", 1, XAM, 15),
    ("Tổ chức trực đề xuất:", True, NAVY, 16),
    ("1 thành viên BGH chịu trách nhiệm tổng: 【điền】 · GVCN trực lớp theo phân công ·", 1, XAM, 15),
    ("Tổ tư vấn tâm lý trực phản hồi: 【điền】.", 1, XAM, 15),
], top=Inches(1.6), h=Inches(5.3), khoang_cach=8)

# ============================== SLIDE 6 — 4 VIỆC BGH QUYẾT ==============================
s = slide_moi()
tieu_de(s, "Đề xuất — Ban Giám hiệu xem xét quyết định 4 việc")
bang(s, [
    ["#", "Nội dung quyết định", "Hệ quả"],
    ["1", "Tiếp tục duy trì cổng tiếp nhận ở trạng thái hoạt động thường lệ (không dừng, không mở tính năng mới học kỳ II)", "Ổn định cho học sinh đã biết đến cổng"],
    ["2", "Phê duyệt quy trình vận hành 5 bước + quy trình an toàn nạn nhân (Phụ lục A)", "Trường xử lý bằng quy trình, không bằng cảm tính"],
    ["3", "Chỉ định tổ trực (BGH tổng · GVCN trực · Tổ tư vấn phản hồi)", "SLA có người chịu trách nhiệm"],
    ["4", "Ký biên bản đánh giá thí điểm", "Căn cứ gửi Sở GD&ĐT · hỗ trợ nhóm tại TECHFEST (Top 30) · nhân rộng 5–10 trường Thủ Đức"],
], Inches(0.6), Inches(1.5), Inches(12.1), Inches(4.0), kich=13.5)
tb = s.shapes.add_textbox(Inches(0.6), Inches(5.9), Inches(12.1), Inches(0.9))
r = tb.text_frame.paragraphs[0].add_run()
r.text = 'Mời cô/anh phản biện thẳng: "điều gì còn chưa yên tâm — chúng em trả lời hết trước khi ký."'
r.font.name, r.font.size, r.font.italic, r.font.bold, r.font.color.rgb = FONT, Pt(15), True, True, CAM

# ============================== SLIDE 7 — BÀN GIAO + CAM KẾT ==============================
s = slide_moi()
tieu_de(s, "Bàn giao hôm nay + cam kết của nhóm")
gach(s, [
    ("Bàn giao NGAY sau buổi họp:", True, NAVY, 17),
    ("Toàn bộ tài khoản quản trị — bản giấy mã bảo mật — cẩm nang vận hành (Phụ lục A)", 1, XAM, 15),
    ("BGH quản lý bằng trình quản lý mật khẩu; nhóm chỉ hỗ trợ kỹ thuật khi được yêu cầu", 1, XAM, 15),
    ("Cam kết:", True, NAVY, 17),
    ("Bảo mật thông tin; không tự ý thay đổi hệ thống khi chưa có chấp thuận;", 1, XAM, 15),
    ("mọi thao tác có nhật ký kiểm tra (audit log).", 1, XAM, 15),
    ("Dữ liệu thuộc sở hữu nhà trường; tự hủy theo NĐ 13/2023", 1, XAM, 15),
    ("(hồ sơ đã giải quyết tự hủy sau 90 ngày — thiết kế sẵn).", 1, XAM, 15),
], top=Inches(1.6), h=Inches(5.3), khoang_cach=8)

# ============================== SLIDE 8 — CHỐT ==============================
s = slide_moi()
hinh_cn(s, 0, 0, SW, SH, NAVY_DAM)
hinh_cn(s, 0, Inches(3.35), SW, Inches(0.09), CAM)
tb = s.shapes.add_textbox(Inches(0.9), Inches(1.5), SW - Inches(1.8), Inches(1.8))
tf = tb.text_frame; tf.word_wrap = True
r = tf.paragraphs[0].add_run()
r.text = "Một lời khóc cầu không cần danh tính — chỉ cần được tin là an toàn."
r.font.name, r.font.size, r.font.bold, r.font.color.rgb = FONT, Pt(30), True, TRANG
tb2 = s.shapes.add_textbox(Inches(0.9), Inches(3.7), SW - Inches(1.8), Inches(3.0))
tf2 = tb2.text_frame; tf2.word_wrap = True
for i, (chu, kich, mau) in enumerate([
        ("Kính mong Ban Giám hiệu phản biện và quyết định theo tờ trình.", 18, CAM),
        ("Nhóm STEG-SHIELD — 3 học sinh lớp 12 · GVHD 【điền】", 14, TRANG),
        ("Hồ sơ: Tờ trình · Biên bản · Cẩm nang vận hành · github.com/nguyenbaophuc27129-web/DTF_BLHD", 12, XAM_NHAT)]):
    p = tf2.paragraphs[0] if i == 0 else tf2.add_paragraph()
    p.space_after = Pt(10)
    r = p.add_run(); r.text = chu
    r.font.name, r.font.size, r.font.color.rgb = FONT, Pt(kich), mau

prs.save(XUAT)
sl = len(prs.slides._sldIdLst)
print(f"OK — đã tạo {XUAT} ({sl} slides)")
assert sl == 8, f"Số slide lệch: {sl}"
