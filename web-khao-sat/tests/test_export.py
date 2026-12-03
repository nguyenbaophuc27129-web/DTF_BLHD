# -*- coding: utf-8 -*-
"""
Test 5 exporter: CSV parse lại đúng header/mã số/one-hot GV03/freetext giữ
dấu+phẩy+nháy; codebook chứa label; .sps luôn 200; .sav importorskip +
roundtrip; nhánh thiếu pyreadstat → 503; thiếu token → 401.
"""
import csv
import io
from datetime import datetime

import pytest

from backend import export_spss as ex
from backend.survey_config import GV_QUESTIONS

from conftest import auth_headers, gv_payload, hs_payload

GV03_OPTS = next(q for q in GV_QUESTIONS if q["code"] == "GV03_KENH")["options"]


@pytest.fixture()
def seeded(client):
    """3 HS + 2 GV phân bố biết trước qua API thật (đúng 5 lượt — vừa đủ rate limit)."""
    rows = [
        hs_payload(HS01_KHOI="Khối 10", HS04_FORM="Tôi sẽ gửi ngay",
                   HS05_KENH="Cân nhắc", HS11_GOPY='Thêm nút "ghi âm", cho phép đính kèm'),
        hs_payload(HS01_KHOI="Khối 11", HS04_FORM="Có thể không gửi",
                   HS05_KENH="Tôi sẽ gửi ngay", HS11_GOPY=""),
        hs_payload(HS01_KHOI="Khối 12", HS04_FORM="Chắc chắn không gửi",
                   HS05_KENH="Tôi sẽ gửi ngay", HS11_GOPY=""),
        gv_payload(GV03_KENH=["Học sinh trực tiếp trình bày", "Bạn học kể lại"]),
        gv_payload(GV03_KENH=["Phụ huynh phản ánh"], GV01_VITRI="Ban giám hiệu"),
    ]
    for p in rows:
        r = client.post("/api/survey/submit", json=p)
        assert r.status_code == 200, r.text
    return rows


@pytest.fixture()
def seeded_done():
    """Phiếu dạng dict thô cho test module-level (không qua HTTP)."""
    return [
        {"created_at": datetime(2026, 12, 2, 2, 0, 0), "role": "hs",
         "answers": hs_payload()["answers"]},
        {"created_at": datetime(2026, 12, 2, 3, 0, 0), "role": "gv",
         "answers": gv_payload()["answers"]},
    ]


def _csv_rows(content: bytes) -> tuple[list[str], list[list[str]]]:
    parsed = list(csv.reader(io.StringIO(content.decode("utf-8-sig"))))
    return parsed[0], parsed[1:]


def _get_csv(client) -> tuple[list[str], list[list[str]], object]:
    r = client.get("/api/admin/export/csv", headers=auth_headers(client))
    assert r.status_code == 200
    headers, body = _csv_rows(r.content)
    return headers, body, r


# ---------------------------------------------------------------------------
# CSV
# ---------------------------------------------------------------------------
def test_export_csv_header_va_ma_so(client, seeded):
    headers, body, r = _get_csv(client)
    assert "attachment" in r.headers["content-disposition"]
    assert "khao_sat_raw.csv" in r.headers["content-disposition"]
    # BOM cho Excel mở tiếng Việt đúng
    assert r.content[:3] == b"\xef\xbb\xbf"
    assert headers[:3] == ["id", "role", "ngay"]
    assert headers[3] == "HS01_KHOI"
    assert "HS11_GOPY" in headers and "GV10_GOPY" in headers
    for i in range(1, 7):
        assert f"GV03_{i}" in headers  # one-hot multiple-response
    assert len(body) == 5
    # mã số option = vị trí trong config + 1
    row0 = body[0]
    assert row0[headers.index("HS04_FORM")] == "1"   # "Tôi sẽ gửi ngay"
    assert row0[headers.index("HS05_KENH")] == "2"   # "Cân nhắc"
    assert body[1][headers.index("HS04_FORM")] == "3"  # "Có thể không gửi"
    assert body[2][headers.index("HS04_FORM")] == "4"  # "Chắc chắn không gửi"
    assert row0[headers.index("role")] == "1"        # 1=HS
    assert body[3][headers.index("role")] == "2"     # 2=GV


def test_export_csv_one_hot_gv03(client, seeded):
    headers, body, _ = _get_csv(client)
    gv0, gv1 = body[3], body[4]
    expected0 = [1 if o in ["Học sinh trực tiếp trình bày", "Bạn học kể lại"] else 0
                 for o in GV03_OPTS]
    got0 = [int(gv0[headers.index(f"GV03_{i + 1}")]) for i in range(6)]
    assert got0 == expected0
    # GV1 chỉ chọn "Phụ huynh phản ánh" (idx 2 → GV03_3)
    got1 = [int(gv1[headers.index(f"GV03_{i + 1}")]) for i in range(6)]
    assert got1 == [0, 0, 1, 0, 0, 0]


def test_export_csv_freetext_giu_dau_pha_nhay(client, seeded):
    headers, body, _ = _get_csv(client)
    got = body[0][headers.index("HS11_GOPY")]
    assert got == 'Thêm nút "ghi âm", cho phép đính kèm'  # dấu tiếng Việt + phẩy + nháy kép


# ---------------------------------------------------------------------------
# Codebook
# ---------------------------------------------------------------------------
def test_export_codebook_chua_label_va_gia_tri(client, seeded):
    r = client.get("/api/admin/export/codebook", headers=auth_headers(client))
    assert r.status_code == 200
    text = r.content.decode("utf-8")
    assert "CODEBOOK" in text
    assert "HS04_FORM" in text and "GV03_1" in text
    assert "Tôi sẽ gửi ngay" in text          # value label nguyên văn
    assert "1=Học sinh" in text and "2=Giáo viên" in text
    assert "missing" in text.lower()


# ---------------------------------------------------------------------------
# analysis.R
# ---------------------------------------------------------------------------
def test_export_r_co_3_kiem_dinh(client, seeded):
    r = client.get("/api/admin/export/r", headers=auth_headers(client))
    assert r.status_code == 200
    script = r.content.decode("utf-8")
    assert 'read.csv("khao_sat_raw.csv", fileEncoding = "UTF-8-BOM")' in script
    assert "prop.test(" in script    # ý nghĩa thống kê của Delta
    assert "chisq.test(" in script   # khối × chứng kiến
    assert "t.test(" in script       # niềm tin theo khối


# ---------------------------------------------------------------------------
# SPSS syntax
# ---------------------------------------------------------------------------
def test_export_sps_luon_200_va_du_khoi_lenh(client, seeded):
    r = client.get("/api/admin/export/sps", headers=auth_headers(client))
    assert r.status_code == 200
    text = r.content.decode("utf-8")
    assert "GET DATA" in text and "/TYPE=TXT" in text
    assert "FIRSTCASE=2" in text               # CSV có BOM ở header row
    assert "VARIABLE LABELS" in text and "VALUE LABELS" in text
    assert "HS04_FORM" in text and "GV03_1" in text
    assert "MULTIPLE RESPONSE" in text          # GV03 one-hot


def test_export_sps_module_level_khong_can_http(seeded_done):
    """export_sps (BytesIO) hoạt động độc lập HTTP — đặc tính 'luôn hoạt động'."""
    text = ex.export_sps(seeded_done).getvalue().decode("utf-8")
    assert "GET DATA" in text and "FIRSTCASE=2" in text
    assert "role 1 'Học sinh' 2 'Giáo viên'" in text


def test_export_csv_module_level_khong_can_http(seeded_done):
    headers, _body = None, None
    parsed = list(csv.reader(io.StringIO(
        ex.export_csv(seeded_done).getvalue().decode("utf-8-sig"))))
    headers = parsed[0]
    assert headers[3] == "HS01_KHOI" and len(parsed) - 1 == 2


# ---------------------------------------------------------------------------
# .sav — optional (máy hiện tại KHÔNG có pyreadstat — đã xác minh 03/12)
# ---------------------------------------------------------------------------
def test_export_sav_neu_co_pyreadstat(client, seeded):
    pytest.importorskip("pyreadstat",
                        reason="máy chưa cài pyreadstat — CSV+.sps là đường chính")
    r = client.get("/api/admin/export/sav", headers=auth_headers(client))
    assert r.status_code == 200
    import pyreadstat
    df, meta = pyreadstat.read_sav(io.BytesIO(r.content))
    assert len(df) == 5
    assert "HS04_FORM" in df.columns
    assert meta.variable_value_labels.get("HS04_FORM", {}).get(1) == "Tôi sẽ gửi ngay"


def test_export_sav_503_khi_thieu_pyreadstat(client, seeded):
    if ex.HAS_PYREADSTAT:
        pytest.skip("máy có pyreadstat — nhánh 503 không chạy được")
    r = client.get("/api/admin/export/sav", headers=auth_headers(client))
    assert r.status_code == 503
    d = r.json()["detail"]
    assert d["code"] == "NO_PYREADSTAT"
    assert ".sps" in d["message"]  # message trỏ sang đường CSV + .sps


def test_export_sav_module_raise_khi_force_off(seeded_done, monkeypatch):
    monkeypatch.setattr(ex, "HAS_PYREADSTAT", False)
    with pytest.raises(RuntimeError, match="requirements-export"):
        ex.export_sav(seeded_done)


def test_wide_table_meta_dung_ma_so(seeded_done):
    rows, cols = ex._rows_and_meta(seeded_done)
    assert len(rows) == 2
    codes = [c["code"] for c in cols]
    assert "HS01_KHOI" in codes and "GV03_1" in codes and "GV10_GOPY" in codes
    hs = rows[0]
    assert hs["HS01_KHOI"] == 1            # "Khối 10" = option đầu
    assert hs["HS04_FORM"] == 1
    assert hs["HS11_GOPY"] == ""           # freetext = chuỗi
    gv = rows[1]
    assert gv["role"] == 2 and hs["role"] == 1
    assert gv["GV03_3"] == 0               # GV payload mặc định không chọn "Phụ huynh phản ánh"
