"""
STEG-SHIELD — Dữ liệu seed "cổng học tập như thật" (mô phỏng K12Online).

Phạm vi: CHỈ nội dung ngụy trang của cổng học tập (tài khoản GV/HS, bài giảng,
bài tập, học liệu, thông báo). KHÔNG đụng vào báo cáo / verify / audit của
hệ STEG-SHIELD — dữ liệu pilot vẫn lấy từ báo cáo thật.

Charset bắt buộc: username/email chỉ gồm [a-z0-9_.@-].
Self-test chạy LÚC IMPORT — bảng ký tự lệch → dừng ngay
(bài học regex/CJK 2026-11: sinh tự động + assert, không tin mắt thường).
"""
import re
import unicodedata
from typing import Dict, List, Optional, Set

# Mật khẩu chung cho mọi tài khoản mới (~20 GV + ~100 HS).
# 9 tài khoản cũ (nguyenvanan, tran_thi_binh, ...) giữ mật khẩu riêng trong database.py.
SHARED_PASSWORD = "Dvt@2026"

# 6 lớp thí điểm (khớp phân công GVCN: 10A1, 11A3 có sẵn từ seed cũ)
CLASSES = ["10A1", "10A2", "11A1", "11A3", "12A1", "12A2"]

# Charset hợp lệ của username/email sinh tự động
_ASCII_OK = re.compile(r"^[a-z0-9_.@-]+$")

# NFD KHÔNG tách được đ/Đ (đã kiểm chứng bằng self-test bảng chữ 73+73)
# → phải map tường minh TRƯỚC khi normalize.
_MAP_D = {"đ": "d", "Đ": "D"}


def ascii_slug(name: str) -> str:
    """'Nguyễn Văn Hải' → 'nguyen_van_hai'. Kết quả chỉ gồm [a-z0-9_]."""
    s = (name or "").strip()
    for k, v in _MAP_D.items():
        s = s.replace(k, v)
    s = unicodedata.normalize("NFD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = s.lower()
    out = []
    for ch in s:
        if ch.isascii() and ch.isalnum():
            out.append(ch)
        elif ch in (" ", "_", "-"):
            out.append("_")
    return "".join(out)


# ==============================================================================
# GIÁO VIÊN (~20): 4 GVCN mới + 14 GV bộ môn
# ==============================================================================
# GVCN 10A1 (gv10a1) và 11A3 (gv11a3) đã có trong seed cũ của database.py.

TEACHER_SEEDS: List[Dict[str, str]] = [
    # ----- GVCN bổ sung (4 lớp còn lại) -----
    {"email": "gv10a2@duongvanthi.edu.vn", "full_name": "Cô Vũ Thị Hồng Nhung (GVCN 10A2)",
     "role": "GVCN", "assigned_class": "10A2"},
    {"email": "gv11a1@duongvanthi.edu.vn", "full_name": "Cô Đỗ Thị Thu Hường (GVCN 11A1)",
     "role": "GVCN", "assigned_class": "11A1"},
    {"email": "gv12a1@duongvanthi.edu.vn", "full_name": "Thầy Phạm Quốc Việt (GVCN 12A1)",
     "role": "GVCN", "assigned_class": "12A1"},
    {"email": "gv12a2@duongvanthi.edu.vn", "full_name": "Cô Hoàng Kim Chi (GVCN 12A2)",
     "role": "GVCN", "assigned_class": "12A2"},
    # ----- GV bộ môn (đăng bài trên cổng học tập; KHÔNG thấy console STEG) -----
    {"email": "nguyen_thi_hang@duongvanthi.edu.vn", "full_name": "Cô Nguyễn Thị Hằng (môn Toán)",
     "role": "GV", "assigned_class": "ALL"},
    {"email": "trinh_van_cuong@duongvanthi.edu.vn", "full_name": "Thầy Trịnh Văn Cường (môn Ngữ văn)",
     "role": "GV", "assigned_class": "ALL"},
    {"email": "pham_minh_anh@duongvanthi.edu.vn", "full_name": "Cô Phạm Minh Anh (môn Tiếng Anh)",
     "role": "GV", "assigned_class": "ALL"},
    {"email": "vu_duc_thinh@duongvanthi.edu.vn", "full_name": "Thầy Vũ Đức Thịnh (môn Vật lý)",
     "role": "GV", "assigned_class": "ALL"},
    {"email": "lam_thi_thanh_huong@duongvanthi.edu.vn", "full_name": "Cô Lâm Thị Thanh Hương (môn Hóa học)",
     "role": "GV", "assigned_class": "ALL"},
    {"email": "bui_ngoc_diep@duongvanthi.edu.vn", "full_name": "Cô Bùi Ngọc Diệp (môn Sinh học)",
     "role": "GV", "assigned_class": "ALL"},
    {"email": "dinh_van_tuan@duongvanthi.edu.vn", "full_name": "Thầy Đinh Văn Tuấn (môn Lịch sử)",
     "role": "GV", "assigned_class": "ALL"},
    {"email": "ho_thi_bich_ngoc@duongvanthi.edu.vn", "full_name": "Cô Hồ Thị Bích Ngọc (môn Địa lý)",
     "role": "GV", "assigned_class": "ALL"},
    {"email": "le_trung_kien@duongvanthi.edu.vn", "full_name": "Thầy Lê Trung Kiên (môn GDCD)",
     "role": "GV", "assigned_class": "ALL"},
    {"email": "huynh_minh_tri@duongvanthi.edu.vn", "full_name": "Thầy Huỳnh Minh Trí (môn Tin học)",
     "role": "GV", "assigned_class": "ALL"},
    {"email": "tran_quoc_bao@duongvanthi.edu.vn", "full_name": "Thầy Trần Quốc Bảo (môn Thể dục)",
     "role": "GV", "assigned_class": "ALL"},
    {"email": "mai_van_son@duongvanthi.edu.vn", "full_name": "Thầy Mai Văn Sơn (môn Công nghệ)",
     "role": "GV", "assigned_class": "ALL"},
    {"email": "duong_thu_ha@duongvanthi.edu.vn", "full_name": "Cô Dương Thu Hà (môn Âm nhạc)",
     "role": "GV", "assigned_class": "ALL"},
    {"email": "truong_hai_yen@duongvanthi.edu.vn", "full_name": "Cô Trương Hải Yến (môn Mỹ thuật)",
     "role": "GV", "assigned_class": "ALL"},
]


# ==============================================================================
# HỌC SINH (~100): pool tên thật → username slug, chia đều 6 lớp
# ==============================================================================

STUDENT_NAME_POOL: List[str] = [
    "Nguyễn Minh Khang", "Trần Thị Mai Linh", "Lê Hoàng Phúc", "Phạm Thu Thảo",
    "Vũ Đình Khoa", "Bùi Ngọc Ánh", "Đỗ Trọng Nghĩa", "Ngô Thị Yến Nhi",
    "Hoàng Gia Huy", "Dương Thị Thanh Hằng", "Đặng Quang Vinh", "Huỳnh Như Ý",
    "Phan Văn Lộc", "Nguyễn Bảo Trâm", "Lâm Chí Cường", "Trương Thị Kim Ngân",
    "Hồ Minh Đức", "Nguyễn Thanh Tùng", "Trần Lê Mỹ Duyên", "Phạm Nhật Tân",
    "Võ Thị Hồng Phúc", "Bùi Văn Dương", "Đỗ Ngọc Diệp", "Ngô Gia Bảo",
    "Hoàng Thùy Linh", "Dương Văn Thái", "Đặng Thị Nhiên", "Huỳnh Văn Tài",
    "Phan Thị Tường Vi", "Nguyễn Hoàng Sơn", "Trần Quốc Bảo", "Lê Thị Bích Phượng",
    "Phạm Trường An", "Vũ Thanh Trúc", "Bùi Đăng Khoa", "Đỗ Thị Phương Anh",
    "Ngô Minh Quân", "Hoàng Lê Bảo Ngọc", "Dương Trúc Ly", "Đặng Nhật Minh",
    "Huỳnh Thị Ánh Dương", "Phan Đình Tùng", "Nguyễn Thị Trà My", "Trần Văn Hiếu",
    "Lê Khánh Vy", "Phạm Gia Hân", "Vũ Hữu Cường", "Bùi Mai Chi",
    "Đỗ Huy Hoàng", "Ngô Thảo Vy", "Hoàng Việt Anh", "Dương Khánh Linh",
    "Đặng Minh Quân", "Huỳnh Tấn Phát", "Phan Thanh Bình", "Nguyễn Khánh Hà",
    "Trần Hạo Nam", "Lê Thu Trang", "Phạm Văn Đạt", "Vũ Thị Hồng Nhung",
    "Bùi Thanh Tâm", "Đỗ Nhật Hà", "Ngô Quốc Hưng", "Hoàng Thị Thu Thủy",
    "Dương Đình Khánh", "Đặng Thùy Dung", "Huỳnh Ngọc Trâm", "Phan Văn Hải",
    "Nguyễn Tuấn Kiệt", "Trần Anh Tú", "Lê Văn Long", "Phạm Khánh Duy",
    "Vũ Thu Hà", "Bùi Quang Trung", "Đỗ Thị Quỳnh Anh", "Ngô Minh Triết",
    "Hoàng Bảo Trân", "Dương Thị Xuân Quỳnh", "Đặng Quốc Cường", "Huỳnh Thị Cát Tiên",
    "Phan Đăng Long", "Nguyễn Tiến Dũng", "Trần Vân Anh", "Lê Minh Trí",
    "Phạm Anh Khoa", "Vũ Thanh Hải", "Bùi Thanh Khang", "Đỗ Trung Hiếu",
    "Ngô Quang Huy", "Hoàng Kim Ngân", "Dương Trí Dũng", "Đặng Minh Thư",
    "Huỳnh Hải Đăng", "Phan Thảo Chi", "Nguyễn Xuân Trường", "Trần Hữu Phước",
    "Lê Thị Quỳnh Như", "Phạm Vân Khánh", "Vũ Nhật Quân", "Bùi Hữu Phúc",
    "Đỗ Nhật Quang", "Ngô Tường Vi",
]


def build_student_seeds(reserved: Optional[Set[str]] = None) -> List[Dict[str, str]]:
    """
    Sinh seed học sinh từ pool tên:
    - username = slug tên, dedupe với `reserved` (username/email-local đã có trong DB)
      và trong chính batch (cột username KHÔNG unique trong SQL — get_user_by_username
      lấy bản đầu → trùng là lỗi đăng nhập, phải đảm bảo duy nhất).
    - Trùng tên → đuôi số: vu_thi_hong_nhung2, vu_thi_hong_nhung3…
    - Chia đều 6 lớp theo vòng tròn (17 HS/lớp × 6 = 102).
    """
    reserved = {(r or "").strip().lower() for r in (reserved or set()) if r}
    used: Set[str] = set()
    out: List[Dict[str, str]] = []
    for i, name in enumerate(STUDENT_NAME_POOL):
        base = ascii_slug(name)
        username = base
        n = 2
        while username in reserved or username in used:
            username = f"{base}{n}"
            n += 1
        used.add(username)
        out.append({
            "username": username,
            "email": f"{username}@hs.duongvanthi.edu.vn",
            "full_name": name,
            "role": "STUDENT",
            "password": SHARED_PASSWORD,
            "assigned_class": CLASSES[i % len(CLASSES)],
        })
    return out


# ==============================================================================
# NỘI DUNG SEED (bài giảng / bài tập / học liệu / thông báo)
# ==============================================================================
# - days_ago: bài đăng cách đây bao nhiêu ngày (0 = hôm nay, rải 0–28)
# - deadline_days: hạn nộp tính từ BÂY GIỜ (None = không có hạn; số âm = đã quá hạn)
# - content: PLAIN TEXT thuần — client render qua esc()/textContent, không HTML.

POST_SEEDS: List[Dict] = [
    # ---------- BÀI TẬP (6) ----------
    {
        "post_type": "BAI_TAP", "subject": "Toán", "target_class": "ALL",
        "author": "nguyen_thi_hang@duongvanthi.edu.vn",
        "title": "Nộp bài tập: Cấp số cộng",
        "days_ago": 1, "deadline_days": 0,
        "content": (
            "Chương 3: Cấp số cộng — Toán 11.\n"
            "Cho cấp số cộng (un) có u1 = 3 và công sai d = 4.\n"
            "a) Tìm số hạng thứ 10 của cấp số cộng.\n"
            "b) Tính tổng 10 số hạng đầu tiên.\n\n"
            "Em làm bài vào vở, nhập lời giải ở trang bài tập và bấm Nộp bài trước hạn "
            "(hôm nay lúc 23:59)."
        ),
    },
    {
        "post_type": "BAI_TAP", "subject": "Ngữ văn", "target_class": "11A3",
        "author": "trinh_van_cuong@duongvanthi.edu.vn",
        "title": "Soạn bài: Chị em Thúy Kiều (trích Truyện Kiều)",
        "days_ago": 3, "deadline_days": 4,
        "content": (
            "Đọc kỹ đoạn trích Chị em Thúy Kiều trong Truyện Kiều của Nguyễn Du.\n"
            "Lập dàn ý phân tích vẻ đẹp ngoại hình - tài năng - số phận của Thúy Kiều và Thúy Vân.\n"
            "Nộp bản soạn trước giờ Văn thứ Năm tuần này."
        ),
    },
    {
        "post_type": "BAI_TAP", "subject": "Tiếng Anh", "target_class": "11A1",
        "author": "pham_minh_anh@duongvanthi.edu.vn",
        "title": "Unit 6: Reading comprehension",
        "days_ago": 2, "deadline_days": 3,
        "content": (
            "Đọc bài School life around the world (SGK trang 72) và hoàn thành 5 câu "
            "true/false cuối bài.\nNộp đáp án qua mục Bài tập về nhà trên cổng học tập."
        ),
    },
    {
        "post_type": "BAI_TAP", "subject": "Vật lý", "target_class": "11A3",
        "author": "vu_duc_thinh@duongvanthi.edu.vn",
        "title": "Bài tập chương Dòng điện không đổi",
        "days_ago": 6, "deadline_days": -2,
        "content": (
            "Làm bài 1 → 5 cuối chương Dòng điện không đổi (SGK trang 88).\n"
            "Lưu ý: hạn nộp đã qua — em nào chưa nộp xem lại và liên hệ thầy Thịnh "
            "để được chấp nhận nộp muộn."
        ),
    },
    {
        "post_type": "BAI_TAP", "subject": "Tin học", "target_class": "11A3",
        "author": "huynh_minh_tri@duongvanthi.edu.vn",
        "title": "Bài tập Tin học: Thuật toán sắp xếp",
        "days_ago": 1, "deadline_days": 5,
        "content": (
            "Viết chương trình Python thực hiện:\n"
            "1) Sắp xếp chọn (selection sort) một dãy số nguyên.\n"
            "2) Sắp xếp nổi bọt (bubble sort) cùng dãy đó.\n"
            "3) Đếm số lần so sánh của mỗi thuật toán và rút ra nhận xét.\n\n"
            "Nộp code (dán trực tiếp hoặc kèm link) trước hạn."
        ),
    },
    {
        "post_type": "BAI_TAP", "subject": "Hóa học", "target_class": "10A1",
        "author": "lam_thi_thanh_huong@duongvanthi.edu.vn",
        "title": "Luyện tập: Cân bằng phương trình hóa học",
        "days_ago": 4, "deadline_days": 1,
        "content": (
            "Cân bằng 10 phương trình hóa học trong phiếu phát cuối tiết.\n"
            "Nộp bài: chụp ảnh phiếu đã làm hoặc gõ đáp án hệ số vào trang nộp bài."
        ),
    },
    # ---------- HỌC LIỆU (4) ----------
    {
        "post_type": "HOC_LIEU", "subject": "Toán", "target_class": "ALL",
        "author": "nguyen_thi_hang@duongvanthi.edu.vn",
        "title": "Toán 11 — Tóm tắt Cấp số cộng",
        "days_ago": 7, "deadline_days": None,
        "content": (
            "1) Định nghĩa: dãy số mà kể từ số hạng thứ hai, mỗi số hạng bằng số hạng "
            "đứng ngay trước cộng với một số d không đổi (công sai).\n"
            "2) Số hạng tổng quát: un = u1 + (n - 1)d.\n"
            "3) Tổng n số hạng đầu: Sn = n(u1 + un)/2.\n"
            "4) Ví dụ: u1 = 3, d = 4 → u10 = 39; S10 = 210.\n"
            "5) Bài tập về nhà: bài 1 → 4 trang 53 SGK."
        ),
    },
    {
        "post_type": "HOC_LIEU", "subject": "Ngữ văn", "target_class": "11A3",
        "author": "trinh_van_cuong@duongvanthi.edu.vn",
        "title": "Ngữ văn 11 — Chị em Thúy Kiều (chuẩn bị đọc)",
        "days_ago": 5, "deadline_days": None,
        "content": (
            "TRƯỚC KHI ĐỌC\n"
            "Nhớ lại hoàn cảnh sáng tác của Nguyễn Du và giá trị nhân đạo trong Truyện Kiều.\n\n"
            "NỘI DUNG CẦN CHUẨN BỊ\n"
            "Đoạn trích khắc họa vẻ đẹp ngoại hình và tài năng của Thúy Kiều - Thúy Vân "
            "bằng bút pháp ước lệ, tả thần, tả tình; đồng thời gợi dấu hiệu số phận mỗi người.\n\n"
            "CÂU HỎI ĐỊNH HƯỚNG\n"
            "1) Nghệ thuật ước lệ trong 6 câu đầu có tác dụng gì?\n"
            "2) Chi tiết nào tiên đoán số phận hồng nhan bạc mệnh của Kiều?"
        ),
    },
    {
        "post_type": "HOC_LIEU", "subject": "Tiếng Anh", "target_class": "11A1",
        "author": "pham_minh_anh@duongvanthi.edu.vn",
        "title": "Tiếng Anh 11 — Reading skills: Skimming & Scanning",
        "days_ago": 4, "deadline_days": None,
        "content": (
            "SKIMMING\n"
            "Đọc nhanh toàn bài để nắm ý chính: đọc tiêu đề, câu chủ đề đầu mỗi đoạn, câu kết.\n\n"
            "SCANNING\n"
            "Tìm thông tin cụ thể (tên, số liệu, ngày tháng) - mắt quét theo từ khóa, "
            "không đọc từng từ.\n\n"
            "LUYỆN TẬP\n"
            "Đọc bài School life around the world (SGK tr.72) trong 3 phút rồi trả lời "
            "5 câu hỏi true/false ở phần Bài tập về nhà."
        ),
    },
    {
        "post_type": "HOC_LIEU", "subject": "Vật lý", "target_class": "11A3",
        "author": "vu_duc_thinh@duongvanthi.edu.vn",
        "title": "Vật lý 11 — Định luật Ohm",
        "days_ago": 10, "deadline_days": None,
        "content": (
            "ĐỊNH LUẬT OHM\n"
            "I = U/R - cường độ dòng điện chạy qua dây dẫn tỉ lệ thuận với hiệu điện thế "
            "giữa hai đầu và tỉ lệ nghịch với điện trở.\n\n"
            "MẠCH NỐI TIẾP / SONG SONG\n"
            "Nối tiếp: R = R1 + R2 + ...\n"
            "Song song: 1/R = 1/R1 + 1/R2 + ..."
        ),
    },
    # ---------- BÀI GIẢNG (3) ----------
    {
        "post_type": "BAI_GIANG", "subject": "Hóa học", "target_class": "10A1",
        "author": "lam_thi_thanh_huong@duongvanthi.edu.vn",
        "title": "Bài giảng: Liên kết ion và tính chất của hợp chất ion",
        "days_ago": 2, "deadline_days": None,
        "content": (
            "I. Liên kết ion là liên kết được hình thành bởi lực hút tĩnh điện giữa các ion "
            "mang điện tích trái dấu.\n"
            "II. Quá trình tạo liên kết ion: nguyên tử kim loại nhường electron (thành cation), "
            "nguyên tử phi kim nhận electron (thành anion).\n"
            "III. Tính chất của hợp chất ion: thường ở thể rắn, kết tinh dạng mạng tinh thể, "
            "nhiệt độ nóng chảy và nhiệt độ sôi cao, dẫn điện khi nóng chảy hoặc tan trong nước.\n"
            "IV. Ví dụ: NaCl, MgO, CaF2."
        ),
    },
    {
        "post_type": "BAI_GIANG", "subject": "Lịch sử", "target_class": "11A1",
        "author": "dinh_van_tuan@duongvanthi.edu.vn",
        "title": "Bài giảng: Chiến tranh thế giới thứ hai (1939-1945)",
        "days_ago": 3, "deadline_days": None,
        "content": (
            "1. Nguyên nhân: mâu thuẫn giữa các nước phe phát xít với các nước thắng trận "
            "trong Chiến tranh thế giới thứ nhất; khủng hoảng kinh tế 1929-1933.\n"
            "2. Diễn biến chính: chiến tranh bùng nổ 09/1939; mở rộng trên toàn thế giới "
            "từ 1941; phe đồng minh phản công và giành thắng lợi 1945.\n"
            "3. Kết quả - ý nghĩa: phe phát xít đầu hàng; nhân loại bước vào thời kỳ mới; "
            "liên hợp quốc thành lập."
        ),
    },
    {
        "post_type": "BAI_GIANG", "subject": "Địa lý", "target_class": "10A2",
        "author": "ho_thi_bich_ngoc@duongvanthi.edu.vn",
        "title": "Bài giảng: Bản đồ và lịch sử phát triển bản đồ",
        "days_ago": 5, "deadline_days": None,
        "content": (
            "1. Khái niệm bản đồ: hình ảnh thu nhỏ, khái quát của bề mặt Trái Đất "
            "hoặc một vùng lãnh thổ trên mặt phẳng theo phép chiếu bản đồ.\n"
            "2. Lịch sử phát triển: từ bản đồ đất sét của người Babylon đến bản đồ in "
            "mực đen thế kỷ 15 và bản đồ số ngày nay.\n"
            "3. Các yếu tố bản đồ: khung bản đồ, nội dung bản đồ, phụ chú bản đồ, "
            "hệ thống ký hiệu, phong cách thể hiện."
        ),
    },
    # ---------- THÔNG BÁO (5) ----------
    {
        "post_type": "THONG_BAO", "subject": "", "target_class": "ALL",
        "author": "bgh@duongvanthi.edu.vn",
        "title": "Lịch thi học kỳ I năm học 2026-2027",
        "days_ago": 1, "deadline_days": None,
        "content": (
            "Kính gửi thầy cô và toàn thể học sinh,\n"
            "Học kỳ I kết thúc ngày 12/12/2026. Kỳ thi học kỳ I diễn ra từ 15/12 đến 19/12/2026.\n"
            "Lịch thi chi tiết từng lớp được GVCN thông báo trên lớp và cập nhật tại mục Thông báo.\n"
            "Các em ôn tập nghiêm túc, không mang tài liệu vào phòng thi."
        ),
    },
    {
        "post_type": "THONG_BAO", "subject": "", "target_class": "ALL",
        "author": "gv11a1@duongvanthi.edu.vn",
        "title": "Họp phụ huynh học kỳ I",
        "days_ago": 3, "deadline_days": 8,
        "content": (
            "Họp phụ huynh học sinh giữa học kỳ I: 08:00 thứ Bảy tuần tới, tại hội trường trường.\n"
            "Chương trình: công bố kết quả giữa kỳ, kế hoạch thi học kỳ I, trao đổi biện pháp "
            "phối hợp gia đình - nhà trường.\n"
            "Quý phụ huynh đăng ký tham dự qua GVCN trước ngày họp."
        ),
    },
    {
        "post_type": "THONG_BAO", "subject": "", "target_class": "11A3",
        "author": "gv11a3@duongvanthi.edu.vn",
        "title": "Khám sức khỏe định kỳ khối 11",
        "days_ago": 12, "deadline_days": None,
        "content": (
            "Toàn bộ học sinh khối 11 được khám sức khỏe định kỳ vào sáng thứ Tư tuần này "
            "tại phòng y tế trường.\n"
            "Các em mang theo sổ theo dõi sức khỏe, mặc đồng phục thể dục."
        ),
    },
    {
        "post_type": "THONG_BAO", "subject": "", "target_class": "12A1",
        "author": "gv12a1@duongvanthi.edu.vn",
        "title": "Tập huấn thủ tục dự thi tốt nghiệp THPT",
        "days_ago": 6, "deadline_days": None,
        "content": (
            "Học sinh khối 12 dự buổi tập huấn thủ tục dự thi tốt nghiệp THPT năm 2027: "
            "14:00 thứ Sáu, tại hội trường.\n"
            "Nội dung: quy chế thi, cách đi phiếu trả lời trắc nghiệm, các lỗi khiến bài thi bị hủy.\n"
            "Buổi tập huấn bắt buộc - GVCN điểm danh đầu giờ."
        ),
    },
    {
        "post_type": "THONG_BAO", "subject": "", "target_class": "ALL",
        "author": "huynh_minh_tri@duongvanthi.edu.vn",
        "title": "Tuyển thành viên đội Tin học trẻ năm học 2026-2027",
        "days_ago": 0, "deadline_days": 10,
        "content": (
            "Nhà trường tuyển thành viên đội Tin học trẻ tham gia hội thi cấp quận và thành phố.\n"
            "Đối tượng: học sinh các khối yêu thích lập trình, thiết kế web, xử lý dữ liệu.\n"
            "Đăng ký với thầy Minh Trí (tổ Tin học) trước 10 ngày kể từ hôm nay, "
            "hoặc nhắn tin vào nhóm lớp."
        ),
    },
]


# ==============================================================================
# SELF-TEST — chạy LÚC IMPORT, lệch → ImportError (dừng seed sớm, không im lặng)
# ==============================================================================

def assert_ascii_safe() -> None:
    """Kiểm chứng bảng ký tự + mọi dữ liệu seed khớp charset [a-z0-9_.@-]."""
    # 1. Bảng chữ Việt map đủ (mẫu pangram-style từng nhóm ký tự)
    samples = [
        ("Đỗ Thị Hà", "do_thi_ha"),
        ("Nguyễn Thị Ơn", "nguyen_thi_on"),
        ("Trần Đăng Ước", "tran_dang_uoc"),
        ("Lê Ấm Ân", "le_am_an"),
        ("Phạm Đình Ếch", "pham_dinh_ech"),
        ("Vũ Quỳnh Điền", "vu_quynh_dien"),
    ]
    for name, expected in samples:
        got = ascii_slug(name)
        assert got == expected, f"ascii_slug lệch bảng: {name!r} → {got!r} (kỳ vọng {expected!r})"

    # 2. Mọi username/email học sinh sinh ra phải khớp charset
    for s in build_student_seeds(reserved={"nguyenvanan", "tran_thi_binh", "le_bao_chau"}):
        assert _ASCII_OK.match(s["username"]), f"Username lệch charset: {s['username']!r}"
        assert _ASCII_OK.match(s["email"]), f"Email lệch charset: {s['email']!r}"

    # 3. Mọi email GV phải khớp charset + role/assigned_class hợp lệ
    valid_roles = {"GVCN", "GV"}
    for t in TEACHER_SEEDS:
        local = t["email"].split("@")[0]
        assert _ASCII_OK.match(t["email"]), f"Email GV lệch charset: {t['email']!r}"
        assert ascii_slug(t["full_name"]), f"Không slug được tên GV: {t['full_name']!r}"
        assert t["role"] in valid_roles, f"Role lạ: {t['role']!r}"
        assert t["assigned_class"] in CLASSES + ["ALL"], f"Lớp lạ: {t['assigned_class']!r}"

    # 4. Mọi bài seed phải hợp lệ (type / lớp / tác giả tồn tại / ngày rải 0-28)
    valid_types = {"BAI_GIANG", "BAI_TAP", "THONG_BAO", "HOC_LIEU"}
    # Tác giả = GV/GVCN trong seed mới + tài khoản cũ đã có trong database.py
    valid_authors = (
        {t["email"] for t in TEACHER_SEEDS}
        | {"bgh@duongvanthi.edu.vn",
           "gv10a1@duongvanthi.edu.vn", "gv11a3@duongvanthi.edu.vn"}
    )
    for p in POST_SEEDS:
        assert p["post_type"] in valid_types, f"Post type lạ: {p['post_type']!r}"
        assert p["target_class"] in CLASSES + ["ALL"], f"target_class lạ: {p['target_class']!r}"
        assert p["author"] in valid_authors, f"Tác giả không tồn tại trong seed: {p['author']!r}"
        assert 0 <= p["days_ago"] <= 28, f"days_ago ngoài 0-28: {p['days_ago']!r}"
        assert p.get("deadline_days") is None or isinstance(p["deadline_days"], int)


# Chạy ngay khi import — có ký tự lạ là module không load được (bài học regex/CJK)
assert_ascii_safe()
