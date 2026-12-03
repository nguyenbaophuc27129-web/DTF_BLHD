# -*- coding: utf-8 -*-
"""
Test stats — MỌI số assert TÍNH RA từ seed tay ghi rõ ở docstring từng test.
Seed 10 HS + 4 GV với phân bố biết trước; timeline test mapping 18:00 UTC
→ bucket ngày hôm sau theo UTC+7.
"""
import math
from datetime import datetime, timezone

from backend.stats import (
    compute_stats,
    crosstab_khoi_delta,
    distribution,
    likert_mean_sd,
    multiselect_distribution,
    normalize_0_100,
    pct_positive_headline,
    pct_subset,
    timeline,
    ty_le_san_sang,
)
from backend.survey_config import (
    CHUA_TUNG,
    CONG_TUAN_SET,
    GV_QUESTIONS,
    HS_QUESTIONS,
    likert_mapping,
)

from conftest import gv_payload, hs_payload, seed_responses

G, C_, X, K = ("Tôi sẽ gửi ngay", "Cân nhắc", "Có thể không gửi", "Chắc chắn không gửi")
DONGY, TRUNGLAP = "Đồng ý", "Trung lập"


def _hs_seed() -> list[dict]:
    """10 phiếu HS — bảng phân bố giải thích từng con số kỳ vọng (bản in test)."""
    khoi = ["Khối 10"] * 4 + ["Khối 11"] * 3 + ["Khối 12"] * 3
    # idx0-3 (K10) all willing · idx4-6 (K11) 2/3 willing · idx7-9 (K12) 2/3 willing
    hs04 = [G] * 4 + [G, G, K] + [G, C_, X]     # willing 8/10 → p1 = 80.0
    hs05 = [G] * 7 + [C_, C_] + [K]             # willing 9/10 → p2 = 90.0 (delta 10)
    hs02 = (["Gần như mỗi ngày"] * 3 + ["Vài lần một tuần"] * 3    # cong_tuan 6/10 = 60
            + ["Vài lần một tháng"] * 4)
    hs03 = ["1–2 lần"] * 7 + [CHUA_TUNG] * 3    # chứng kiến 7/10 = 70
    hs06 = [DONGY] * 4 + [TRUNGLAP] * 6         # mean (4*4+3*6)/10 = 3.4 → norm 60
    hs09 = ["Rất cần thiết"] * 4 + ["Cần thiết"] * 4 + ["Bình thường"] * 2  # top2 80
    hs10 = ["Chắc chắn sẵn sàng"] * 4 + ["Sẵn sàng"] * 3 + ["Phân vân"] * 3  # top2 70
    rows = []
    for i in range(10):
        a = hs_payload(
            HS01_KHOI=khoi[i], HS02_CONG=hs02[i], HS03_CHUNG=hs03[i],
            HS04_FORM=hs04[i], HS05_KENH=hs05[i], HS06_TIN=hs06[i],
            HS09_PANIC=hs09[i], HS10_MAM=hs10[i],
            HS07_SO="Sợ nội dung bị lộ", HS08_LO="Không lo gì",
            HS11_GOPY=f"gop y {i}" if i < 2 else "",
        )["answers"]
        rows.append({"role": "hs", "answers": a,
                     "created_at": datetime(2026, 12, 2, 2, 0, 0)})
    return rows


def _gv_seed() -> list[dict]:
    """4 phiếu GV — zero 2/4 = 50 · ready top2 3/4 = 75 · can top2 3/4 = 75."""
    gv02 = ["Không nhận được tín hiệu nào", "1–2 tín hiệu",
            "Không nhận được tín hiệu nào", "1–2 tín hiệu"]
    gv07 = ["Rất sẵn sàng", "Sẵn sàng (nếu có quy trình rõ ràng kèm theo)",
            "Rất sẵn sàng", "Phân vân"]
    gv09 = ["Rất cần", "Cần", "Rất cần", "Không cần"]
    gv03 = [["Học sinh trực tiếp trình bày", "Bạn học kể lại"],
            ["Học sinh trực tiếp trình bày"],
            ["Phụ huynh phản ánh", "Bạn học kể lại"],
            ["Bạn học kể lại"]]
    rows = []
    for i in range(4):
        a = gv_payload(
            GV01_VITRI="GVCN", GV02_TINHIEU=gv02[i], GV03_KENH=gv03[i],
            GV04_KHO="Thiếu thời gian trong chương trình dạy học",
            GV05_THOIGIAN="Hơn 1 tuần", GV06_TINAI="Tin",
            GV07_READY=gv07[i], GV08_LONGAI="Không có lo ngại đáng kể",
            GV09_CAN=gv09[i], GV10_GOPY="",
        )["answers"]
        # 18:00 UTC ngày 02/12 → 01:00 ngày 03/12 theo UTC+7 (test bucket ngày VN)
        rows.append({"role": "gv", "answers": a,
                     "created_at": datetime(2026, 12, 2, 18, 0, 0)})
    return rows


# ---------------------------------------------------------------------------
# Hàm nhỏ — test riêng từng khối toán học (port từ tong_hop_khao_sat.py)
# ---------------------------------------------------------------------------
def test_ty_le_san_sang_willing():
    assert ty_le_san_sang([]) == (None, 0)
    assert ty_le_san_sang([G, C_, X, K, G]) == (60.0, 5)
    assert ty_le_san_sang(["câu lạ"]) == (0.0, 1)


def test_likert_mean_sd_sd_mau_n_tru_1():
    q6 = next(q for q in HS_QUESTIONS if q["code"] == "HS06_TIN")
    mapping = likert_mapping(q6)
    vals = ["Hoàn toàn đồng ý", "Hoàn toàn không đồng ý"]  # 5, 1
    ms = likert_mean_sd(vals, mapping)
    assert ms["mean"] == 3.0
    assert ms["n"] == 2
    # SD mẫu: sqrt(((5-3)^2 + (1-3)^2) / 1) = sqrt(8)
    assert math.isclose(ms["sd"], math.sqrt(8.0))
    assert likert_mean_sd([], mapping) is None


def test_normalize_0_100():
    assert math.isclose(normalize_0_100(1), 0.0)
    assert math.isclose(normalize_0_100(3), 50.0)
    assert math.isclose(normalize_0_100(5), 100.0)
    assert math.isclose(normalize_0_100(3.4), 60.0)


def test_pct_subset_exclude_va_only():
    assert pct_subset([CHUA_TUNG, "1–2 lần", "3–5 lần"], exclude=CHUA_TUNG) == 100.0 * 2 / 3
    assert pct_subset(["Vài lần một tháng"], only=CONG_TUAN_SET) == 0.0
    assert pct_subset([], exclude=CHUA_TUNG) is None


def test_pct_positive_headline_2_muc_dau():
    opts = next(q for q in HS_QUESTIONS if q["code"] == "HS09_PANIC")["options"]
    assert pct_positive_headline(opts[:2], opts) == 100.0
    assert pct_positive_headline(["Bình thường"], opts) == 0.0
    assert pct_positive_headline([], opts) is None


def test_distribution_theo_dung_thu_tu_option():
    q3 = next(q for q in HS_QUESTIONS if q["code"] == "HS03_CHUNG")
    d = distribution(["1–2 lần", "Chưa từng", "1–2 lần"], q3["options"])
    assert d == {"Chưa từng": 1, "1–2 lần": 2, "3–5 lần": 0, "Nhiều hơn 5 lần": 0}
    assert list(d.keys()) == q3["options"]


def test_multiselect_distribution_dem_luot():
    opts = next(q for q in GV_QUESTIONS if q["code"] == "GV03_KENH")["options"]
    d = multiselect_distribution([opts[:2], [opts[1]]], opts)
    assert d[opts[0]] == 1 and d[opts[1]] == 2  # tổng lượt 3 > số phiếu 2


def test_timeline_18h_utc_doi_sang_ngay_hom_sau_vn():
    """18:00 UTC ngày 02/12 = 01:00 ngày 03/12 (UTC+7) → bucket '2026-12-03'."""
    rows = [{"role": "hs", "created_at": datetime(2026, 12, 2, 18, 0, 0)}]
    tl = timeline(rows)
    assert tl == [{"date": "2026-12-03", "hs": 1, "gv": 0, "total": 1}]
    # timezone-aware cũng tính đúng (không phụ thuộc tzdata)
    rows_aw = [{"role": "gv",
                "created_at": datetime(2026, 12, 2, 18, 0, 0, tzinfo=timezone.utc)}]
    assert timeline(rows_aw)[0]["date"] == "2026-12-03"


# ---------------------------------------------------------------------------
# compute_stats trên seed 10 HS + 4 GV
# ---------------------------------------------------------------------------
def _seed_all():
    seed_responses(_hs_seed() + _gv_seed())


def test_compute_stats_n_va_willing_delta():
    s = compute_stats([])  # chưa seed — DB rỗng → null, không exception
    assert s["n_total"] == 0 and s["willing"]["p1"] is None

    seed_responses(_hs_seed() + _gv_seed())
    from backend.db import SessionLocal
    from backend.models import SurveyResponse
    with SessionLocal() as db:
        rows = [{"created_at": r.created_at, "role": r.role, "answers": r.answers}
                for r in db.query(SurveyResponse).all()]
    s = compute_stats(rows)
    assert s["n_hs"] == 10 and s["n_gv"] == 4 and s["n_total"] == 14
    # p1 = (6 gửi ngay + 2 cân nhắc) / 10 = 80.0 — sai số 1e-6
    assert abs(s["willing"]["p1"] - 80.0) < 1e-6
    assert abs(s["willing"]["p2"] - 90.0) < 1e-6
    assert abs(s["willing"]["delta"] - 10.0) < 1e-6
    assert s["willing"]["n1"] == 10 and s["willing"]["n2"] == 10


def test_compute_stats_trust_norm_60():
    seed_responses(_hs_seed())
    from backend.db import SessionLocal
    from backend.models import SurveyResponse
    with SessionLocal() as db:
        rows = [{"created_at": r.created_at, "role": r.role, "answers": r.answers}
                for r in db.query(SurveyResponse).all()]
    s = compute_stats(rows)
    t = s["trust"]
    assert t is not None
    assert abs(t["mean"] - 3.4) < 1e-6
    assert abs(t["norm_0_100"] - 60.0) < 1e-6
    assert t["n"] == 10


def test_compute_stats_headlines_hs():
    seed_responses(_hs_seed())
    from backend.db import SessionLocal
    from backend.models import SurveyResponse
    with SessionLocal() as db:
        rows = [{"created_at": r.created_at, "role": r.role, "answers": r.answers}
                for r in db.query(SurveyResponse).all()]
    h = compute_stats(rows)["hs_headlines"]
    assert abs(h["chung_kien_pct"] - 70.0) < 1e-6   # 7/10 trừ "Chưa từng"
    assert abs(h["cong_tuan_pct"] - 60.0) < 1e-6    # 6/10 ≥1 lần/tuần
    assert abs(h["panic_can_pct"] - 80.0) < 1e-6    # top-2 câu 9
    assert abs(h["mam_mong_pct"] - 70.0) < 1e-6     # top-2 câu 10


def test_compute_stats_headlines_gv():
    seed_responses(_gv_seed())
    from backend.db import SessionLocal
    from backend.models import SurveyResponse
    with SessionLocal() as db:
        rows = [{"created_at": r.created_at, "role": r.role, "answers": r.answers}
                for r in db.query(SurveyResponse).all()]
    g = compute_stats(rows)["gv_headlines"]
    assert abs(g["zero_tin_hieu_pct"] - 50.0) < 1e-6  # 2/4 nhận 0 tín hiệu
    assert abs(g["ready_pct"] - 75.0) < 1e-6          # top-2 câu 7
    assert abs(g["can_pct"] - 75.0) < 1e-6            # top-2 câu 9


def test_compute_stats_crosstab_khoi():
    seed_responses(_hs_seed())
    from backend.db import SessionLocal
    from backend.models import SurveyResponse
    with SessionLocal() as db:
        rows = [{"created_at": r.created_at, "role": r.role, "answers": r.answers}
                for r in db.query(SurveyResponse).all()]
    ct = {r["khoi"]: r for r in crosstab_khoi_delta(rows)}
    # Khối 10 = idx 0-3: HS04 = G,G,G,G → 100%; HS05 = G,G,G,G → 100%; delta 0
    assert ct["Khối 10"]["n"] == 4
    assert abs(ct["Khối 10"]["p_form"] - 100.0) < 1e-6
    assert abs(ct["Khối 10"]["p_kenh"] - 100.0) < 1e-6
    assert abs(ct["Khối 10"]["delta"] - 0.0) < 1e-6
    # Khối 11 = idx 4-6: HS04 = G,G,K → 66.67; HS05 = G,G,G → 100; delta 33.33
    assert ct["Khối 11"]["n"] == 3
    assert abs(ct["Khối 11"]["p_form"] - 200.0 / 3) < 0.01
    assert abs(ct["Khối 11"]["p_kenh"] - 100.0) < 1e-6
    assert abs(ct["Khối 11"]["delta"] - (100.0 - 200.0 / 3)) < 0.01
    # Khối 12 = idx 7-9: HS04 = G,C_,X → 66.67; HS05 = C_,C_,K → 66.67; delta 0
    assert ct["Khối 12"]["n"] == 3
    assert abs(ct["Khối 12"]["p_form"] - 200.0 / 3) < 0.01
    assert abs(ct["Khối 12"]["p_kenh"] - 200.0 / 3) < 0.01
    assert abs(ct["Khối 12"]["delta"] - 0.0) < 1e-6


def test_compute_stats_timeline_va_multiselect():
    seed_responses(_hs_seed() + _gv_seed())
    from backend.db import SessionLocal
    from backend.models import SurveyResponse
    with SessionLocal() as db:
        rows = [{"created_at": r.created_at, "role": r.role, "answers": r.answers}
                for r in db.query(SurveyResponse).all()]
    s = compute_stats(rows)
    # HS seed 02:00 UTC → bucket 02/12; GV seed 18:00 UTC → bucket 03/12 (VN)
    assert s["timeline"] == [
        {"date": "2026-12-02", "hs": 10, "gv": 0, "total": 10},
        {"date": "2026-12-03", "hs": 0, "gv": 4, "total": 4},
    ]
    gv3 = s["distributions"]["GV03_KENH"]
    counts = {c["option"]: c["count"] for c in gv3["counts"]}
    assert counts["Bạn học kể lại"] == 3
    assert counts["Học sinh trực tiếp trình bày"] == 2
    assert counts["Phụ huynh phản ánh"] == 1
    assert counts["Giám thị/nhật ký lớp ghi nhận"] == 0
    assert gv3["n"] == 4


def test_compute_stats_db_rong_tra_null_khong_exception():
    s = compute_stats([])
    assert s["n_hs"] == 0 and s["n_gv"] == 0 and s["n_total"] == 0
    assert s["willing"]["p1"] is None and s["willing"]["delta"] is None
    assert s["trust"] is None
    for v in s["hs_headlines"].values():
        assert v is None
    for v in s["gv_headlines"].values():
        assert v is None
    assert s["timeline"] == []
    # freetext không crash
    assert s["distributions"]["HS11_GOPY"]["texts"] == []
