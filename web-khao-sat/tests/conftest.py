# -*- coding: utf-8 -*-
"""
conftest web-khao-sat — env set TRƯỚC khi import backend (db.py/security.py
đọc DATABASE_URL + SECRET_KEY lúc import). DB test: sqlite:///:memory: +
StaticPool (1 DB RAM dùng chung trong process).

Triết lý repo (bài học 21/11): MỌI số assert phải tính ra từ data seed —
không hard-code kỳ vọng không giải thích được.
"""
import os
import sys
from datetime import datetime
from pathlib import Path

# --- 1. ENV TRƯỚC MỌI import backend ---
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

os.environ["SECRET_KEY"] = "test-secret-key-web-khao-sat-0123456789abcdef"
os.environ["ADMIN_EMAIL"] = "admin@test.local"
os.environ["ADMIN_PASSWORD"] = "test-pass-2026"
os.environ["DATABASE_URL"] = "sqlite:///:memory:"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from backend import main as app_main  # noqa: E402
from backend.db import SessionLocal, engine, init_db  # noqa: E402
from backend.models import Base, SurveyResponse  # noqa: E402
from backend.survey_config import FORM_VERSION  # noqa: E402

ADMIN_EMAIL = os.environ["ADMIN_EMAIL"]
ADMIN_PASSWORD = os.environ["ADMIN_PASSWORD"]


@pytest.fixture(scope="session")
def client():
    init_db()
    with TestClient(app_main.app) as c:
        yield c


@pytest.fixture(autouse=True)
def clean_state():
    """Mỗi test: bảng sạch (giữ admin đã seed) + rate limiter reset."""
    Base.metadata.create_all(bind=engine)
    with Session(engine) as db:
        db.query(SurveyResponse).delete()
        db.commit()
    app_main._rate_limiter._hits.clear()
    yield


# ---------------------------------------------------------------------------
# Helpers dùng chung
# ---------------------------------------------------------------------------
def login_token(client) -> str:
    r = client.post("/api/auth/login",
                    json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
    assert r.status_code == 200, f"login fixture fail: {r.status_code} {r.text}"
    return r.json()["access_token"]


def auth_headers(client) -> dict:
    return {"Authorization": "Bearer " + login_token(client)}


def hs_payload(**overrides) -> dict:
    """Phiếu HS hợp lệ đầy đủ 11 câu — option khớp NGUYÊN VĂN survey_config."""
    answers = {
        "HS01_KHOI": "Khối 10",
        "HS02_CONG": "Gần như mỗi ngày",
        "HS03_CHUNG": "1–2 lần",
        "HS04_FORM": "Tôi sẽ gửi ngay",
        "HS05_KENH": "Tôi sẽ gửi ngay",
        "HS06_TIN": "Đồng ý",
        "HS07_SO": "Sợ bị phát hiện khi đang gửi",
        "HS08_LO": "Không lo gì",
        "HS09_PANIC": "Rất cần thiết",
        "HS10_MAM": "Sẵn sàng",
        "HS11_GOPY": "",
    }
    answers.update(overrides)
    return {"role": "hs", "form_version": FORM_VERSION, "answers": answers}


def gv_payload(**overrides) -> dict:
    answers = {
        "GV01_VITRI": "GVCN",
        "GV02_TINHIEU": "Không nhận được tín hiệu nào",
        "GV03_KENH": ["Học sinh trực tiếp trình bày", "Bạn học kể lại"],
        "GV04_KHO": "Khó phân định mức độ nghiêm trọng theo Nghị định 80/2017",
        "GV05_THOIGIAN": "1–3 ngày",
        "GV06_TINAI": "Tin",
        "GV07_READY": "Rất sẵn sàng",
        "GV08_LONGAI": "Không có lo ngại đáng kể",
        "GV09_CAN": "Rất cần",
        "GV10_GOPY": "",
    }
    answers.update(overrides)
    return {"role": "gv", "form_version": FORM_VERSION, "answers": answers}


def seed_responses(rows: list[dict]) -> None:
    """Chèn trực tiếp vào DB (không qua API — tránh rate limit + kiểm soát created_at).

    Mỗi row: {"role", "answers", "created_at" (naive UTC)}.
    """
    with SessionLocal() as db:
        for i, r in enumerate(rows):
            db.add(SurveyResponse(
                role=r["role"],
                answers=r["answers"],
                ip_hash="0" * 64,
                created_at=r.get("created_at", datetime(2026, 12, 2, 2, 0, 0)),
            ))
        db.commit()
