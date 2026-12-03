# -*- coding: utf-8 -*-
"""
Test SSOT bộ câu hỏi: số câu, mã unique, loại câu, options nguyên văn,
verbatim hotspot (hotline 111, tự nguyện), validate_answers đủ nhánh.
"""
import pytest

from backend.survey_config import (
    GV_QUESTIONS,
    HS_QUESTIONS,
    GV_CONFIRM_MESSAGE,
    HS_CONFIRM_MESSAGE,
    HS_CONSENT,
    GV_CONSENT,
    HS_TRIGGER_WARNING,
    ALL_QUESTIONS,
    likert_mapping,
    questions_for,
    validate_answers,
)

from conftest import gv_payload, hs_payload


def test_so_cau_11_hs_10_gv():
    assert len(HS_QUESTIONS) == 11
    assert len(GV_QUESTIONS) == 10
    assert len(ALL_QUESTIONS) == 21


def test_ma_cau_unique_va_spss_safe():
    codes = [q["code"] for q in ALL_QUESTIONS]
    assert len(codes) == len(set(codes)), "mã câu bị trùng"
    for c in codes:
        assert c.replace("_", "").isalnum(), f"mã {c} không SPSS-safe"


def test_danh_sach_ma_dung_theo_ke_hoach():
    assert [q["code"] for q in HS_QUESTIONS] == [
        "HS01_KHOI", "HS02_CONG", "HS03_CHUNG", "HS04_FORM", "HS05_KENH",
        "HS06_TIN", "HS07_SO", "HS08_LO", "HS09_PANIC", "HS10_MAM", "HS11_GOPY"]
    assert [q["code"] for q in GV_QUESTIONS] == [
        "GV01_VITRI", "GV02_TINHIEU", "GV03_KENH", "GV04_KHO", "GV05_THOIGIAN",
        "GV06_TINAI", "GV07_READY", "GV08_LONGAI", "GV09_CAN", "GV10_GOPY"]


def test_gv03_multiselect_6_lua_chon():
    gv03 = next(q for q in GV_QUESTIONS if q["code"] == "GV03_KENH")
    assert gv03["type"] == "multiselect"
    assert len(gv03["options"]) == 6


def test_hs04_hs05_giong_nhau_options():
    """2 cánh A/B phải khác nhau chỉ ở phần MÔ TẢ kênh — options phải giống hệt."""
    q4 = next(q for q in HS_QUESTIONS if q["code"] == "HS04_FORM")
    q5 = next(q for q in HS_QUESTIONS if q["code"] == "HS05_KENH")
    assert q4["options"] == q5["options"]
    assert q4["text"] != q5["text"]


def test_moi_likert5_du_5_lua_chon():
    for q in ALL_QUESTIONS:
        if q["type"] == "likert5":
            assert len(q["options"]) == 5, f'{q["code"]} thiếu 5 mức'
            assert len(set(q["options"])) == 5


def test_freetext_khong_bat_buoc_va_2_cau_gopy():
    for code in ("HS11_GOPY", "GV10_GOPY"):
        q = next(q for q in ALL_QUESTIONS if q["code"] == code)
        assert q["type"] == "freetext"
        assert q["required"] is False
    required = {q["code"] for q in ALL_QUESTIONS if q["required"]}
    assert {"HS11_GOPY", "GV10_GOPY"}.isdisjoint(required)


def test_verbatim_hotspot():
    """Chuỗi bắt buộc phải còn nguyên (audit có thể hỏi lại bất cứ lúc nào)."""
    assert "Tổng đài Quốc gia Bảo vệ Trẻ em 111" in HS_CONFIRM_MESSAGE
    assert "Tổng đài Quốc gia Bảo vệ Trẻ em 111" in GV_CONFIRM_MESSAGE
    assert "hoàn toàn tự nguyện" in HS_CONSENT
    assert "bạo lực học đường" in HS_TRIGGER_WARNING
    assert "Phòng Tham vấn" in HS_CONFIRM_MESSAGE  # placeholder phòng + SĐT
    assert "SĐT ___" in HS_CONFIRM_MESSAGE


def test_questions_for_payload_day_du():
    payload = questions_for("hs")
    assert payload["role"] == "hs"
    assert payload["consent"] == HS_CONSENT
    assert payload["trigger_warning"] == HS_TRIGGER_WARNING
    assert payload["confirm_message"] == HS_CONFIRM_MESSAGE
    assert len(payload["questions"]) == 11
    gvp = questions_for("gv")
    assert gvp["trigger_warning"] is None
    assert len(gvp["questions"]) == 10
    with pytest.raises(ValueError):
        questions_for("bg")


def test_likert_mapping_5_den_1():
    q = next(q for q in HS_QUESTIONS if q["code"] == "HS06_TIN")
    m = likert_mapping(q)
    assert m[q["options"][0]] == 5
    assert m[q["options"][-1]] == 1
    assert sorted(m.values(), reverse=True) == [5, 4, 3, 2, 1]


# ---------------------------------------------------------------------------
# validate_answers
# ---------------------------------------------------------------------------
def test_validate_payload_hop_le():
    ok, errors = validate_answers("hs", hs_payload()["answers"])
    assert ok is True and errors == {"missing": [], "invalid": {}}
    ok, errors = validate_answers("gv", gv_payload()["answers"])
    assert ok is True and errors == {"missing": [], "invalid": {}}


def test_validate_thieu_cau_bat_buoc():
    answers = hs_payload()["answers"]
    del answers["HS04_FORM"]
    answers["HS06_TIN"] = "  "  # chỉ whitespace = thiếu
    ok, errors = validate_answers("hs", answers)
    assert ok is False
    assert "HS04_FORM" in errors["missing"] and "HS06_TIN" in errors["missing"]


def test_validate_option_sai_chuoi():
    answers = hs_payload(HS03_CHUNG="Từng rồi")["answers"]
    ok, errors = validate_answers("hs", answers)
    assert ok is False and "HS03_CHUNG" in errors["invalid"]


def test_validate_multiselect_phai_la_list():
    answers = gv_payload(GV03_KENH="Học sinh trực tiếp trình bày")["answers"]
    ok, errors = validate_answers("gv", answers)
    assert ok is False and "GV03_KENH" in errors["invalid"]
    ok, _ = validate_answers("gv", gv_payload(GV03_KENH=[])["answers"])
    assert ok is False  # bắt buộc → list rỗng = missing


def test_validate_ma_la_va_sai_role():
    answers = hs_payload(HS99_TUDY="gì đó")["answers"]
    ok, errors = validate_answers("hs", answers)
    assert ok is False and "HS99_TUDY" in errors["invalid"]
    # phiếu GV nộp mã HS → mã lạ
    ok, errors = validate_answers("gv", hs_payload()["answers"])
    assert ok is False and any(c.startswith("HS") for c in errors["invalid"])


def test_validate_freetext_gioi_han_2000():
    ok, errors = validate_answers("hs", hs_payload(HS11_GOPY="x" * 2001)["answers"])
    assert ok is False and "HS11_GOPY" in errors["invalid"]
    ok, errors = validate_answers("hs", hs_payload(HS11_GOPY="x" * 2000)["answers"])
    assert ok is True


def test_validate_answers_khong_phai_dict():
    ok, errors = validate_answers("hs", "hack")
    assert ok is False
