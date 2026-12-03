# -*- coding: utf-8 -*-
"""
FastAPI web-khao-sat — phục vụ CẢ web tĩnh lẫn API + export trong 1 process, port 8050.

Chạy:  python -m uvicorn backend.main:app --port 8050   (hoặc chay_web.bat)
"""
from __future__ import annotations

import io
import time
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path

from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles

from .db import get_db, init_db
from . import export_spss as ex
from .models import AdminUser, SurveyResponse
from .security import (
    RateLimiter,
    create_access_token,
    decode_access_token,
    ip_hash_for,
    verify_password,
)
from .survey_config import validate_answers
from .survey_config import questions_for as cfg_questions_for

WEB_DIR = Path(__file__).resolve().parent.parent / "web"


@asynccontextmanager
async def lifespan(_app: FastAPI):
    for warning in init_db():
        print(warning)
    yield


app = FastAPI(title="STEG-SHIELD — Web khảo sát", version="1.0",
              docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan)

_rate_limiter = RateLimiter(max_requests=5, window_seconds=60)

# Cache 60s cho /api/public/summary (counter landing — không cần realtime từng request)
_summary_cache: dict = {"data": None, "at": 0.0}
_SUMMARY_TTL = 60.0


def _client_ip(request: Request) -> str:
    return request.client.host if request.client else "unknown"


def _row_to_dict(r: SurveyResponse) -> dict:
    return {"created_at": r.created_at, "role": r.role, "answers": r.answers or {}}


# ---------------------------------------------------------------------------
# PUBLIC — bộ câu hỏi
# ---------------------------------------------------------------------------
@app.get("/api/survey/questions")
def get_questions(role: str = Query(..., pattern="^(hs|gv)$")):
    return cfg_questions_for(role)


# ---------------------------------------------------------------------------
# PUBLIC — nộp phiếu (rate limit 5 request/IP/phút)
# ---------------------------------------------------------------------------
@app.post("/api/survey/submit")
def submit_survey(payload: dict, request: Request, db=Depends(get_db)):
    role = payload.get("role")
    if role not in ("hs", "gv"):
        raise HTTPException(status_code=422, detail={"code": "INVALID_ROLE",
                                                     "message": "role phải là 'hs' hoặc 'gv'"})
    ip = _client_ip(request)
    if not _rate_limiter.allow(ip):
        raise HTTPException(status_code=429, detail={
            "code": "RATE_LIMITED",
            "message": "Quá nhiều lượt nộp từ máy này. Đợi 1 phút rồi thử lại."})

    ok, errors = validate_answers(role, payload.get("answers"))
    if not ok:
        raise HTTPException(status_code=422, detail={
            "code": "MISSING_REQUIRED" if errors["missing"] else "INVALID_OPTION",
            "missing": errors["missing"],
            "invalid": errors["invalid"]})

    now = datetime.now(timezone.utc)
    db.add(SurveyResponse(
        role=role,
        school=payload.get("school"),  # hook đa trường — form không gửi trường này
        form_version=payload.get("form_version") or None,
        ip_hash=ip_hash_for(ip, now),
        answers=payload.get("answers") or {},
        created_at=now.replace(tzinfo=None),  # lưu naive UTC — SQLite thống nhất
    ))
    db.commit()

    meta = cfg_questions_for(role)
    return {"ok": True, "confirm_message": meta["confirm_message"]}


# ---------------------------------------------------------------------------
# AUTH — đăng nhập admin
# ---------------------------------------------------------------------------
@app.post("/api/auth/login")
def login(body: dict, db=Depends(get_db)):
    email = (body.get("email") or "").strip().lower()
    password = body.get("password") or ""
    admin = db.query(AdminUser).filter(AdminUser.email == email).first()
    if not admin or not verify_password(password, admin.password_hash):
        raise HTTPException(status_code=401, detail={
            "code": "BAD_CREDENTIALS", "message": "Email hoặc mật khẩu chưa đúng."})
    return {
        "access_token": create_access_token(admin.email),
        "token_type": "bearer",
        "expires_in": 86400,
        "admin_email": admin.email,
    }


def get_current_admin(authorization: str | None = Header(default=None)) -> str:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail={
            "code": "NO_TOKEN", "message": "Chưa đăng nhập."})
    token = authorization.split(" ", 1)[1].strip()
    payload = decode_access_token(token)
    if payload is None or not payload.get("sub"):
        raise HTTPException(status_code=401, detail={
            "code": "TOKEN_INVALID", "message": "Phiên đăng nhập đã hết hạn — đăng nhập lại."})
    return payload["sub"]


# ---------------------------------------------------------------------------
# ADMIN — thống kê realtime + export
# ---------------------------------------------------------------------------
def _load_responses(db) -> list[dict]:
    rows = db.query(SurveyResponse).order_by(SurveyResponse.created_at).all()
    return [_row_to_dict(r) for r in rows]


@app.get("/api/admin/stats")
def admin_stats(db=Depends(get_db), admin_email: str = Depends(get_current_admin)):
    from .stats import compute_stats

    return compute_stats(_load_responses(db))


@app.get("/api/admin/export/{kind}")
def admin_export(kind: str, db=Depends(get_db),
                 admin_email: str = Depends(get_current_admin)):
    exporters = {"sav": ex.export_sav, "csv": ex.export_csv,
                 "codebook": ex.export_codebook, "r": ex.export_analysis_r, "sps": ex.export_sps}
    if kind not in exporters:
        raise HTTPException(status_code=404, detail={"code": "BAD_KIND",
                                                     "message": "kind ∈ sav|csv|codebook|r|sps"})
    if kind == "sav" and not ex.HAS_PYREADSTAT:
        raise HTTPException(status_code=503, detail={
            "code": "NO_PYREADSTAT",
            "message": "Máy chưa cài pyreadstat. Dùng 2 nút còn lại hoạt động luôn: "
                       "CSV + SPSS syntax (.sps) — hoặc pip install -r requirements-export.txt."})
    data: io.BytesIO = exporters[kind](_load_responses(db))
    media = {"csv": "text/csv; charset=utf-8", "codebook": "text/markdown; charset=utf-8",
             "r": "text/x-r-script; charset=utf-8", "sps": "text/plain; charset=utf-8",
             "sav": "application/octet-stream"}
    filename = ex.export_filename(kind)
    return StreamingResponse(
        data, media_type=media[kind],
        headers={"Content-Disposition": f'attachment; filename="{filename}"'})


# ---------------------------------------------------------------------------
# PUBLIC — counter cho landing (cache 60s, không lộ số nhạy cảm khác)
# ---------------------------------------------------------------------------
@app.get("/api/public/summary")
def public_summary(db=Depends(get_db)):
    now = time.monotonic()
    if _summary_cache["data"] is None or now - _summary_cache["at"] > _SUMMARY_TTL:
        from .stats import compute_stats

        s = compute_stats(_load_responses(db))
        _summary_cache["data"] = {
            "n_hs": s["n_hs"], "n_gv": s["n_gv"], "n_total": s["n_total"],
            "delta": s["willing"]["delta"],
            "pct_chung_kien": s["hs_headlines"]["chung_kien_pct"],
        }
        _summary_cache["at"] = now
    return _summary_cache["data"]


# ---------------------------------------------------------------------------
# STATIC — mount CUỐI CÙNG: / → web/ (index.html, khao-sat.html, admin.html)
# ---------------------------------------------------------------------------
app.mount("/", StaticFiles(directory=str(WEB_DIR), html=True), name="web")
