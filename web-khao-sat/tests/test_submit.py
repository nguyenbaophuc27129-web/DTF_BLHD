# -*- coding: utf-8 -*-
"""
Test endpoint nộp phiếu: 200 + message hotline nguyên văn, 422 thiếu/sai,
429 rate limit 5/phút, ip_hash đúng định dạng và không lộ IP thô.
"""
import re

from backend.models import SurveyResponse
from backend.survey_config import HS_CONFIRM_MESSAGE, GV_CONFIRM_MESSAGE
from backend.db import SessionLocal

from conftest import gv_payload, hs_payload


def _db_rows():
    with SessionLocal() as db:
        return db.query(SurveyResponse).all()


def test_submit_hs_200_va_message_nguyen_van(client):
    r = client.post("/api/survey/submit", json=hs_payload())
    assert r.status_code == 200
    data = r.json()
    assert data["ok"] is True
    # Message cảm ơn phải nguyên văn — chứa hotline 111
    assert data["confirm_message"] == HS_CONFIRM_MESSAGE
    assert "Tổng đài Quốc gia Bảo vệ Trẻ em 111" in data["confirm_message"]


def test_submit_gv_message_derived_co_hotline(client):
    r = client.post("/api/survey/submit", json=gv_payload())
    assert r.status_code == 200
    assert r.json()["confirm_message"] == GV_CONFIRM_MESSAGE
    assert "Tổng đài Quốc gia Bảo vệ Trẻ em 111" in r.json()["confirm_message"]


def test_submit_luu_dung_role_va_answers(client):
    p = hs_payload(HS01_KHOI="Khối 12")
    assert client.post("/api/survey/submit", json=p).status_code == 200
    rows = _db_rows()
    assert len(rows) == 1
    assert rows[0].role == "hs"
    assert rows[0].answers["HS01_KHOI"] == "Khối 12"


def test_422_thieu_cau_bat_buoc(client):
    p = hs_payload()
    del p["answers"]["HS04_FORM"]
    r = client.post("/api/survey/submit", json=p)
    assert r.status_code == 422
    d = r.json()["detail"]
    assert d["code"] == "MISSING_REQUIRED"
    assert "HS04_FORM" in d["missing"]


def test_422_option_sai(client):
    r = client.post("/api/survey/submit", json=hs_payload(HS03_CHUNG="Rồi 10 lần"))
    assert r.status_code == 422
    d = r.json()["detail"]
    assert d["code"] == "INVALID_OPTION"
    assert "HS03_CHUNG" in d["invalid"]


def test_422_role_sai(client):
    p = hs_payload()
    p["role"] = "bg"
    assert client.post("/api/survey/submit", json=p).status_code == 422


def test_429_rate_limit_5_phut(client):
    """Nộp 5 phiếu hợp lệ trong 1 phút → lần 6 bị chặn RATE_LIMITED."""
    for i in range(5):
        r = client.post("/api/survey/submit", json=hs_payload(HS01_KHOI=f"Khối {10 + i % 3}"))
        assert r.status_code == 200, f"lượt {i + 1} phải 200, nhận {r.status_code}"
    r6 = client.post("/api/survey/submit", json=hs_payload())
    assert r6.status_code == 429
    assert r6.json()["detail"]["code"] == "RATE_LIMITED"


def test_ip_hash_dung_dinh_dang_khong_lo_ip_tho(client):
    client.post("/api/survey/submit", json=hs_payload())
    row = _db_rows()[0]
    assert re.fullmatch(r"[0-9a-f]{64}", row.ip_hash), "ip_hash phải là sha256 hex"
    assert "testclient" not in row.ip_hash  # IP thô không bao giờ xuất hiện trong hash


def test_submit_2_role_ke_ke_nhau(client):
    assert client.post("/api/survey/submit", json=hs_payload()).status_code == 200
    assert client.post("/api/survey/submit", json=gv_payload()).status_code == 200
    roles = {r.role for r in _db_rows()}
    assert roles == {"hs", "gv"}
