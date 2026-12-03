# -*- coding: utf-8 -*-
"""
SSOT bộ câu hỏi khảo sát STEG-SHIELD — bản 03/12/2026 (chuẩn IEEE/APA).

MỌI text ở đây nhập NGUYÊN VĂN từ:
  khao-sat/BO_CAU_HOI_HS_GOOGLE_FORM.md
  khao-sat/BO_CAU_HOI_GV_GOOGLE_FORM.md
Không sửa chữ, không thêm bớt dấu — script chấm (stats.py) và file export
(SPSS/R) đều đọc theo đúng chuỗi option trong file này.

Mã câu SPSS-safe (chỉ A-Z, 0-9, gạch dưới) — dùng làm tên biến trong .sav/.csv/.sps.

GV_CONFIRM_MESSAGE là DERIVED (file GV gốc không có confirmation message) —
soạn theo khung HS message, vẫn nhắc hotline 111; đã đánh dấu ở comment.
"""
from __future__ import annotations

from typing import Any

FORM_VERSION = "03/12"

# ---------------------------------------------------------------------------
# Constants scoring — khớp tong_hop_khao_sat.py (không gõ lại chuỗi ở stats.py)
# ---------------------------------------------------------------------------
WILLING_SET = {"Tôi sẽ gửi ngay", "Cân nhắc"}
CHUA_TUNG = "Chưa từng"
CONG_TUAN_SET = {"Gần như mỗi ngày", "Vài lần một tuần"}
GV_ZERO_TIN_HIEU = "Không nhận được tín hiệu nào"

# ---------------------------------------------------------------------------
# Consent / trigger warning / confirm message — NGUYÊN VĂN
# ---------------------------------------------------------------------------
HS_CONSENT = (
    "Khảo sát ẩn danh của dự án STEG-SHIELD — không thu email, không lưu danh tính, "
    "không có câu nào nhận dạng cá nhân. Em trả lời thẳng thắn, kết quả chỉ dùng "
    "thống kê chung cho toàn trường. Việc tham gia là hoàn toàn tự nguyện — em có thể "
    "bỏ qua bất kỳ câu nào hoặc dừng lại bất cứ lúc nào mà không ảnh hưởng gì."
)
HS_TRIGGER_WARNING = (
    "Lưu ý nội dung: khảo sát có nhắc đến tình huống bạo lực học đường. "
    "Nếu em thấy không thoải mái, em không cần trả lời phần đó."
)
HS_CONFIRM_MESSAGE = (
    "Cảm ơn em đã tham gia khảo sát. Nếu em hoặc bạn bè em đang gặp áp lực hoặc bị "
    "bạo lực học đường và cần được hỗ trợ ngay, hãy liên hệ Phòng Tham vấn tâm lý của "
    "trường (phòng ___, SĐT ___) hoặc gọi **Tổng đài Quốc gia Bảo vệ Trẻ em 111** "
    "(hoạt động 24/7, miễn phí). Em không đơn độc — chia sẻ với người lớn là hành động dũng cảm."
)
GV_CONSENT = (
    "Khảo sát ẩn danh dành cho giáo viên — phục vụ dự án STEG-SHIELD (hệ thống tiếp nhận "
    "báo cáo bạo lực học đường). Không thu email, không nhận dạng cá nhân, kết quả chỉ dùng "
    "thống kê chung. Việc tham gia là tự nguyện — thầy/cô có thể bỏ qua bất kỳ câu nào."
)
# DERIVED — file GV gốc không có confirmation message; soạn theo khung HS message
# (vẫn nhắc hotline 111 + phòng tham vấn placeholder). Sửa tại đây nếu BGH yêu cầu.
GV_CONFIRM_MESSAGE = (
    "Cảm ơn thầy/cô đã tham gia khảo sát. Nếu thầy/cô cần hỗ trợ xử lý một tình huống "
    "bạo lực học đường, hãy liên hệ Phòng Tham vấn tâm lý của trường (phòng ___, SĐT ___) "
    "hoặc gọi **Tổng đài Quốc gia Bảo vệ Trẻ em 111** (hoạt động 24/7, miễn phí). "
    "Phiếu của thầy/cô đã được ghi nhận và chỉ dùng cho thống kê chung."
)

MAX_FREETEXT_LEN = 2000

_H = lambda **kw: kw  # noqa: E731 — gọn khi khai báo

# ---------------------------------------------------------------------------
# 11 câu HỌC SINH
# ---------------------------------------------------------------------------
HS_QUESTIONS = [
    _H(code="HS01_KHOI", role="hs", type="single", required=True, scoring=None,
       text="Em đang học khối nào?",
       options=["Khối 10", "Khối 11", "Khối 12"]),
    _H(code="HS02_CONG", role="hs", type="single", required=True, scoring="cong_tuan",
       text="Em truy cập cổng học tập của trường (trang web/e-learning mà trường phát bài tập) "
            "thường xuyên như thế nào?",
       options=["Gần như mỗi ngày", "Vài lần một tuần", "Vài lần một tháng",
                "Gần như không bao giờ", "Em không biết cổng học tập là gì"]),
    _H(code="HS03_CHUNG", role="hs", type="single", required=True, scoring="chung_kien",
       text="Trong 12 tháng qua, em từng chứng kiến bạo lực học đường (đánh nhau, tẩy chay, "
            "nói xấu, đe dọa, bêu rếu trên mạng...) xảy ra ở trường chưa?",
       options=["Chưa từng", "1–2 lần", "3–5 lần", "Nhiều hơn 5 lần"]),
    _H(code="HS04_FORM", role="hs", type="single", required=True, scoring="willing",
       text="Nếu em chứng kiến hoặc gặp bạo lực học đường, em sẽ báo qua Google Form ẩn danh của trường",
       options=["Tôi sẽ gửi ngay", "Cân nhắc", "Có thể không gửi", "Chắc chắn không gửi"]),
    _H(code="HS05_KENH", role="hs", type="single", required=True, scoring="willing",
       text="Nếu trường có một kênh ẩn giấu trong cổng học tập (màn hình chỉ hiển thị nội dung "
            "bài tập, nội dung báo cáo được mã hóa ngay trên thiết bị của em trước khi gửi đi, "
            "hệ thống không lưu thông tin nhận dạng người gửi), em sẽ báo",
       options=["Tôi sẽ gửi ngay", "Cân nhắc", "Có thể không gửi", "Chắc chắn không gửi"]),
    _H(code="HS06_TIN", role="hs", type="likert5", required=True, scoring="likert",
       text='"Tôi tin nội dung báo cáo qua kênh ẩn đó sẽ không bao giờ bị lộ."',
       options=["Hoàn toàn đồng ý", "Đồng ý", "Trung lập", "Không đồng ý", "Hoàn toàn không đồng ý"]),
    _H(code="HS07_SO", role="hs", type="single", required=True, scoring=None,
       text="Nguyên nhân lớn nhất khiến em không báo bạo lực học đường là gì?",
       options=["Sợ bị phát hiện khi đang gửi", "Sợ nội dung bị lộ",
                "Sợ bị trả thù sau khi nhà trường xử lý", "Nghĩ báo cũng vô ích",
                "Không gặp trường hợp nào"]),
    _H(code="HS08_LO", role="hs", type="single", required=True, scoring=None,
       text="Điều em lo lớn nhất khi dùng một kênh báo cáo mới là gì?",
       options=["Sợ ai đó nhìn thấy màn hình khi em đang gõ", "Sợ máy bị mượn/giật để kiểm tra",
                "Sợ nội dung bị admin đọc", "Sợ bị truy tìm qua mạng/wifi của trường", "Không lo gì"]),
    _H(code="HS09_PANIC", role="hs", type="likert5", required=True, scoring="likert",
       text="Kênh có chế độ thoát hiểm: khi em cảm thấy máy sắp bị người khác mượn hoặc kiểm tra, "
            "màn hình chuyển ngay sang trang bài tập và nội dung báo cáo đã gửi bị giấu đi. "
            "Em đánh giá mức độ cần thiết của chế độ này:",
       options=["Rất cần thiết", "Cần thiết", "Bình thường", "Ít cần thiết", "Hoàn toàn không cần thiết"]),
    _H(code="HS10_MAM", role="hs", type="likert5", required=True, scoring="likert",
       text="Nếu kênh đủ an toàn, em có sẵn sàng báo những tín hiệu CHƯA thành sự việc nghiêm trọng "
            "(bạn bị cả lớp nói xấu, bị cô lập, nhận tin nhắn đe dọa) để nhà trường ngăn từ sớm không?",
       options=["Chắc chắn sẵn sàng", "Sẵn sàng", "Phân vân", "Không sẵn sàng", "Chắc chắn không sẵn sàng"]),
    _H(code="HS11_GOPY", role="hs", type="freetext", required=False, scoring=None,
       text="Em muốn kênh báo cáo có thêm gì? (câu trả lời ngắn gọn, không bắt buộc)",
       options=[]),
]

# ---------------------------------------------------------------------------
# 10 câu GIÁO VIÊN
# ---------------------------------------------------------------------------
GV_QUESTIONS = [
    _H(code="GV01_VITRI", role="gv", type="single", required=True, scoring=None,
       text="Vị trí công tác của thầy/cô:",
       options=["GVCN", "Giáo viên bộ môn", "Ban giám hiệu", "Tổ tư vấn tâm lý học đường", "Khác"]),
    _H(code="GV02_TINHIEU", role="gv", type="single", required=True, scoring="zero_tin_hieu",
       text="Trong năm học qua, thầy/cô nhận được bao nhiêu tín hiệu về bạo lực học đường "
            "(từ học sinh, phụ huynh, đồng nghiệp)?",
       options=["Không nhận được tín hiệu nào", "1–2 tín hiệu", "3–5 tín hiệu", "Nhiều hơn 5 tín hiệu"]),
    _H(code="GV03_KENH", role="gv", type="multiselect", required=True, scoring=None,
       text="Hiện nay thông tin về bạo lực học đường chủ yếu đến với thầy/cô qua những kênh nào? (chọn nhiều)",
       options=["Học sinh trực tiếp trình bày", "Giáo viên khác chuyển", "Phụ huynh phản ánh",
                "Bạn học kể lại", "Giám thị/nhật ký lớp ghi nhận",
                "Gần như không có tín hiệu nào đến trước khi sự việc bùng ra"]),
    _H(code="GV04_KHO", role="gv", type="single", required=True, scoring=None,
       text="Khi xử lý một vụ việc, thầy/cô gặp khó khăn lớn nhất ở đâu?",
       options=["Khó phân định mức độ nghiêm trọng theo Nghị định 80/2017",
                "Không biết xử lý mà không lộ người cung cấp thông tin",
                "Thiếu thời gian trong chương trình dạy học",
                "Thiếu chứng cứ/bằng chứng cụ thể", "Không gặp khó khăn đáng kể"]),
    _H(code="GV05_THOIGIAN", role="gv", type="single", required=True, scoring=None,
       text="Theo thầy/cô, khoảng thời gian từ khi có tín hiệu đầu tiên đến khi nhà trường "
            "có hành động cụ thể thường là bao lâu?",
       options=["Trong 24 giờ", "1–3 ngày", "Hơn 1 tuần",
                "Không nhớ/đa số vụ không có hành động rõ ràng"]),
    _H(code="GV06_TINAI", role="gv", type="likert5", required=True, scoring="likert",
       text="Nếu có hệ thống tự động phân loại mức độ 0–4 theo Nghị định 80/2017 và đếm ngược "
            "thời hạn xử lý cho từng báo cáo, thầy/cô tin nó giúp giảm thời gian và nhầm lẫn trong xử lý?",
       options=["Hoàn toàn tin", "Tin", "Trung lập", "Không tin", "Hoàn toàn không tin"]),
    _H(code="GV07_READY", role="gv", type="likert5", required=True, scoring="likert",
       text="Nếu hệ thống được thiết kế để (1) chỉ nhận báo cáo từ học sinh trong trường qua "
            "mã bảo mật, (2) ghi nhật ký kiểm tra mỗi lần có người xem nội dung, thầy/cô đánh giá "
            "mức độ sẵn sàng xử lý báo cáo ẨN DANH (không biết ai gửi):",
       options=["Rất sẵn sàng", "Sẵn sàng (nếu có quy trình rõ ràng kèm theo)", "Phân vân",
                "Chưa sẵn sàng", "Không sẵn sàng"]),
    _H(code="GV08_LONGAI", role="gv", type="single", required=True, scoring=None,
       text="Lo ngại lớn nhất của thầy/cô khi trường đưa hệ thống tiếp nhận ẩn danh vào áp dụng:",
       options=["Bị lạm dụng để báo cáo giả/vu khống", "Trách nhiệm pháp lý khi lưu dữ liệu học sinh",
                "Dư luận phụ huynh", "Học sinh sẽ lạm dụng gửi tràn lan", "Không có lo ngại đáng kể"]),
    _H(code="GV09_CAN", role="gv", type="likert5", required=True, scoring="likert",
       text="Thầy/cô đánh giá mức độ cần thiết của một kênh tiếp nhận ẩn danh cho bạo lực học đường tại trường:",
       options=["Rất cần", "Cần", "Bình thường", "Không cần", "Hoàn toàn không cần"]),
    _H(code="GV10_GOPY", role="gv", type="freetext", required=False, scoring=None,
       text="Góp ý thêm cho dự án (không bắt buộc)",
       options=[]),
]

ALL_QUESTIONS = HS_QUESTIONS + GV_QUESTIONS
_BY_CODE = {q["code"]: q for q in ALL_QUESTIONS}

ROLE_META = {
    "hs": {"consent": HS_CONSENT, "trigger_warning": HS_TRIGGER_WARNING,
           "confirm_message": HS_CONFIRM_MESSAGE},
    "gv": {"consent": GV_CONSENT, "trigger_warning": None,
           "confirm_message": GV_CONFIRM_MESSAGE},
}


def questions_for(role: str) -> dict:
    """Payload public cho GET /api/survey/questions — câu + consent + message."""
    if role not in ROLE_META:
        raise ValueError(f"role phải là 'hs' hoặc 'gv', nhận được: {role!r}")
    return {
        "role": role,
        "form_version": FORM_VERSION,
        **ROLE_META[role],
        "questions": [
            {"code": q["code"], "text": q["text"], "type": q["type"],
             "options": list(q["options"]), "required": q["required"]}
            for q in ALL_QUESTIONS if q["role"] == role
        ],
    }


def likert_mapping(q: dict) -> dict[str, int]:
    """Thang điểm 5→1 theo thứ tự option (option đầu = 5). Câu likert5 mới dùng."""
    return {opt: 5 - i for i, opt in enumerate(q["options"])}


def validate_answers(role: str, answers: Any) -> tuple[bool, dict]:
    """Kiểm tra payload nộp phiếu. Trả về (ok, lỗi) — lỗi gồm 'missing' và 'invalid'.

    Quy tắc:
      - Mã lạ → invalid (bắt lỗi chính tả phía client, tránh rác vào DB).
      - Câu bắt buộc phải có giá trị không rỗng (multiselect: list ≥ 1 phần tử).
      - Option phải khớp ĐÚNG chuỗi trong config; multiselect phải là list.
      - Freetext ≤ MAX_FREETEXT_LEN ký tự, không bắt buộc.
    """
    invalid: dict[str, str] = {}
    missing: list[str] = []
    if not isinstance(answers, dict):
        return False, {"missing": ["(toàn bộ)"], "invalid": {"_": "answers phải là object"}}
    expected = [q for q in ALL_QUESTIONS if q["role"] == role]
    expected_codes = {q["code"] for q in expected}
    # Mã lạ (không thuộc bộ câu của role này) → từ chối
    for code in answers:
        if code not in expected_codes:
            invalid[code] = "không phải mã câu của bộ khảo sát này"
    for q in expected:
        code = q["code"]
        if code not in answers:
            if q["required"]:
                missing.append(code)
            continue
        val = answers[code]
        if q["type"] == "freetext":
            if val is None:
                continue
            if not isinstance(val, str):
                invalid[code] = "phải là chuỗi ký tự"
            elif len(val) > MAX_FREETEXT_LEN:
                invalid[code] = f"tối đa {MAX_FREETEXT_LEN} ký tự"
        elif q["type"] == "multiselect":
            if not isinstance(val, list) or not all(isinstance(v, str) for v in val):
                invalid[code] = "phải là danh sách lựa chọn"
                continue
            bad = [v for v in val if v not in q["options"]]
            if bad:
                invalid[code] = "lựa chọn không hợp lệ: " + "; ".join(bad)
            elif q["required"] and not val:
                missing.append(code)
        else:  # single | likert5
            if not isinstance(val, str):
                invalid[code] = "phải là chuỗi lựa chọn"
            elif not val.strip():
                if q["required"]:
                    missing.append(code)
            elif val not in q["options"]:
                invalid[code] = f"không phải lựa chọn hợp lệ: {val}"
    ok = not missing and not invalid
    return ok, {"missing": missing, "invalid": invalid}
