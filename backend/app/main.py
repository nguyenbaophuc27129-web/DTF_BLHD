"""
STEG-SHIELD 2.0 Main Application
FastAPI Backend — Zero-Knowledge: server không bao giờ thấy bản rõ bằng chứng.

Luồng mới (2.0):
  - Học sinh: mã hóa AES-256-GCM + nhúng LSB trên máy → POST /reports/submit
    (chỉ gửi ảnh stego PNG + hash + metadata + challenge)
  - Giáo viên: đăng nhập JWT → dashboard → decode client-side → /analyze (PhoBERT)
"""
import base64
import binascii
import hashlib
import uuid
from datetime import datetime, timedelta
from typing import Optional

import uvicorn
from fastapi import BackgroundTasks, Depends, FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.core.config import settings
from app.core.database import db_service
from app.models.schema import (
    HealthResponse, LoginRequest, LoginResponse, ReportSubmitRequest,
    ReportSubmitResponse, ReportAnalysisResult, SchoolPublicInfo,
    StegoDecodeRequest, StegoDecodeResponse, StegoEncodeRequest,
    StegoEncodeResponse, User,
)
from app.services.ai_engine import ai_engine
from app.services.auth_service import (
    create_access_token, get_current_user, verify_password,
)
from app.services.dispatcher import dispatch_report
from app.services.ratelimit import (
    challenge_limiter, client_ip, submit_limiter, verify_limiter,
)
from app.services.steganography import steganography_service
from app.services.trust import compute_device_fingerprint, trust_manager

# Initialize FastAPI
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=settings.APP_DESCRIPTION,
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None
)

# CORS Middleware — chỉ cho phép frontend của hệ thống
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.FRONTEND_URL,
        "http://localhost:3001",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ===== HEALTH CHECK =====

@app.get("/", response_model=HealthResponse)
async def root():
    """Root endpoint"""
    return HealthResponse(
        status="healthy",
        timestamp=datetime.utcnow(),
        version=settings.APP_VERSION,
        services={
            "database": "online" if settings.SUPABASE_URL else "not-configured",
            "steganography": "online",
            "ai_engine": "online",
            "email": "online" if settings.SMTP_HOST else "not-configured",
        }
    )


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        timestamp=datetime.utcnow(),
        version=settings.APP_VERSION
    )


# ===== AUTH ENDPOINTS =====

@app.post("/api/v1/auth/login", response_model=LoginResponse)
async def login(login_data: LoginRequest):
    """Đăng nhập dashboard (giáo viên/BGH). Trả về JWT hạn 24h."""
    user = db_service.get_user_by_email(login_data.email)
    if not user or not verify_password(login_data.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email hoặc mật khẩu không đúng",
        )
    if not user.get("is_active"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Tài khoản đã bị khóa",
        )

    token = create_access_token(
        user_id=user["id"],
        email=user["email"],
        school_id=user["school_id"],
        role=user["role"],
    )
    db_service.audit(action="login", user_id=user["id"])

    return LoginResponse(
        token={
            "access_token": token,
            "token_type": "bearer",
            "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        },
        user=User(
            id=user["id"],
            email=user["email"],
            full_name=user["full_name"],
            role=user["role"],
            created_at=user["created_at"],
            updated_at=user.get("created_at") or datetime.utcnow(),
        ),
    )


@app.get("/api/v1/auth/me", response_model=User)
async def me(user: dict = Depends(get_current_user)):
    """Thông tin user hiện tại (test route có bảo vệ: không token → 401)."""
    return User(
        id=user["id"],
        email=user["email"],
        full_name=user["full_name"],
        role=user["role"],
        created_at=user["created_at"],
        updated_at=user.get("created_at") or datetime.utcnow(),
    )


# ===== SCHOOL PUBLIC INFO (cho SecretGate) =====

@app.get("/api/v1/schools/{slug}/public", response_model=SchoolPublicInfo)
async def get_school_public(slug: str):
    """
    Thông tin công khai cho client phái sinh khóa:
    kdf_salt là công khai (nhưng riêng từng trường), KHÔNG trả secret_challenge_hash.
    """
    school = db_service.get_school_by_slug(slug)
    if not school or not school.get("is_active"):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy trường",
        )
    return SchoolPublicInfo(
        slug=school["slug"],
        name=school["name"],
        key_version=school["key_version"],
        kdf_salt=school["kdf_salt"],
    )


class _ChallengeRequest(BaseModel):
    challenge: str


@app.post("/api/v1/schools/{slug}/verify-challenge")
async def verify_challenge(slug: str, body: _ChallengeRequest, request: Request):
    """
    SecretGate gửi challenge = SHA-256(AES key) để xác minh mã bảo mật
    mà không lộ mã. Server chỉ so bcrypt.
    """
    school = db_service.get_school_by_slug(slug)
    if not school or not school.get("is_active"):
        raise HTTPException(404, "Không tìm thấy trường")

    challenge_limiter.check(client_ip(request))

    ok = verify_password(body.challenge.lower().strip(), school["secret_challenge_hash"])
    db_service.audit(
        action="verify_challenge",
        detail={"school": slug, "ok": ok},
        ip=request.client.host if request.client else None,
    )
    if not ok:
        raise HTTPException(403, "Mã bảo mật không đúng")
    return {"ok": True, "school_name": school["name"]}


# ===== STEGANOGRAPHY ENDPOINTS (dev/demo — luồng chính chạy client-side) =====

@app.post("/api/v1/steganography/encode", response_model=StegoEncodeResponse)
async def encode_evidence(request: StegoEncodeRequest):
    """(Dev/demo) Mã hóa bằng chứng vào ảnh phía server."""
    try:
        return steganography_service.encode_evidence(
            evidence_data=request.evidence,
            cover_image_base64=request.cover_image
        )
    except Exception as e:
        raise HTTPException(500, detail=f"Lỗi mã hóa: {str(e)}")


@app.post("/api/v1/steganography/decode", response_model=StegoDecodeResponse)
async def decode_evidence(request: StegoDecodeRequest):
    """(Dev/demo) Giải mã ảnh phía server — không dùng cho ảnh ZK 2.0."""
    try:
        return steganography_service.decode_evidence(
            stego_image_base64=request.stego_image
        )
    except Exception as e:
        raise HTTPException(500, detail=f"Lỗi giải mã: {str(e)}")


@app.get("/api/v1/steganography/placeholder")
async def get_placeholder_cover():
    """(Dev/demo) Ảnh placeholder để test."""
    return {"image": steganography_service.generate_placeholder_cover()}


# ===== AI ANALYSIS ENDPOINTS =====

@app.post("/api/v1/ai/analyze", response_model=ReportAnalysisResult)
async def analyze_report(evidence_data: dict):
    """Phân tích văn bản bằng AI (PhoBERT/rule-based). Dashboard gọi sau khi decode."""
    try:
        from app.models.schema import EvidenceData
        evidence = EvidenceData(**evidence_data)
        return await ai_engine.analyze_report(evidence)
    except Exception as e:
        raise HTTPException(500, detail=f"Lỗi phân tích: {str(e)}")


# ===== REPORT ENDPOINTS =====

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def _parse_data_url_png(data_url: str) -> bytes:
    """Tách base64 từ data URL và kiểm tra đây là PNG hợp lệ."""
    payload = data_url
    if payload.startswith("data:"):
        head, _, payload = payload.partition(",")
        if "image/png" not in head:
            raise HTTPException(400, "Ảnh stego phải là PNG")
    try:
        raw = base64.b64decode(payload, validate=False)
    except (binascii.Error, ValueError):
        raise HTTPException(400, "Dữ liệu ảnh không phải base64 hợp lệ")
    if not raw.startswith(PNG_MAGIC):
        raise HTTPException(400, "File không phải ảnh PNG")
    if len(raw) > settings.MAX_STEGO_IMAGE_BYTES:
        raise HTTPException(
            413,
            f"Ảnh vượt giới hạn {settings.MAX_STEGO_IMAGE_BYTES // (1024*1024)}MB",
        )
    return raw


@app.post("/api/v1/reports/submit", response_model=ReportSubmitResponse)
async def submit_report(
    req: ReportSubmitRequest,
    background_tasks: BackgroundTasks,
    request: Request,
):
    """
    Nhận báo cáo Zero-Knowledge từ học sinh.

    Server KHÔNG giải mã — chỉ:
      1. Xác minh challenge (bcrypt của SHA-256(AES key)) → sai mã bị chặn
      2. Kiểm tra PNG + khớp SHA-256 (chống thay đổi trên đường truyền)
      3. Upload ảnh stego vào bucket riêng tư, lưu dòng reports (không plaintext)
      4. Điều phối theo pre-triage level + email L3/L4 (nền)
    """
    school = db_service.get_school_by_slug(req.school_slug)
    if not school or not school.get("is_active"):
        raise HTTPException(404, "Không tìm thấy trường")

    submit_limiter.check(client_ip(request))

    # 1. Xác minh mã bảo mật không lộ mã (bcrypt(challenge))
    if not verify_password(req.challenge.lower(), school["secret_challenge_hash"]):
        db_service.audit(action="submit_rejected", detail={"school": req.school_slug,
                        "reason": "wrong_secret"}, ip=request.client.host if request.client else None)
        raise HTTPException(403, "Mã bảo mật không đúng")

    # 2. PNG + hash integrity
    png_bytes = _parse_data_url_png(req.stego_image)
    actual_hash = hashlib.sha256(png_bytes).hexdigest()
    if actual_hash != req.image_sha256.lower().strip():
        raise HTTPException(400, "Hash ảnh không khớp — dữ liệu có thể bị thay đổi")

    # 3. Upload + lưu DB (chỉ ảnh stego + metadata)
    report_id = str(uuid.uuid4())
    storage_path = f"{school['id']}/{report_id}.png"
    db_service.upload_evidence_png(storage_path, png_bytes)

    pre_level = req.pre_level or 1
    report = db_service.create_report({
        "id": report_id,
        "school_id": school["id"],
        "storage_path": storage_path,
        "image_sha256": actual_hash,
        "pre_level": pre_level,
        "level": pre_level,
        "status": "dispatched",
        "is_anonymous": True,
        "evidence_count": req.evidence_count,
        "client_meta": {
            **(req.client_meta or {}),
            "key_version": school["key_version"],
        },
    })

    # 4. Kiểm tra Trust-Score & Shadow-ban chống spam ẩn danh (D6 / TẦNG 3)
    user_agent = request.headers.get("user-agent", "unknown")
    device_fp = compute_device_fingerprint(client_ip(request), user_agent)
    trust_score, is_shadow_banned = trust_manager.check_and_record(device_fp)

    # Điều phối theo pre-triage (nếu bị shadow-ban: không gửi email/SMS ra ngoài, cô lập tàng hình)
    dispatch_info = dispatch_report(
        report_id=report_id,
        school_id=school["id"],
        level=pre_level,
        background_tasks=None if is_shadow_banned else background_tasks,
    )

    db_service.audit(
        action="submit",
        report_id=report_id,
        detail={"pre_level": pre_level, "bytes": len(png_bytes),
                "sha256": actual_hash[:16] + "…"},
        ip=request.client.host if request.client else None,
    )

    return ReportSubmitResponse(
        id=report_id,
        status=report["status"],
        level=pre_level,
        dispatched_to=dispatch_info["target_roles"],
        created_at=report["created_at"],
    )


class _StatusUpdate(BaseModel):
    status: str


@app.patch("/api/v1/reports/{report_id}/status")
async def update_report_status(
    report_id: str,
    body: _StatusUpdate,
    user: dict = Depends(get_current_user),
):
    """
    Cập nhật trạng thái xử lý.

    "monitoring" = chế độ CHỈ GHI NHẬN – THEO DÕI (QUY_TRINH mục 4.1):
    trường không có bất kỳ hành động lộ ra, hệ thống đếm mẫu hình lặp
    (số báo cáo cùng cấp độ trong 30 ngày) → đủ ngưỡng tự nhắc cân nhắc
    biện pháp độ lộ 0–1. Đây là "nạn nhân định tốc độ" — B3 quy trình 5 bước.
    """
    allowed = {"pending", "analyzing", "dispatched", "monitoring", "resolved", "false_alarm"}
    if body.status not in allowed:
        raise HTTPException(400, f"Trạng thái phải thuộc: {', '.join(sorted(allowed))}")
    report = db_service.get_report(report_id)
    if not report:
        raise HTTPException(404, "Không tìm thấy báo cáo")
    if report["school_id"] != user["school_id"] and user["role"] != "admin":
        raise HTTPException(403, "Không đủ quyền truy cập")

    db_service.update_report(report_id, {
        "status": body.status,
        "updated_at": datetime.utcnow().isoformat(),
    })
    db_service.audit(action="update_status", user_id=user["id"],
                     report_id=report_id, detail={"status": body.status})

    # Đếm mẫu hình lặp: cùng cấp độ, cùng trường, trong 30 ngày gần nhất.
    # Chỉ dùng metadata (cấp độ + thời gian) — không đụng nội dung, không truy ngược ai gửi.
    pattern_count = None
    if body.status == "monitoring":
        cutoff = (datetime.utcnow() - timedelta(days=30)).isoformat()
        reports = db_service.list_reports(user["school_id"], limit=1000)
        level_now = int(report.get("level") or report.get("pre_level") or 1)
        pattern_count = sum(
            1 for r in reports
            if int(r.get("level") or r.get("pre_level") or 1) == level_now
            and (r.get("created_at") or "") >= cutoff
        )

    return {
        "ok": True,
        "status": body.status,
        "pattern_count": pattern_count,
        "pattern_repeat": pattern_count is not None and pattern_count >= 3,
    }


class _FeedbackBody(BaseModel):
    is_correct: bool
    suggested_level: Optional[int] = None  # bắt buộc khi is_correct=False
    comment: Optional[str] = None
    sample_text: Optional[str] = None      # giáo viên chủ động đóng góp cho retrain
    contribute_text: bool = False          # chỉ lưu sample_text khi_tick đồng ý


@app.post("/api/v1/reports/{report_id}/feedback")
async def submit_feedback(
    report_id: str,
    body: _FeedbackBody,
    user: dict = Depends(get_current_user),
):
    """
    Giáo viên chấm lại AI (đúng/sai + cấp độ của mình) — vòng lặp retrain 4.1.
    Văn bản chỉ được lưu khi giáo viên chủ động tick đóng góp dữ liệu.
    """
    if not body.is_correct and not (1 <= (body.suggested_level or 0) <= 4):
        raise HTTPException(400, "Khi đánh giá sai phải chọn cấp độ đúng (1-4)")

    report = db_service.get_report(report_id)
    if not report:
        raise HTTPException(404, "Không tìm thấy báo cáo")
    if report["school_id"] != user["school_id"] and user["role"] != "admin":
        raise HTTPException(403, "Không đủ quyền truy cập")

    sample_text = (body.sample_text or "").strip() if body.contribute_text else None
    if body.contribute_text and not sample_text:
        raise HTTPException(400, "Đã chọn đóng góp dữ liệu nhưng thiếu văn bản mẫu")

    created = db_service.create_feedback(
        report_id=report_id,
        user_id=user["id"],
        is_correct=body.is_correct,
        suggested_level=None if body.is_correct else body.suggested_level,
        comment=body.comment,
        sample_text=sample_text,
    )
    db_service.audit(
        action="feedback",
        user_id=user["id"],
        report_id=report_id,
        detail={"is_correct": body.is_correct,
                "suggested_level": body.suggested_level,
                "contributed": bool(sample_text)},
    )
    return {"ok": True, "id": created["id"]}


@app.get("/api/v1/reports/stats")
async def report_stats(user: dict = Depends(get_current_user)):
    """
    Thống kê cho dashboard: số lượng theo cấp/trạng thái + xu hướng 14 ngày.
    Tính từ reports của trường hiện tại (không lộ nội dung — chỉ metadata).
    """
    reports = db_service.list_reports(user["school_id"], limit=1000)

    by_level = {str(i): 0 for i in range(1, 5)}
    by_status: dict[str, int] = {}
    for r in reports:
        by_level[str(r.get("level") or 1)] = by_level.get(str(r.get("level") or 1), 0)
        by_level[str(r.get("level") or 1)] += 1
        s = r.get("status") or "pending"
        by_status[s] = by_status.get(s, 0) + 1

    today = datetime.utcnow().date()
    trend = []
    for i in range(13, -1, -1):
        day = today - timedelta(days=i)
        iso = day.isoformat()
        trend.append({
            "date": iso,
            "count": sum(1 for r in reports if (r.get("created_at") or "")[:10] == iso),
        })

    escalated = sum(
        1 for r in reports
        if r.get("pre_level") is not None and (r.get("level") or 0) > r["pre_level"]
    )

    return {
        "total": len(reports),
        "by_level": by_level,
        "by_status": by_status,
        "escalated_count": escalated,
        "trend": trend,
    }


@app.get("/api/v1/verify/{sha256_hex}")
async def verify_report_public(sha256_hex: str, request: Request):
    """
    Trang công khai /verify — "chứng minh tồn tại mà không lộ nội dung".

    Ai cũng có thể dán mã SHA-256 của 1 báo cáo (in trên biên nhận) để xác nhận:
      - báo cáo ĐÃ NỘP vào hệ thống lúc nào
      - ảnh còn nguyên vẹn trong kho riêng tư (hash khớp)
    Máy chủ TRẢ VỀ chỉ metadata: không có nội dung (vốn không có plaintext),
    không có danh tính ai gửi, không có đường dẫn ảnh.
    """
    hex_norm = sha256_hex.lower().strip()
    if len(hex_norm) != 64 or any(c not in "0123456789abcdef" for c in hex_norm):
        raise HTTPException(400, "Mã tra cứu phải là SHA-256 hex dài 64 ký tự")

    verify_limiter.check(client_ip(request))

    report = db_service.get_report_by_sha256(hex_norm)
    if not report:
        db_service.audit(action="verify_public_miss",
                         detail={"sha256": hex_norm[:16] + "…"},
                         ip=client_ip(request))
        return {
            "exists": False,
            "message": "Không tìm thấy báo cáo với mã này. "
                       "Kiểm tra lại mã trên biên nhận của bạn.",
        }

    school_name = (
        db_service.get_school_name(report["school_id"])
        if report.get("school_id") else None
    )

    db_service.audit(action="verify_public_hit",
                     report_id=report["id"],
                     detail={"sha256": hex_norm[:16] + "…"},
                     ip=client_ip(request))
    return {
        "exists": True,
        "submitted_at": report.get("created_at"),
        "level": report.get("level"),
        "school_name": school_name,
        "message": "Báo cáo ĐÃ có trong hệ thống và được bảo vệ toàn vẹn bằng mã này. "
                   "Nội dung không hiển thị được vì máy chủ không lưu nội dung "
                   "(zero-knowledge) — chỉ người có mã bảo mật trường mới giải mã được.",
    }


@app.get("/api/v1/reports/{report_id}")
async def get_report(report_id: str, user: dict = Depends(get_current_user)):
    """
    Chi tiết báo cáo (dashboard) — KHÔNG trả plaintext (server không có).
    Trả metadata + signed URL 10 phút để client tự decode.
    """
    report = db_service.get_report(report_id)
    if not report:
        raise HTTPException(404, "Không tìm thấy báo cáo")
    if report["school_id"] != user["school_id"] and user["role"] != "admin":
        raise HTTPException(403, "Không đủ quyền truy cập")

    db_service.audit(action="view", user_id=user["id"], report_id=report_id)

    signed_url = db_service.create_signed_url(report["storage_path"], expires_in=600)
    return {
        "id": report["id"],
        "level": report["level"],
        "pre_level": report["pre_level"],
        "status": report["status"],
        "evidence_count": report["evidence_count"],
        "analysis": report.get("analysis"),
        "image_sha256": report["image_sha256"],
        "signed_url": signed_url,
        "key_version": (report.get("client_meta") or {}).get("key_version"),
        "created_at": report["created_at"],
    }


@app.get("/api/v1/reports")
async def list_reports(
    status_filter: Optional[str] = None,
    level: Optional[int] = None,
    user: dict = Depends(get_current_user),
):
    """Danh sách báo cáo của trường (dashboard)."""
    reports = db_service.list_reports(
        school_id=user["school_id"], status=status_filter, level=level
    )
    db_service.audit(action="list_reports", user_id=user["id"])
    return [
        {
            "id": r["id"],
            "level": r["level"],
            "pre_level": r["pre_level"],
            "status": r["status"],
            "evidence_count": r["evidence_count"],
            "is_anonymous": r["is_anonymous"],
            "created_at": r["created_at"],
        }
        for r in reports
    ]


@app.post("/api/v1/reports/{report_id}/analyze", response_model=ReportAnalysisResult)
async def analyze_and_save(
    report_id: str,
    evidence_data: dict,
    background_tasks: BackgroundTasks,
    user: dict = Depends(get_current_user),
):
    """
    Giáo viên đã decode client-side → gửi text qua đây để PhoBERT/rule-based
    tinh chỉnh cấp độ. Server phân tích rồi CHỈ LƯU kết quả (không plaintext).

    Nếu cấp độ mới CAO HƠN cấp độ cũ → tái điều phối ngay (email/thông báo BGH).
    """
    report = db_service.get_report(report_id)
    if not report:
        raise HTTPException(404, "Không tìm thấy báo cáo")
    if report["school_id"] != user["school_id"] and user["role"] != "admin":
        raise HTTPException(403, "Không đủ quyền truy cập")

    from app.models.schema import EvidenceData
    evidence = EvidenceData(**evidence_data)
    analysis = await ai_engine.analyze_report(evidence)

    old_level = int(report.get("level") or report.get("pre_level") or 1)
    new_level = int(analysis.level)
    escalated = new_level > old_level
    final_level = max(old_level, new_level)  # không bao giờ giáng cấp tự động

    db_service.update_report(report_id, {
        "analysis": analysis.model_dump(mode="json"),
        "level": final_level,
        "status": "dispatched",
        "updated_at": datetime.utcnow().isoformat(),
    })
    db_service.audit(
        action="analyze",
        user_id=user["id"],
        report_id=report_id,
        detail={"old_level": old_level, "new_level": new_level,
                "escalated": escalated, "engine": "rule_based_or_phobert"},
    )

    # Tái điều phối khi AI nâng cấp mức độ (VD: pre-triage 1 → AI 3)
    dispatch_info = None
    if escalated:
        dispatch_info = dispatch_report(
            report_id=report_id,
            school_id=report["school_id"],
            level=new_level,
            background_tasks=background_tasks,
        )

    analysis.outcome = {
        "escalated": escalated,
        "dispatched_to": (dispatch_info or {}).get("target_roles", []),
    }
    return analysis


# ===== NOTIFICATION ENDPOINTS =====

@app.get("/api/v1/notifications")
async def get_notifications(user: dict = Depends(get_current_user)):
    """Hộp thư thông báo của user hiện tại."""
    return db_service.list_notifications(user["id"])


@app.post("/api/v1/notifications/{notification_id}/read")
async def mark_notification_read(
    notification_id: str, user: dict = Depends(get_current_user)
):
    """Đánh dấu thông báo đã đọc."""
    db_service.mark_notification_read(notification_id, user["id"])
    return {"ok": True}


# ===== MIDDLEWARE =====

@app.middleware("http")
async def add_security_headers(request, call_next):
    """Add security headers"""
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    return response


# ===== STARTUP =====

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    import sys
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass
    db_status = "OK" if (settings.SUPABASE_URL and settings.SUPABASE_KEY) else "CHUA CAU HINH"
    secret_ok = "OK" if "YOUR_SECRET_KEY" not in settings.SECRET_KEY else "CANH BAO placeholder"
    smtp_status = "OK" if settings.SMTP_HOST else "chua cau hinh (chi in-app)"
    print("=" * 60)
    print("  [STEG-SHIELD 2.0 API Started]")
    print("  Zero-Knowledge: ma hoa + giau tin phia hoc sinh")
    print(f"  Version: {settings.APP_VERSION}")
    print(f"  Database (Supabase): {db_status}")
    print(f"  SECRET_KEY: {secret_ok}")
    print(f"  Email (SMTP): {smtp_status}")
    print("=" * 60)


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    print("[STEG-SHIELD API Shutting down...]")


# ===== RUN =====

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )
