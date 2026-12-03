# -*- coding: utf-8 -*-
"""
Thống kê khảo sát — port từ khao-sat/tong_hop_khao_sat.py sang pure functions.

Mọi hàm nhận list[dict] {"created_at", "role", "answers"} (không biết gì về DB/API)
→ dễ test số tuyệt đối từ seed. Chuỗi option import từ survey_config (SSOT) —
không gõ lại chuỗi option ở đây.

Quy ước n=0: trả None (JSON null) — dashboard hiện "—", KHÔNG trả 0 giả.

Múi giờ: created_at lưu UTC; bucket timeline theo UTC+7 CỐ ĐỊNH (tránh phụ
thuộc tzdata trên Windows — giờ VN không có DST nên cộng 7h là đúng mọi ngày).
"""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timedelta, timezone
from typing import Any

from .survey_config import (
    CHUA_TUNG,
    CONG_TUAN_SET,
    GV_ZERO_TIN_HIEU,
    GV_QUESTIONS,
    HS_QUESTIONS,
    WILLING_SET,
    likert_mapping,
)

VN_TZ = timezone(timedelta(hours=7))  # UTC+7 cố định


# ---------------------------------------------------------------------------
# Helpers cơ bản (port từ tong_hop_khao_sat.py)
# ---------------------------------------------------------------------------
def _values(responses: list[dict], role: str, code: str) -> list[Any]:
    """Giá trị không rỗng của 1 câu trong số phiếu đã lọc theo role."""
    out = []
    for r in responses:
        if r.get("role") != role:
            continue
        v = (r.get("answers") or {}).get(code)
        if isinstance(v, list):
            if v:
                out.append(v)
        elif isinstance(v, str) and v.strip():
            out.append(v.strip())
    return out


def ty_le_san_sang(values: list[str]) -> tuple[float | None, int]:
    """% sẵn sàng (WILLING_SET: 'Tôi sẽ gửi ngay' + 'Cân nhắc') — port ty_le_san_sang."""
    if not values:
        return None, 0
    dung = sum(1 for v in values if v in WILLING_SET)
    return 100.0 * dung / len(values), len(values)


def likert_mean_sd(values: list[str], mapping: dict[str, int]) -> dict | None:
    """Trung bình ± SD mẫu (n−1) của câu Likert — port trung_binh_likert."""
    diem = [mapping[v] for v in values if v in mapping]
    n = len(diem)
    if not n:
        return None
    tb = sum(diem) / n
    phuong_sai = sum((x - tb) ** 2 for x in diem) / (n - 1) if n > 1 else 0.0
    return {"mean": tb, "sd": phuong_sai**0.5, "n": n}


def normalize_0_100(mean: float) -> float:
    """Likert 1–5 → 0–100: (mean−1)/4×100 — port tin0_100."""
    return (mean - 1) / 4 * 100


def distribution(values: list[Any], options: list[str]) -> dict:
    """Đếm theo ĐÚNG chuỗi option của config — port phan_bo_ly_do."""
    dem = Counter()
    for v in values:
        if isinstance(v, str):
            dem[v] += 1
        else:  # multiselect đã được tách ở multiselect_distribution, không vào nhánh này
            continue
    return {opt: dem.get(opt, 0) for opt in options}


def multiselect_distribution(answer_lists: list[list[str]], options: list[str]) -> dict:
    """Đếm lượt chọn của câu chọn nhiều (tổng lượt có thể > số phiếu)."""
    dem = Counter()
    allowed = set(options)
    for lst in answer_lists:
        for v in lst:
            if v in allowed:
                dem[v] += 1
    return {opt: dem.get(opt, 0) for opt in options}


def pct_positive_headline(values: list[str], options: list[str]) -> float | None:
    """Headline Likert = % của 2 mức ĐẦU (2 mức tích cực nhất của thang cân bằng)."""
    if not values:
        return None
    top2 = set(options[:2])
    return 100.0 * sum(1 for v in values if v in top2) / len(values)


def pct_subset(values: list[str], exclude: str | None = None,
               only: set[str] | None = None) -> float | None:
    """% trong tập con: exclude='Chưa từng' (chứng kiến), only=CONG_TUAN_SET (≥1 lần/tuần)."""
    if not values:
        return None
    if exclude is not None:
        hit = sum(1 for v in values if v != exclude)
    else:
        hit = sum(1 for v in values if v in (only or set()))
    return 100.0 * hit / len(values)


# ---------------------------------------------------------------------------
# Crosstab + timeline
# ---------------------------------------------------------------------------
KHOI_OPTIONS = ["Khối 10", "Khối 11", "Khối 12"]


def crosstab_khoi_delta(responses: list[dict]) -> list[dict]:
    """HS01 (khối) × HS04 (Google Form) / HS05 (kênh ẩn) — Delta theo từng khối."""
    buckets: dict[str, list[dict]] = {k: [] for k in KHOI_OPTIONS}
    buckets["Khác"] = []
    for r in responses:
        if r.get("role") != "hs":
            continue
        khoi = (r.get("answers") or {}).get("HS01_KHOI")
        buckets.setdefault(khoi, []).append(r)
    rows = []
    for khoi in list(buckets):
        rs = buckets.get(khoi) or []
        p1, n1 = ty_le_san_sang(_values(rs, "hs", "HS04_FORM"))
        p2, n2 = ty_le_san_sang(_values(rs, "hs", "HS05_KENH"))
        delta = None if (p1 is None or p2 is None) else p2 - p1
        rows.append({"khoi": khoi, "n": len(rs),
                     "n_form": n1, "n_kenh": n2,
                     "p_form": round(p1, 2) if p1 is not None else None,
                     "p_kenh": round(p2, 2) if p2 is not None else None,
                     "delta": round(delta, 2) if delta is not None else None})
    return rows


def timeline(responses: list[dict]) -> list[dict]:
    """Bucket theo NGÀY VN (UTC+7 cố định) — dòng 18:00 UTC → bucket ngày hôm sau VN."""
    dem: dict[str, Counter] = {}
    for r in responses:
        created = r.get("created_at")
        if isinstance(created, str):
            try:
                created = datetime.fromisoformat(created)
            except ValueError:
                continue
        if not isinstance(created, datetime):
            continue
        if created.tzinfo is None:  # SQLite trả naive UTC
            created = created.replace(tzinfo=timezone.utc)
        day = created.astimezone(VN_TZ).strftime("%Y-%m-%d")
        c = dem.setdefault(day, Counter())
        c[r.get("role", "?")] += 1
    out = []
    for day in sorted(dem):
        hs = dem[day].get("hs", 0)
        gv = dem[day].get("gv", 0)
        out.append({"date": day, "hs": hs, "gv": gv, "total": hs + gv})
    return out


# ---------------------------------------------------------------------------
# Payload tổng /api/admin/stats
# ---------------------------------------------------------------------------
def _q(role_questions: list[dict], code: str) -> dict:
    return next(q for q in role_questions if q["code"] == code)


def compute_stats(responses: list[dict]) -> dict:
    """Payload đầy đủ cho dashboard. n=0 → null (không số giả)."""
    hs_rs = [r for r in responses if r.get("role") == "hs"]
    gv_rs = [r for r in responses if r.get("role") == "gv"]

    # --- Đòn chốt A/B ---
    p1, n1 = ty_le_san_sang(_values(hs_rs, "hs", "HS04_FORM"))
    p2, n2 = ty_le_san_sang(_values(hs_rs, "hs", "HS05_KENH"))
    delta = None if (p1 is None or p2 is None) else p2 - p1
    willing = {
        "p1": round(p1, 2) if p1 is not None else None,   # Google Form (cánh A)
        "p2": round(p2, 2) if p2 is not None else None,   # Kênh ẩn (cánh B)
        "delta": round(delta, 2) if delta is not None else None,
        "n1": n1, "n2": n2,
    }

    # --- Niềm tin HS06 ---
    trust_ms = likert_mean_sd(
        _values(hs_rs, "hs", "HS06_TIN"),
        likert_mapping(_q(HS_QUESTIONS, "HS06_TIN")),
    )
    trust = None
    if trust_ms:
        trust = {
            "mean": round(trust_ms["mean"], 4),
            "sd": round(trust_ms["sd"], 4),
            "norm_0_100": round(normalize_0_100(trust_ms["mean"]), 2),
            "n": trust_ms["n"],
        }

    # --- Headlines HS ---
    hs_headlines = {
        "chung_kien_pct": _r2(pct_subset(_values(hs_rs, "hs", "HS03_CHUNG"), exclude=CHUA_TUNG)),
        "cong_tuan_pct": _r2(pct_subset(_values(hs_rs, "hs", "HS02_CONG"), only=CONG_TUAN_SET)),
        "panic_can_pct": _r2(pct_positive_headline(
            _values(hs_rs, "hs", "HS09_PANIC"),
            _q(HS_QUESTIONS, "HS09_PANIC")["options"])),
        "mam_mong_pct": _r2(pct_positive_headline(
            _values(hs_rs, "hs", "HS10_MAM"),
            _q(HS_QUESTIONS, "HS10_MAM")["options"])),
    }

    # --- Headlines GV ---
    gv_headlines = {
        "zero_tin_hieu_pct": _r2(pct_subset(
            _values(gv_rs, "gv", "GV02_TINHIEU"), only={GV_ZERO_TIN_HIEU})),
        "ready_pct": _r2(pct_positive_headline(
            _values(gv_rs, "gv", "GV07_READY"),
            _q(GV_QUESTIONS, "GV07_READY")["options"])),
        "can_pct": _r2(pct_positive_headline(
            _values(gv_rs, "gv", "GV09_CAN"),
            _q(GV_QUESTIONS, "GV09_CAN")["options"])),
    }

    return {
        "n_hs": len(hs_rs),
        "n_gv": len(gv_rs),
        "n_total": len(hs_rs) + len(gv_rs),
        "willing": willing,
        "trust": trust,
        "hs_headlines": hs_headlines,
        "gv_headlines": gv_headlines,
        "distributions": _all_distributions(hs_rs, gv_rs),
        "crosstab_khoi": crosstab_khoi_delta(responses),
        "timeline": timeline(responses),
    }


def _r2(x: float | None) -> float | None:
    return round(x, 2) if x is not None else None


def _all_distributions(hs_rs: list[dict], gv_rs: list[dict]) -> dict[str, dict]:
    """Phân bố từng câu: options đếm theo thứ tự config; likert kèm mean/sd/norm;
    freetext kèm danh sách góp ý; multiselect đếm lượt chọn."""
    out: dict[str, dict] = {}
    for q in HS_QUESTIONS:
        out[q["code"]] = _one_distribution(hs_rs, q)
    for q in GV_QUESTIONS:
        out[q["code"]] = _one_distribution(gv_rs, q)
    return out


def _one_distribution(responses: list[dict], q: dict) -> dict:
    code = q["code"]
    role = q["role"]
    info: dict = {
        "code": code, "text": q["text"], "type": q["type"],
        "required": q["required"],
    }
    if q["type"] == "freetext":
        texts: list[str] = []
        for resp in responses:
            v = (resp.get("answers") or {}).get(code)
            if isinstance(v, str) and v.strip():
                texts.append(v.strip())
        info["n"] = len(texts)
        info["texts"] = texts
        return info
    if q["type"] == "multiselect":
        lists = _values(responses, role, code)
        counts = multiselect_distribution(lists, q["options"])
        n_phieu = sum(1 for r in responses
                      if (r.get("answers") or {}).get(code))
        info["n"] = n_phieu
        info["counts"] = [{"option": o, "count": c,
                           "pct": _r2(100.0 * c / n_phieu) if n_phieu else None}
                          for o, c in counts.items()]
        return info
    # single | likert5
    vals = _values(responses, role, code)
    counts = distribution(vals, q["options"])
    info["n"] = len(vals)
    info["counts"] = [{"option": o, "count": c,
                       "pct": _r2(100.0 * c / len(vals)) if vals else None}
                      for o, c in counts.items()]
    if q["type"] == "likert5" and vals:
        ms = likert_mean_sd(vals, likert_mapping(q))
        if ms:
            info["mean"] = round(ms["mean"], 4)
            info["sd"] = round(ms["sd"], 4)
            info["norm_0_100"] = round(normalize_0_100(ms["mean"]), 2)
    return info
