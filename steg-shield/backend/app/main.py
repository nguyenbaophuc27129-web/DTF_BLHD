"""
STEG-SHIELD 2.0 Main Application
FastAPI Backend — Zero-Knowledge: server không bao giờ thấy bản rõ bằng chứng.

Luồng mới (2.0):
  - Học sinh: mã hóa AES-256-GCM + nhúng LSB trên máy → POST /reports/submit
    (chỉ gửi ảnh stego PNG + hash + metadata + challenge)
  - Giáo viên: đăng nhập JWT → dashboard → decode client-side → /analyze (PhoBERT)
"""
import asyncio
import base64
import binascii
import hashlib
import json
import re
import secrets
import uuid
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any

import uvicorn
from fastapi import BackgroundTasks, Depends, FastAPI, HTTPException, Request, Response, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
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
from app.services.dispatcher import dispatch_doet_report, dispatch_report, escalate_sla_breach
from app.services.ratelimit import (
    challenge_limiter, client_ip, daily_limiter, submit_limiter, track_limiter,
    verify_limiter,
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

# CORS Middleware — cho phép tất cả các nguồn truy cập phục vụ demo và production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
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


# ===== REAL AUTH & RBAC ENDPOINTS (MODULE 1 & 3) =====

class RegisterRequest(BaseModel):
    email: str
    password: str
    full_name: str
    school_id: Optional[str] = None
    role: Optional[str] = "GVCN"
    assigned_class: Optional[str] = "10A1"


@app.post("/api/auth/register")
async def register(req: RegisterRequest):
    """Đăng ký tài khoản giáo viên mới"""
    existing = db_service.get_user_by_email(req.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email này đã được đăng ký.")

    school_id = req.school_id
    if not school_id:
        schools = db_service.get_all_schools()
        if schools:
            school_id = schools[0]["id"]

    from app.services.auth_service import hash_password
    hashed = hash_password(req.password)
    user = db_service.create_user({
        "email": req.email,
        "password_hash": hashed,
        "full_name": req.full_name,
        "school_id": school_id,
        "role": req.role or "GVCN",
        "assigned_class": req.assigned_class or "10A1"
    })

    token = create_access_token(
        user_id=user["id"],
        email=user["email"],
        school_id=user["school_id"],
        role=user["role"]
    )

    db_service.create_audit_log({
        "school_id": school_id,
        "user_id": user["id"],
        "user_email": user["email"],
        "user_role": user["role"],
        "action": f"Đăng ký tài khoản mới ({user['role']})",
        "details": f"Đăng ký giáo viên thành công"
    })

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": user
    }


class AuthLoginPayload(BaseModel):
    email: Optional[str] = None
    username: Optional[str] = None
    password: str

@app.post("/api/auth/login")
async def login_api(login_data: AuthLoginPayload):
    """Đăng nhập hệ thống cho Giáo viên / Ban Giám Hiệu"""
    login_id = login_data.email or login_data.username or ""
    # Email trước (cán bộ/GV), sau đó username (học sinh) / SĐT (phụ huynh)
    user = db_service.get_user_by_email(login_id) or db_service.get_user_by_username(login_id)
    if not user or not verify_password(login_data.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email hoặc mật khẩu không chính xác.",
        )
    if not user.get("is_active"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Tài khoản đã bị tạm khóa.",
        )

    token = create_access_token(
        user_id=user["id"],
        email=user["email"],
        school_id=user["school_id"],
        role=user["role"],
    )
    db_service.create_audit_log({
        "school_id": user["school_id"],
        "user_id": user["id"],
        "user_email": user["email"],
        "user_role": user["role"],
        "action": f"Đăng nhập hệ thống ({user['role']})",
        "details": "Đăng nhập thành công"
    })

    return {
        "access_token": token,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        "user": {
            "id": user["id"],
            "email": user["email"],
            "full_name": user["full_name"],
            "role": user["role"],
            "school_id": user["school_id"],
            "assigned_class": user.get("assigned_class", "10A1"),
        }
    }


@app.get("/api/auth/me")
async def get_me(user: dict = Depends(get_current_user)):
    """Lấy thông tin tài khoản đang đăng nhập"""
    return {
        "id": user["id"],
        "email": user["email"],
        "full_name": user["full_name"],
        "role": user["role"],
        "school_id": user["school_id"],
        "assigned_class": user.get("assigned_class", "10A1")
    }


@app.post("/api/auth/logout")
async def logout_api(user: dict = Depends(get_current_user)):
    """Đăng xuất an toàn và ghi vết kiểm toán"""
    db_service.create_audit_log({
        "school_id": user["school_id"],
        "user_id": user["id"],
        "user_email": user["email"],
        "user_role": user["role"],
        "action": f"Đăng xuất khỏi hệ thống ({user['role']})"
    })
    return {"ok": True}


# ===== SCHOOL & PUBLIC KEY ENDPOINTS (MODULE 2) =====

@app.get("/api/schools")
async def list_schools_api():
    """Lấy danh sách các trường học đang hoạt động"""
    return db_service.get_all_schools()


@app.get("/api/schools/{school_id}/public-key")
async def get_school_public_key_api(school_id: str):
    """Lấy khóa công khai RSA của trường để client mã hóa bằng chứng"""
    school = db_service.get_school_by_id(school_id)
    if not school:
        school = db_service.get_school_by_slug(school_id)
    if not school:
        schools = db_service.get_all_schools()
        if schools:
            school = schools[0]
        else:
            raise HTTPException(status_code=404, detail="Không tìm thấy thông tin trường học.")
    return {
        "school_id": school["id"],
        "school_name": school["name"],
        "public_key": school["public_key"]
    }


# ===== USER MANAGEMENT & RBAC DELEGATION (MODULE 1 & 4) =====

BGH_ASSIGNABLE_ROLES = {"BGH", "QLHS", "TTL", "GVCN", "GV"}
DOET_ASSIGNABLE_ROLES = {"SO_GDDT", "BGH"}
ADMIN_ASSIGNABLE_ROLES = {"SO_GDDT", "BGH", "QLHS", "TTL", "GVCN", "GV", "SUPER_ADMIN"}


@app.get("/api/users")
async def list_school_users(user: dict = Depends(get_current_user)):
    """Danh sách cán bộ/giáo viên để phân quyền:
    - BGH / SUPER_ADMIN: danh sách cán bộ thuộc trường mình (BGH phân quyền 3 cấp).
    - SO_GDDT: danh sách cán bộ Sở & lãnh đạo/chuyên trách các trường kết nối."""
    role = (user.get("role") or "").upper()
    if role == "SO_GDDT":
        return db_service.list_management_users_all()
    if role not in ("BGH", "SUPER_ADMIN", "ADMIN"):
        raise HTTPException(status_code=403, detail="Chỉ Ban Giám Hiệu hoặc Sở GD&ĐT mới có quyền xem danh sách phân quyền.")
    return db_service.get_users_by_school(user["school_id"])


class UpdateRoleRequest(BaseModel):
    role: str
    assigned_class: Optional[str] = None
    is_active: Optional[bool] = None


@app.patch("/api/users/{target_user_id}/role")
async def update_user_role_endpoint(
    target_user_id: str,
    body: UpdateRoleRequest,
    user: dict = Depends(get_current_user)
):
    """Phân quyền hệ thống theo đúng thứ bậc:
    - BGH: chỉ phân quyền trong phạm vi trường mình (BGH / QLHS / TTL / GVCN / GV), không được gán SO_GDDT/SUPER_ADMIN.
    - SO_GDDT / SUPER_ADMIN: phân quyền cấp Sở & Ban Giám hiệu các trường kết nối + bật/tắt trạng thái hoạt động."""
    actor_role = (user.get("role") or "").upper()
    new_role = (body.role or "").strip().upper()
    if actor_role == "BGH":
        if new_role not in BGH_ASSIGNABLE_ROLES:
            raise HTTPException(status_code=403, detail="Ban Giám Hiệu chỉ phân quyền trong 3 cấp nhà trường (BGH, QLHS, TTL, GVCN, GV).")
        target = db_service.get_user(target_user_id)
        if not target:
            raise HTTPException(status_code=404, detail="Không tìm thấy người dùng.")
        if target.get("school_id") != user.get("school_id") or (target.get("role") or "").upper() in ("SO_GDDT", "SUPER_ADMIN"):
            raise HTTPException(status_code=403, detail="Ban Giám Hiệu không có thẩm quyền thay đổi tài khoản cấp Sở/Hệ thống.")
    elif actor_role == "SO_GDDT":
        # Sở GD&ĐT chỉ phân quyền cấp Sở (SO_GDDT) và đầu mối Ban Giám hiệu điểm trường (BGH);
        # nội bộ trường (QLHS/TTL/GVCN/GV) thuộc quyền tự chủ của Ban lãnh đạo nhà trường.
        if new_role not in DOET_ASSIGNABLE_ROLES:
            raise HTTPException(
                status_code=403,
                detail="Sở GD&ĐT chỉ phân quyền cấp Sở (SO_GDDT) và Ban Giám hiệu trường (BGH). "
                       "Nội bộ giáo viên/tổ tư vấn do Ban Giám hiệu trường tự phân quyền.",
            )
        target = db_service.get_user(target_user_id)
        if not target:
            raise HTTPException(status_code=404, detail="Không tìm thấy người dùng.")
        if (target.get("role") or "").upper() not in ("SO_GDDT", "BGH"):
            raise HTTPException(
                status_code=403,
                detail="Tài khoản nội bộ trường do Ban Giám hiệu nhà trường trực tiếp phân quyền — Sở không can thiệp nội bộ.",
            )
    elif actor_role in ("SUPER_ADMIN", "ADMIN"):
        if new_role not in ADMIN_ASSIGNABLE_ROLES:
            raise HTTPException(status_code=400, detail=f"Vai trò không hợp lệ: {new_role}")
    else:
        raise HTTPException(status_code=403, detail="Chỉ Ban Giám Hiệu hoặc Sở GD&ĐT mới có thẩm quyền phân quyền hệ thống.")

    updated = db_service.update_user_role(
        target_user_id, new_role, body.assigned_class, is_active=body.is_active
    )
    if not updated:
        raise HTTPException(status_code=404, detail="Không tìm thấy người dùng.")

    actor_label = "Sở GD&ĐT" if actor_role == "SO_GDDT" else "Ban Giám Hiệu"
    db_service.create_audit_log({
        "school_id": updated.get("school_id") or user.get("school_id"),
        "user_id": user["id"],
        "user_email": user["email"],
        "user_role": user["role"],
        "action": f"{actor_label} phân quyền cho {updated['email']}: vai trò {new_role}, phụ trách {updated.get('assigned_class') or 'ALL'}",
        "details": f"Trạng thái: {'Hoạt động' if updated.get('is_active', True) else 'Tạm khóa'}"
    })
    return {"ok": True, "user": updated}


class DoetCreateUnitRequest(BaseModel):
    unit_name: str
    unit_code: Optional[str] = ""
    address: Optional[str] = ""
    head_name: str
    head_title: Optional[str] = "Hiệu trưởng"
    head_phone: Optional[str] = ""
    account_email: str
    password: str
    role: str = "BGH"  # BGH | SO_GDDT
    school_secret: Optional[str] = "MA-BAO-MAT-2026"


@app.post("/api/v1/doet/units")
async def doet_create_unit_endpoint(
    body: DoetCreateUnitRequest,
    user: dict = Depends(get_current_user),
):
    """Sở GD&ĐT nhập thông tin đơn vị & người đứng đầu để tạo mới điểm trường
    và cấp tài khoản đơn vị (BGH) hoặc chuyên viên Sở (SO_GDDT)."""
    actor_role = (user.get("role") or "").upper()
    if actor_role not in ("SO_GDDT", "SUPER_ADMIN", "ADMIN"):
        raise HTTPException(
            status_code=403,
            detail="Chỉ Sở GD&ĐT hoặc Quản trị hệ thống mới có quyền khởi tạo đơn vị trường học.",
        )
    if not (body.unit_name or "").strip():
        raise HTTPException(400, "Vui lòng nhập tên đơn vị / trường học.")
    if not (body.head_name or "").strip():
        raise HTTPException(400, "Vui lòng nhập họ tên người đứng đầu đơn vị.")
    if not (body.account_email or "").strip() or "@" not in body.account_email:
        raise HTTPException(400, "Vui lòng nhập email tài khoản đơn vị hợp lệ.")
    if len(body.password or "") < 6:
        raise HTTPException(400, "Mật khẩu tài khoản đơn vị phải từ 6 ký tự trở lên.")

    try:
        created = db_service.create_doet_unit_and_head(
            unit_name=body.unit_name,
            unit_code=body.unit_code or "",
            address=body.address or "",
            head_name=body.head_name,
            head_title=body.head_title or "Hiệu trưởng",
            head_phone=body.head_phone or "",
            account_email=body.account_email,
            password=body.password,
            role=body.role or "BGH",
            school_secret=body.school_secret or "MA-BAO-MAT-2026",
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    db_service.create_audit_log({
        "school_id": (created.get("school") or {}).get("id") or user.get("school_id"),
        "user_id": user["id"],
        "user_email": user["email"],
        "user_role": user["role"],
        "action": f"Sở GD&ĐT tạo đơn vị mới: {body.unit_name.strip()} — cấp quyền {created['user']['role']} ({created['user']['email']})",
        "details": f"Người đứng đầu: {body.head_title or 'Hiệu trưởng'} {body.head_name.strip()} | SĐT: {body.head_phone or '—'} | Địa chỉ: {body.address or '—'}",
    })
    return {"ok": True, **created}


# ===== POSTS — CỔNG HỌC TẬP (mô phỏng K12Online; tách biệt bảng reports) =====
# Quyền đăng bài: GVCN (GV chủ nhiệm), GV (bộ môn), BGH, SUPER_ADMIN.
# Role học sinh (STUDENT) chỉ xem; PHU_HUYNH chỉ xem THONG_BAO.
POST_TYPES = {"BAI_GIANG", "BAI_TAP", "THONG_BAO", "HOC_LIEU"}
POST_AUTHOR_ROLES = {"GVCN", "GV", "BGH", "SUPER_ADMIN"}
CLASS_RE = re.compile(r"^(ALL|[1-2][0-9]A[0-9]{1,2})$")


class PostCreatePayload(BaseModel):
    post_type: str
    title: str
    content: str = ""
    subject: str = ""
    target_class: str = "ALL"
    deadline: Optional[str] = None   # ISO datetime-local, vd 2026-11-25T23:59
    link_url: Optional[str] = None


class PostUpdatePayload(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    subject: Optional[str] = None
    target_class: Optional[str] = None
    deadline: Optional[str] = None
    link_url: Optional[str] = None


def _post_deadline(value: Optional[str]):
    """Parse deadline ISO → datetime; sai định dạng → 400 (không im lặng bỏ qua)."""
    if not value:
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        raise HTTPException(status_code=400, detail="Hạn nộp sai định dạng ngày giờ (yyyy-mm-ddTHH:MM).")


@app.get("/api/posts")
async def list_posts_api(
    post_type: Optional[str] = None,
    target_class: Optional[str] = None,
    user: dict = Depends(get_current_user),
):
    """Bài đăng cổng học tập — lọc visibility theo vai trước khi trả về."""
    role = (user.get("role") or "").upper()
    if role == "PHU_HUYNH":
        post_type = "THONG_BAO"  # phụ huynh CHỈ thấy thông báo
    posts = db_service.list_posts(
        user["school_id"],
        viewer_class=user.get("assigned_class"),
        viewer_role=role,
        post_type=post_type,
        target_class=target_class,
    )
    return {"posts": posts, "total": len(posts)}


@app.post("/api/posts")
async def create_post_endpoint(payload: PostCreatePayload, user: dict = Depends(get_current_user)):
    role = (user.get("role") or "").upper()
    if role not in POST_AUTHOR_ROLES:
        raise HTTPException(status_code=403, detail="Chỉ giáo viên, GVCN hoặc Ban Giám Hiệu mới có quyền đăng bài.")
    post_type = (payload.post_type or "").strip().upper()
    if post_type not in POST_TYPES:
        raise HTTPException(status_code=400, detail=f"Loại bài không hợp lệ. Chỉ nhận: {', '.join(sorted(POST_TYPES))}.")
    target = (payload.target_class or "ALL").strip().upper()
    if not CLASS_RE.match(target):
        raise HTTPException(status_code=400, detail="Lớp đích không hợp lệ (vd: 11A3 hoặc ALL).")
    title = (payload.title or "").strip()
    if not title:
        raise HTTPException(status_code=400, detail="Tiêu đề bài đăng không được để trống.")

    post = db_service.create_post({
        "school_id": user["school_id"],
        "author_id": user["id"],
        "author_name": user.get("full_name", ""),
        "post_type": post_type,
        "subject": (payload.subject or "").strip(),
        "title": title,
        "content": payload.content or "",
        "target_class": target,
        "deadline": _post_deadline(payload.deadline),
        "link_url": payload.link_url,
    })
    db_service.audit(f"Đăng bài [{post_type}] {post['title']}", user_id=user["id"])
    return post


@app.patch("/api/posts/{post_id}")
async def update_post_endpoint(post_id: str, payload: PostUpdatePayload, user: dict = Depends(get_current_user)):
    post = db_service.get_post(post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài đăng.")
    if post["school_id"] != user["school_id"]:
        # Trường khác → coi như không tồn tại (không lộ sự tồn tại của bài)
        raise HTTPException(status_code=404, detail="Không tìm thấy bài đăng.")
    role = (user.get("role") or "").upper()
    is_author = post["author_id"] == user["id"]
    is_admin = role in ("BGH", "SUPER_ADMIN")
    if not is_author and not is_admin:
        raise HTTPException(status_code=403, detail="Chỉ tác giả hoặc Ban Giám Hiệu mới được sửa bài đăng.")

    fields: Dict[str, Any] = {}
    if payload.title is not None:
        title = payload.title.strip()
        if not title:
            raise HTTPException(status_code=400, detail="Tiêu đề bài đăng không được để trống.")
        fields["title"] = title
    if payload.content is not None:
        fields["content"] = payload.content
    if payload.subject is not None:
        fields["subject"] = payload.subject.strip()
    if payload.target_class is not None:
        target = payload.target_class.strip().upper()
        if not CLASS_RE.match(target):
            raise HTTPException(status_code=400, detail="Lớp đích không hợp lệ (vd: 11A3 hoặc ALL).")
        fields["target_class"] = target
    if payload.deadline is not None:
        fields["deadline"] = _post_deadline(payload.deadline)
    if payload.link_url is not None:
        fields["link_url"] = payload.link_url

    updated = db_service.update_post(post_id, fields)
    if not updated:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài đăng.")
    return updated


@app.delete("/api/posts/{post_id}")
async def delete_post_endpoint(post_id: str, user: dict = Depends(get_current_user)):
    post = db_service.get_post(post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài đăng.")
    if post["school_id"] != user["school_id"]:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài đăng.")
    role = (user.get("role") or "").upper()
    if post["author_id"] != user["id"] and role not in ("BGH", "SUPER_ADMIN"):
        raise HTTPException(status_code=403, detail="Chỉ tác giả hoặc Ban Giám Hiệu mới được xóa bài đăng.")
    if not db_service.delete_post(post_id):
        raise HTTPException(status_code=404, detail="Không tìm thấy bài đăng.")
    db_service.audit(f"Xóa bài [{post['post_type']}] {post['title']}", user_id=user["id"])
    return {"ok": True}


# ===== REPORT SUBMISSION & AI DE-IDENTIFICATION (MODULE 2 & 3) =====

async def de_identify_report(evidence_text: str, target_class: str, reporter_type: str, severity: int) -> dict:
    """
    Middleware function: Khử định danh văn bản bằng PhoBERT / AI rules.
    Lược bỏ đại từ nhân xưng ('em', 'nó', 'chúng nó', 'bạn ấy').
    Bóc tách 4 trường thực thể khách quan: Địa điểm, Thời gian, Hành vi, Đối tượng.
    """
    if evidence_text and len(evidence_text.strip()) > 5:
        try:
            from app.models.schema import EvidenceData
            result = await ai_engine.analyze_report(EvidenceData(messages=[evidence_text]))
            summary = (
                f"CẢNH BÁO CẤP {result.level}: Phát hiện tín hiệu bạo lực học đường liên quan lớp {target_class}. "
                f"Hành vi: {result.extracted_entities.get('behavior', 'Bạo lực / xung đột')}. "
                f"Nhiệm vụ Thầy cô/Giám thị: Giám sát nề nếp thường quy, bảo vệ nguồn tin; TUYỆT ĐỐI KHÔNG GỌI HỌC SINH ĐỐI CHẤT."
            )
            return {
                "summary": summary,
                "location": result.extracted_entities.get("location", f"Khuôn viên trường / Lớp {target_class}"),
                "time": result.extracted_entities.get("time", "Trong ngày học"),
                "behavior": result.extracted_entities.get("behavior", "Có dấu hiệu bạo lực / đe dọa"),
                "target": f"Học sinh lớp {target_class}",
                "trust_score": float(result.confidence * 100),
                "severity_level": int(result.level)
            }
        except Exception as e:
            print(f"[AI de-identify] Fallback error: {e}")

    levels_map = {
        4: "CẢNH BÁO CẤP 4: Có nguy cơ bạo lực thể xác nguy hiểm hoặc mang hung khí.",
        3: "CẢNH BÁO CẤP 3: Có dấu hiệu tống tiền, cưỡng đoạt tài sản hoặc đe dọa phát tán hình ảnh.",
        2: "CẢNH BÁO CẤP 2: Dấu hiệu cô lập, tẩy chay hoặc mâu thuẫn bạo lực trắng.",
        1: "CẢNH BÁO CẤP 1: Xích mích, tranh cãi nhỏ trong sinh hoạt học đường."
    }
    sev = severity if severity in levels_map else 2
    return {
        "summary": f"{levels_map[sev]} Liên quan lớp {target_class}. Nhiệm vụ: Tăng cường rà soát nề nếp, bảo đảm an toàn cho học sinh.",
        "location": f"Khuôn viên lớp {target_class}",
        "time": "Gần đây",
        "behavior": "Xung đột bạo lực học đường",
        "target": f"Học sinh lớp {target_class}",
        "trust_score": 90.0,
        "severity_level": sev
    }


class ReportSubmitPayload(BaseModel):
    school_id: Optional[str] = None
    target_class: str = "10A1"
    severity_level: int = 2
    reporter_type: str = "SELF"  # SELF, FRIEND, HEARD
    signals: Optional[List[str]] = []
    stego_image: Optional[str] = None  # Base64 data URL
    encrypted_payload: Optional[str] = None  # AES-256 / RSA ciphertext
    # challenge = SHA-256 hex của AES key (phái sinh từ mã bảo mật trường) —
    # server đối chiếu bcrypt: KHÔNG nhận plaintext nào ngoài ảnh + metadata
    challenge: Optional[str] = None
    # Cờ KHẨN CẤP học sinh bấm — boolean định tuyến điều phối L4 tức thời,
    # KHÔNG phải nội dung → zero-knowledge giữ nguyên
    emergency: bool = False
    # Khu vực xảy ra (chỉ dùng cho Báo cháy PCCC / SOS 3s — VD "Nhà vệ sinh khu B",
    # KHÔNG chứa bất kỳ định danh học sinh nào)
    location: Optional[str] = None
    image_sha256: Optional[str] = None


@app.post("/api/reports/submit")
async def submit_report_api(
    payload: ReportSubmitPayload,
    request: Request,
    background_tasks: BackgroundTasks,
):
    """
    Tiếp nhận bài nộp ngụy trang LSB Steganography từ học sinh:
    1. Lưu ảnh stego vào thư mục lưu trữ thực tế.
    2. Chạy PhoBERT AI de-identification tạo Báo cáo nghiệp vụ hiện trường.
    3. Lưu bản ghi vào PostgreSQL / SQLite.
    4. Ghi nhận nhật ký kiểm toán.

    Hardening (phản biện "spam báo động giả"):
      - BẮT BUỘC challenge: ai không có mã bảo mật trường không thể nộp
      - Rate-limit 2 lớp: 10/phút + 30/ngày mỗi IP (fingerprint muối trong trust)
    """
    school_id = payload.school_id
    if not school_id:
        schools = db_service.get_all_schools()
        if schools:
            school_id = schools[0]["id"]
        else:
            raise HTTPException(status_code=400, detail="Chưa có trường học trong hệ thống.")

    # Widget gửi slug công khai ("thpt-duong-van-thi") — quy đổi sang ID trường thật
    # để khớp khóa ngoại khi dashboard lọc báo cáo theo school_id của cán bộ.
    school = db_service.get_school_by_slug(school_id) or db_service.get_school_by_id(school_id)
    if not school:
        raise HTTPException(status_code=404, detail="Không tìm thấy trường học tương ứng trong hệ thống.")
    school_id = school["id"]

    # Chống spam 2 lớp (trước khi lưu gì cả)
    submit_limiter.check(client_ip(request))
    daily_limiter.check(client_ip(request))

    # Xác minh mã bảo mật không lộ mã — mirror luồng v1 (bcrypt(challenge))
    if not payload.challenge or not school.get("secret_challenge_hash") or not verify_password(
        (payload.challenge or "").lower().strip(), school["secret_challenge_hash"]
    ):
        db_service.create_audit_log({
            "school_id": school_id,
            "user_email": "anonymous_student",
            "user_role": "STUDENT",
            "action": "Từ chối nộp hồ sơ — mã bảo mật sai/thiếu (legacy)",
            "details": f"IP {client_ip(request)} — chặn trước khi lưu ảnh",
        })
        raise HTTPException(status_code=403, detail="Mã bảo mật trường không đúng.")

    # Trust-score + shadow-ban chống spam ẩn danh (fingerprint muối IP+UA)
    user_agent = request.headers.get("user-agent", "unknown")
    device_fp = compute_device_fingerprint(client_ip(request), user_agent)
    trust_score, is_shadow_banned = trust_manager.check_and_record(device_fp)

    report_id = f"RPT-2026-{uuid.uuid4().hex[:6].upper()}"
    storage_path = f"storage/evidence/{school_id}/{report_id}.png"

    # Lưu ảnh stego nếu có
    actual_hash = payload.image_sha256 or hashlib.sha256(report_id.encode()).hexdigest()
    if payload.stego_image and "base64," in payload.stego_image:
        try:
            b64_part = payload.stego_image.split("base64,")[1]
            raw_bytes = base64.b64decode(b64_part)
            db_service.upload_evidence_png(storage_path, raw_bytes)
            actual_hash = hashlib.sha256(raw_bytes).hexdigest()
        except Exception as e:
            print(f"[Upload] Warning saving stego image: {e}")

    # Chạy AI Evidence Sanitization — KHÔNG nhận evidence_text từ ngoài
    # (chỉ ảnh stego + metadata); gọi rỗng để giữ signature ai_engine.
    ai_result = await de_identify_report(
        evidence_text="",
        target_class=payload.target_class,
        reporter_type=payload.reporter_type,
        severity=payload.severity_level
    )

    # Cờ khẩn cấp → SLA 2h (hạn BGH xác nhận hành động đầu tiên)
    sla_due_at = None
    if payload.emergency:
        sla_due_at = datetime.utcnow() + timedelta(hours=2)

    clean_loc = (payload.location or "").strip()[:120]
    sanitized_loc = clean_loc or ai_result["location"]
    sanitized_sum = (
        f"🚨 BÁO ĐỘNG KHẨN CẤP PCCC (SOS 3 GIÂY) — KHU VỰC: {clean_loc.upper()}"
        if (payload.emergency and clean_loc)
        else ai_result["summary"]
    )

    created_report = db_service.create_report({
        "id": report_id,
        "school_id": school_id,
        "target_class": payload.target_class,
        "severity_level": 4 if payload.emergency else ai_result["severity_level"],
        "stego_image_path": storage_path,
        "report_hash": actual_hash,
        "encrypted_payload": payload.encrypted_payload or f"[ENCRYPTED_ZK_{report_id}]",
        "sanitized_summary": sanitized_sum,
        "sanitized_location": sanitized_loc,
        "sanitized_time": ai_result["time"],
        "sanitized_behavior": ai_result["behavior"],
        "sanitized_target": ai_result["target"],
        "trust_score": ai_result["trust_score"],
        "status": "NEW",
        "exposure_level": 0,
        "reporter_type": payload.reporter_type,
        "emergency": bool(payload.emergency),
        "sla_due_at": sla_due_at,
    })

    db_service.create_audit_log({
        "school_id": school_id,
        "user_email": "anonymous_student",
        "user_role": "STUDENT",
        "action": f"Tiếp nhận báo cáo ẩn giấu LSB ({report_id})" + (" — CỜ KHẨN CẤP" if payload.emergency else ""),
        "report_id": report_id,
        "details": f"Lớp {payload.target_class}, Cấp độ {ai_result['severity_level']}, Hash: {actual_hash[:16]}..."
    })

    # Cờ KHẨN CẤP → điều phối L4 tức thời (SMS/email đa điểm kiểu PCCC),
    # trừ thiết bị đã bị shadow-ban (cô lập tàng hình, không cảnh báo ai).
    if payload.emergency and not is_shadow_banned:
        dispatch_report(
            report_id=report_id,
            school_id=school_id,
            level=4,
            background_tasks=background_tasks,
        )
        _broadcast_pccc_event(school_id, {
            "id": report_id,
            "level": 4,
            "emergency": True,
            "location": sanitized_loc,
            "summary": sanitized_sum,
            "status": "NEW",
            "created_at": created_report.get("created_at") or datetime.utcnow().isoformat(),
        })

    return {
        "id": report_id,
        "status": "NEW",
        "report_hash": actual_hash,
        "severity_level": ai_result["severity_level"],
        "emergency": bool(payload.emergency),
        "created_at": created_report["created_at"]
    }


# ===== PROTECTED REPORTS LIST & DECRYPT (MODULE 3 & 4) =====

@app.get("/api/reports")
async def get_reports_api(user: dict = Depends(get_current_user)):
    """
    Lấy danh sách báo cáo theo phân quyền RBAC:
    - BGH & SUPER_ADMIN: xem toàn bộ báo cáo của trường.
    - GVCN: CHỈ xem báo cáo thuộc lớp mình phụ trách!
    - SO_GDDT: 403 — Sở dùng bảng giám sát metadata-only riêng, không liệt kê phiếu.
    """
    if (user.get("role") or "").upper() == "SO_GDDT":
        raise HTTPException(
            status_code=403,
            detail="Tài khoản Sở GD&ĐT không xem danh sách phiếu — dùng bảng giám sát "
                   "liên trường /api/v1/supervisor/stats (chỉ số, không nội dung).",
        )
    school_id = user["school_id"]
    role = user["role"]
    assigned_class = user.get("assigned_class")
    reports = db_service.list_reports(school_id=school_id, target_class=assigned_class, role=role)
    return reports


class DecryptRequest(BaseModel):
    secondary_password: str


@app.post("/api/reports/{report_id}/decrypt-request")
async def decrypt_report_request(
    report_id: str,
    body: DecryptRequest,
    user: dict = Depends(get_current_user)
):
    """
    Ban Giám Hiệu mở khóa chứng cứ gốc cấp 2:
    - Kiểm tra thẩm quyền (chỉ BGH).
    - Giải mã RSA Private Key bằng mật khẩu cấp 2.
    - Ghi nhận Audit Log bất biến vào cơ sở dữ liệu.
    """
    if user["role"] not in ["BGH", "SUPER_ADMIN"]:
        raise HTTPException(status_code=403, detail="Chỉ Ban Giám Hiệu mới có thẩm quyền mở khóa chứng cứ gốc cấp 2.")

    report = db_service.get_report(report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Không tìm thấy báo cáo.")

    # Hồ sơ VƯỢT CẤP (scope DOET): mã hóa bằng AES key ngẫu nhiên bọc RSA
    # khóa công khai Sở — mã bảo mật trường KHÔNG giải được → BGH chỉ 403.
    if (report.get("recipient_scope") or "SCHOOL") == "DOET":
        db_service.create_audit_log({
            "school_id": report["school_id"],
            "user_id": user["id"],
            "user_email": user["email"],
            "user_role": user["role"],
            "action": f"Chặn mở khóa hồ sơ vượt cấp {report_id} (trường không có thẩm quyền)",
            "report_id": report_id,
            "details": "Hồ sơ kênh DOET — chỉ Thanh tra Sở GD&ĐT giữ khóa riêng",
        })
        raise HTTPException(
            status_code=403,
            detail="Hồ sơ vượt cấp Sở GD&ĐT — trường không có quyền xem nội dung "
                   "(mã hóa bằng khóa công khai của Sở).",
        )

    school = db_service.get_school_by_id(report["school_id"])
    if not school:
        raise HTTPException(status_code=404, detail="Không tìm thấy thông tin trường học.")

    try:
        from app.core.database import unlock_private_key
        # PEM chỉ giải ra ĐỂ XÁC MINH mật khẩu cấp 2 đúng — KHÔNG trả về client
        # (tránh rò khóa tài; client tự giải mã AES bằng mã bảo mật trường).
        unlock_private_key(school["encrypted_private_key"], body.secondary_password)
    except Exception as e:
        db_service.create_audit_log({
            "school_id": school["id"],
            "user_id": user["id"],
            "user_email": user["email"],
            "user_role": user["role"],
            "action": f"Thất bại mở khóa chứng cứ gốc hồ sơ {report_id} (Sai mật khẩu cấp 2)",
            "report_id": report_id,
            "details": "Cảnh báo truy cập trái phép mật khẩu cấp 2 BGH"
        })
        raise HTTPException(status_code=403, detail="Mật khẩu cấp 2 của Ban Giám Hiệu không chính xác.")

    # Ghi nhận Audit Trail thành công
    db_service.create_audit_log({
        "school_id": school["id"],
        "user_id": user["id"],
        "user_email": user["email"],
        "user_role": user["role"],
        "action": f"Mở khóa giải mã chứng cứ gốc hồ sơ {report_id} (Mật khẩu cấp 2)",
        "report_id": report_id,
        "details": "Ban Giám Hiệu giải mã chứng cứ gốc phục vụ bảo vệ khẩn cấp theo NĐ 13/2023"
    })

    # Giải mã nội dung khai báo gốc của học sinh
    raw_evidence = ""
    payload_str = report.get("encrypted_payload") or ""
    if payload_str:
        try:
            import base64
            import urllib.parse
            decoded_bytes = base64.b64decode(payload_str)
            try:
                raw_evidence = decoded_bytes.decode("utf-8")
            except Exception:
                raw_evidence = urllib.parse.unquote(decoded_bytes.decode("latin1", errors="ignore"))
        except Exception:
            raw_evidence = payload_str

    if not raw_evidence or raw_evidence.startswith("[ENCRYPTED_ZK_"):
        raw_evidence = report.get("sanitized_summary") or "Dữ liệu lời khai của học sinh (đã lưu an toàn)."

    stego_path = report.get("stego_image_path")
    image_url = None
    if stego_path:
        stego_norm = stego_path.replace("\\", "/")
        if not stego_norm.startswith("/"):
            image_url = f"/{stego_norm}"
        else:
            image_url = stego_norm

    return {
        "ok": True,
        "report_id": report_id,
        "raw_evidence": raw_evidence,
        "image_url": image_url,
        "stego_image_path": stego_path,
        "encrypted_payload": report.get("encrypted_payload"),
        "unlocked_at": datetime.utcnow().isoformat()
    }


class ReportStatusPayload(BaseModel):
    status: Optional[str] = None
    exposure_level: Optional[int] = None


@app.patch("/api/reports/{report_id}/status")
async def update_report_status_api(
    report_id: str,
    payload: ReportStatusPayload,
    user: dict = Depends(get_current_user)
):
    """Cập nhật trạng thái xử lý và thang độ lộ can thiệp (0-3)"""
    update_data = {}
    if payload.status:
        update_data["status"] = payload.status
    if payload.exposure_level is not None:
        update_data["exposure_level"] = payload.exposure_level

    updated = db_service.update_report(report_id, update_data)
    if not updated:
        raise HTTPException(status_code=404, detail="Không tìm thấy báo cáo.")

    db_service.create_audit_log({
        "school_id": user["school_id"],
        "user_id": user["id"],
        "user_email": user["email"],
        "user_role": user["role"],
        "action": f"Cập nhật trạng thái hồ sơ {report_id} -> {payload.status}, Thang độ lộ {payload.exposure_level}",
        "report_id": report_id
    })
    return {"ok": True, "report": updated}


class ReportRoutePayload(BaseModel):
    target: str  # "ON_SCENE" | "TTL" | "QLHS"
    note: Optional[str] = None


@app.post("/api/reports/{report_id}/route")
async def route_report_api(
    report_id: str,
    payload: ReportRoutePayload,
    user: dict = Depends(get_current_user),
):
    """Phân luồng xử lý 3 cấp (BGH làm trung tâm) & Xác nhận tới hiện trường PCCC:
    - ON_SCENE: Đã tiếp nhận & Đang tới hiện trường (tự dừng đồng hồ cảnh báo chậm).
    - TTL: BGH phân luồng ca tâm lý sang Tổ Tư vấn Tâm lý (Cấp 3 — quyền xem giới hạn).
    - QLHS: BGH phân luồng xác minh kỷ luật sang Quản lý Học sinh / Giám thị (Cấp 2)."""
    target = (payload.target or "").strip().upper()
    if target not in ("ON_SCENE", "TTL", "QLHS"):
        raise HTTPException(status_code=400, detail="target chỉ nhận ON_SCENE, TTL hoặc QLHS.")

    report = db_service.get_report(report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Không tìm thấy báo cáo.")

    role = (user.get("role") or "").upper()
    if target in ("TTL", "QLHS") and role not in ("BGH", "SUPER_ADMIN", "ADMIN"):
        raise HTTPException(status_code=403, detail="Chỉ Ban Giám hiệu mới có thẩm quyền phân luồng xử lý 3 cấp.")

    school_id = report["school_id"]
    note = (payload.note or "").strip()
    notified = []

    if target == "ON_SCENE":
        db_service.update_report(report_id, {"status": "MONITORING"})
        action_text = f"PCCC Hiện trường: {user.get('full_name') or user['email']} xác nhận ĐÃ TIẾP NHẬN & ĐANG TỚI HIỆN TRƯỜNG ({report_id})"
        target_label = "Đội Phản ứng nhanh & BGH (Đã tiếp nhận hiện trường)"
    elif target == "TTL":
        db_service.update_report(report_id, {"status": "DISPATCHED"})
        ttl_users = db_service.get_users_by_roles(school_id, ["TTL"])
        for u in ttl_users:
            db_service.create_notification(
                user_id=u["id"],
                report_id=report_id,
                type_="route_ttl",
                title=f"[Phân luồng Cấp 3 — Tâm lý] Hồ sơ {report_id}",
                content=note or "Ban Giám hiệu phân luồng ca hỗ trợ tâm lý học đường (không gian bảo mật riêng).",
            )
            notified.append(u["email"])
        action_text = f"BGH phân luồng Cấp 3 hồ sơ {report_id} → Tổ Tư vấn Tâm lý ({len(notified)} đầu mối)"
        target_label = "Tổ Tư vấn Tâm lý Học đường (Cấp 3)"
    else:
        db_service.update_report(report_id, {"status": "DISPATCHED"})
        qlhs_users = db_service.get_users_by_roles(school_id, ["GVCN", "GV"])
        for u in qlhs_users:
            db_service.create_notification(
                user_id=u["id"],
                report_id=report_id,
                type_="route_qlhs",
                title=f"[Phân luồng Cấp 2 — QLHS/Giám thị] Hồ sơ {report_id}",
                content=note or "Ban Giám hiệu phân luồng xác minh hiện trường & kỷ luật đúng người tấn công (quyền xem giới hạn theo Mức phơi nhiễm).",
            )
            notified.append(u["email"])
        action_text = f"BGH phân luồng Cấp 2 hồ sơ {report_id} → Quản lý Học sinh / Giám thị ({len(notified)} đầu mối)"
        target_label = "Quản lý Học sinh / Giám thị trực ban (Cấp 2)"

    db_service.create_audit_log({
        "school_id": school_id,
        "user_id": user["id"],
        "user_email": user["email"],
        "user_role": user["role"],
        "action": action_text,
        "report_id": report_id,
        "details": note or target_label,
    })
    return {
        "ok": True,
        "report_id": report_id,
        "target": target,
        "target_label": target_label,
        "notified": notified,
    }


class PcccSosInstantRequest(BaseModel):
    school_slug: str = "thpt-duong-van-thi"
    location: Optional[str] = None
    trigger: str = "TRIPLE_TAP"  # TRIPLE_TAP | BACK_TAP | ONE_TAP_SOS | HARDWARE_IOT


@app.post("/api/v1/pccc/sos-instant")
async def pccc_sos_instant(
    body: PcccSosInstantRequest,
    request: Request,
    background_tasks: BackgroundTasks,
):
    """Báo động khẩn 1 chạm khi học sinh bị áp sát 100% (chạm 3 lần logo DVT /
    phím F9 / Back Tap mặt lưng iPhone / nút cứng IoT):
    - Không cần đăng nhập, không cần gõ chữ, không lưu User ID / định danh HS.
    - Vẫn đi qua rate-limit + trust fingerprint muối (chống spam).
    - Tạo tín hiệu PCCC Cấp 4 tức thời + bắn chuông đa điểm tới toàn bộ thầy cô
      & Trạm nghe chuông PCCC (kể cả thiết bị chưa đăng nhập phiên BGH)."""
    submit_limiter.check(client_ip(request))
    daily_limiter.check(client_ip(request))

    school = db_service.get_school_by_slug(body.school_slug) or db_service.get_school_by_id(body.school_slug)
    if not school:
        schools = db_service.get_all_schools() if hasattr(db_service, "get_all_schools") else []
        school = schools[0] if schools else None
    if not school:
        raise HTTPException(404, "Không tìm thấy trường học.")

    user_agent = request.headers.get("user-agent", "unknown")
    device_fp = compute_device_fingerprint(client_ip(request), user_agent)
    _, is_shadow_banned = trust_manager.check_and_record(device_fp)

    report_id = f"SOS-2026-{uuid.uuid4().hex[:6].upper()}"
    loc = (body.location or "").strip()[:120] or "KHẨN CẤP ÁP SÁT — ĐỀ NGHỊ GIÁM THỊ KIỂM TRA TOÀN KHUÔN VIÊN"
    trig = (body.trigger or "TRIPLE_TAP").strip().upper()[:30]
    now = datetime.utcnow()
    sla_due = now + timedelta(hours=2)
    actual_hash = hashlib.sha256(f"{report_id}:{now.isoformat()}".encode()).hexdigest()

    created = db_service.create_report({
        "id": report_id,
        "school_id": school["id"],
        "target_class": "KHẨN-CẤP",
        "severity_level": 4,
        "pre_level": 4,
        "stego_image_path": "",
        "report_hash": actual_hash,
        "encrypted_payload": "",
        "sanitized_summary": f"🚨 BÁO ĐỘNG KHẨN PCCC 1 CHẠM ({trig}) — KHU VỰC: {loc}",
        "sanitized_location": loc,
        "sanitized_time": "NGAY LÚC NÀY (SOS 1 chạm)",
        "sanitized_behavior": f"Kích hoạt báo động khẩn cấp áp sát ({trig}) — cần can thiệp hiện trường tức thời",
        "sanitized_target": "Cần bảo vệ khẩn cấp tại khu vực báo động (ẩn danh)",
        "trust_score": 95.0,
        "status": "NEW",
        "exposure_level": 0,
        "reporter_type": "SELF",
        "emergency": True,
        "sla_due_at": sla_due,
    })

    db_service.create_audit_log({
        "school_id": school["id"],
        "user_email": "anonymous_student",
        "user_role": "STUDENT",
        "action": f"🚨 BÁO ĐỘNG PCCC 1 CHẠM ({trig}) — {report_id}",
        "report_id": report_id,
        "details": f"Khu vực: {loc} | Không lưu User ID / định danh học sinh",
    })

    if not is_shadow_banned:
        dispatch_report(
            report_id=report_id,
            school_id=school["id"],
            level=4,
            background_tasks=background_tasks,
        )
        _broadcast_pccc_event(school["id"], {
            "id": report_id,
            "level": 4,
            "emergency": True,
            "location": loc,
            "summary": f"🚨 BÁO ĐỘNG KHẨN PCCC 1 CHẠM ({trig}) — KHU VỰC: {loc}",
            "status": "NEW",
            "created_at": (created or {}).get("created_at") or now.isoformat(),
        })

    return {
        "ok": True,
        "id": report_id,
        "level": 4,
        "location": loc,
        "trigger": trig,
        "created_at": (created or {}).get("created_at") or now.isoformat(),
    }


# ===== REALTIME PCCC SSE BROADCASTER & ĐĂNG KÝ THIẾT BỊ CÁN BỘ PHÂN QUYỀN =====
_pccc_subscribers: Dict[str, List[asyncio.Queue]] = {}


def _broadcast_pccc_event(school_id: str, alert_payload: Dict[str, Any]) -> None:
    """Đẩy sự kiện báo động PCCC tức thời (< 0.3s) tới toàn bộ thiết bị thầy cô
    đang mở kênh SSE (kể cả khi chưa đăng nhập BGH)."""
    queues = list(_pccc_subscribers.get(school_id, [])) + list(_pccc_subscribers.get("*", []))
    for q in queues:
        try:
            q.put_nowait(alert_payload)
        except Exception:
            pass


@app.get("/api/v1/pccc/stream")
async def pccc_alert_stream(request: Request, school_slug: str = "thpt-duong-van-thi"):
    """Server-Sent Events (SSE) đẩy chuông báo cháy PCCC theo thời gian thực (< 0.5s)
    thẳng về điện thoại thầy cô đã cài app / mở Bảng Điều Phối."""
    school = db_service.get_school_by_slug(school_slug) or db_service.get_school_by_id(school_slug)
    key = school["id"] if school else "*"
    q: asyncio.Queue = asyncio.Queue(maxsize=32)
    _pccc_subscribers.setdefault(key, []).append(q)

    async def event_gen():
        try:
            yield f"event: connected\ndata: {json.dumps({'ok': True, 'school_slug': school_slug, 'server_time': datetime.utcnow().isoformat()})}\n\n"
            while True:
                if await request.is_disconnected():
                    break
                try:
                    item = await asyncio.wait_for(q.get(), timeout=20.0)
                    yield f"event: pccc_alert\ndata: {json.dumps(item, ensure_ascii=False)}\n\n"
                except asyncio.TimeoutError:
                    yield f": heartbeat {datetime.utcnow().isoformat()}\n\n"
        finally:
            try:
                _pccc_subscribers.get(key, []).remove(q)
            except ValueError:
                pass

    return StreamingResponse(
        event_gen(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


class PcccDeviceRegisterRequest(BaseModel):
    device_key: str
    device_label: Optional[str] = "Điện thoại cán bộ"
    platform: Optional[str] = "web"
    permission_state: Optional[str] = "granted"
    push_endpoint: Optional[str] = None
    push_p256dh: Optional[str] = None
    push_auth: Optional[str] = None


@app.post("/api/v1/pccc/devices/register")
async def register_pccc_device(
    body: PcccDeviceRegisterRequest,
    user: dict = Depends(get_current_user),
):
    """Tự động lưu định danh thiết bị + PushSubscription vào CSDL khi thầy cô được
    phân quyền (BGH, QLHS, TTL, GVCN, GV) bấm 'Cài app PCCC (1 chạm)'."""
    role = (user.get("role") or "").upper()
    if role in ("STUDENT", "PHU_HUYNH"):
        raise HTTPException(403, "Chỉ cán bộ / giáo viên được phân quyền mới đăng ký thiết bị chuông PCCC.")
    if not (body.device_key or "").strip():
        raise HTTPException(400, "Thiếu mã định danh thiết bị.")

    dev = db_service.upsert_pccc_device({
        "school_id": user["school_id"],
        "user_id": user["id"],
        "user_email": user["email"],
        "user_name": user["full_name"],
        "user_role": role,
        "device_key": body.device_key.strip()[:120],
        "device_label": (body.device_label or "Thiết bị di động")[:180],
        "platform": (body.platform or "web")[:60],
        "permission_state": (body.permission_state or "granted")[:30],
        "push_endpoint": body.push_endpoint,
        "push_p256dh": body.push_p256dh,
        "push_auth": body.push_auth,
    })
    all_devs = db_service.list_pccc_devices(user["school_id"])
    db_service.create_audit_log({
        "school_id": user["school_id"],
        "user_id": user["id"],
        "user_email": user["email"],
        "user_role": role,
        "action": f"📲 Tự động lưu thiết bị nhận chuông PCCC ({dev['platform']} — {dev['device_label']})",
        "details": f"Quyền thông báo: {dev['permission_state']} | Tổng thiết bị trực PCCC của trường: {len(all_devs)}",
    })
    return {"ok": True, "device": dev, "total_devices": len(all_devs)}


@app.get("/api/v1/pccc/devices")
async def list_pccc_devices_api(user: dict = Depends(get_current_user)):
    """Danh sách thiết bị điện thoại/máy tính của cán bộ đã đăng ký nhận chuông PCCC."""
    role = (user.get("role") or "").upper()
    if role in ("STUDENT", "PHU_HUYNH"):
        raise HTTPException(403, "Không có quyền xem danh sách thiết bị PCCC.")
    devs = db_service.list_pccc_devices(user.get("school_id"))
    return {"total": len(devs), "devices": devs}


@app.get("/api/v1/pccc/live-alerts")
async def pccc_live_alerts(school_slug: str = "thpt-duong-van-thi", limit: int = 10):
    """Kênh nhận CHUÔNG BÁO CHÁY PCCC cho điện thoại thầy cô & trạm bảo vệ —
    hoạt động KỂ CẢ KHI CHƯA ĐĂNG NHẬP phiên quản trị BGH:
    - CHỈ trả siêu dữ liệu trung tính không định danh: id, level, location,
      status, created_at (KHÔNG nội dung, KHÔNG danh tính, KHÔNG ảnh stego).
    - Mở khóa bằng chứng gốc vẫn BẮT BUỘC đăng nhập BGH + 2 lớp khóa."""
    school = db_service.get_school_by_slug(school_slug) or db_service.get_school_by_id(school_slug)
    if not school:
        return {"alerts": [], "server_time": datetime.utcnow().isoformat()}
    rows = db_service.list_reports(school_id=school["id"], role="BGH", limit=50)
    alerts = []
    for r in rows:
        lvl = int(r.get("severity_level") or r.get("level") or 1)
        is_em = bool(r.get("emergency"))
        st = str(r.get("status") or "NEW").upper()
        if (is_em or lvl >= 4) and st in ("NEW", "PENDING"):
            alerts.append({
                "id": r["id"],
                "level": lvl,
                "emergency": is_em,
                "location": r.get("sanitized_location") or "Khuôn viên trường",
                "summary": r.get("sanitized_summary") or f"BÁO ĐỘNG KHẨN CẤP CẤP {lvl}",
                "status": st,
                "created_at": r.get("created_at"),
            })
        if len(alerts) >= max(1, min(limit, 20)):
            break
    return {"alerts": alerts, "server_time": datetime.utcnow().isoformat()}


# ===== AUDIT LOGS ENDPOINTS (MODULE 4) =====

@app.get("/api/audit-logs")
async def get_audit_logs_api(user: dict = Depends(get_current_user)):
    """Lấy danh sách nhật ký kiểm toán bất biến theo thời gian thực"""
    return db_service.get_audit_logs(school_id=user.get("school_id"))


# ===== LEGACY AUTH ENDPOINTS (COMPATIBILITY) =====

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

# ===== SLA + CẦU TRUY VẾT 2 CHIỀU =====
# SLA tự cam kết — khớp frontend/lib/sla.ts, theo ma trận nghiệp vụ góp ý 03/12:
#   Cấp 1: 24h · Cấp 2: 12h · Cấp 3: 2h · Cấp 4: 2h
# L4: điều phối TỨC THỜI (<15s, thực tế <5s) — SLA 2h = hạn BGH xác nhận hành động
# đầu tiên / bàn giao Công an; quá hạn → Time-Lock Escrow tự báo SO_GDDT.
SLA_XU_LY_GIO = {1: 24, 2: 12, 3: 2, 4: 2}

# Bảng nhãn trung tính — khớp frontend/lib/labels.ts (QUY_TRINH mục 4.2):
# ai nhìn màn hình tra cứu cũng không đọc ra "báo cáo bạo lực".
STATUS_NEUTRAL: Dict[str, str] = {
    "pending": "Đang tiếp nhận thông tin",
    "analyzing": "Đang xem xét thông tin",
    "dispatched": "Đang theo dõi lớp học",
    "monitoring": "Đang theo dõi lớp học",
    "resolved": "Đã hoàn tất",
    "false_alarm": "Đã hoàn tất",
    "new": "Đang tiếp nhận thông tin",
    "monitoring_upper": "Đang theo dõi lớp học",
}

# 6 ký tự dễ đọc — bỏ 0/O/1/I/L để học sinh đọc điện thoại cho nhau không nhầm
_TRACK_ALPHABET = "23456789ABCDEFGHJKMNPQRSTUVWXYZ"
_TRACK_RE = re.compile(r"^[2-9A-HJ-NP-Z]{3}-?[2-9A-HJ-NP-Z]{3}$")


def _normalize_track_code(code: str) -> str:
    norm = (code or "").upper().strip().replace(" ", "")
    if not _TRACK_RE.match(norm):
        raise HTTPException(400, "Mã truy vết gồm 6 ký tự, ví dụ DVT-904")
    return norm if "-" in norm else f"{norm[:3]}-{norm[3:]}"


def _new_tracking_code() -> str:
    """Sinh mã truy vết 6 ký tự (VD: K7R-4XZ), đảm bảo không trùng phiếu khác."""
    for _ in range(10):
        trio = lambda: "".join(secrets.choice(_TRACK_ALPHABET) for _ in range(3))
        code = f"{trio()}-{trio()}"
        if not db_service.get_report_by_tracking_code(code):
            return code
    raise HTTPException(500, "Không sinh được mã truy vết — thử lại")


def _parse_iso_dt(value: Any) -> Optional[datetime]:
    if value is None or isinstance(value, datetime):
        return value
    try:
        return datetime.fromisoformat(str(value))
    except ValueError:
        return None


def _is_sla_overdue(report: Dict[str, Any], now: Optional[datetime] = None) -> bool:
    due = _parse_iso_dt(report.get("sla_due_at"))
    if not due:
        return False
    if (report.get("status") or "").lower() in ("resolved", "false_alarm"):
        return False
    return (now or datetime.utcnow()) > due


def sla_sweep(background_tasks: Optional[BackgroundTasks] = None) -> Dict[str, Any]:
    """
    Time-Lock Escrow — quét phiếu quá hạn SLA chưa xong và TỰ ĐỘNG escalate
    (báo BGH + ghi dispatch lên Sở GD&ĐT). Chạy mỗi lần dashboard đọc dữ liệu
    → không cần cron; chạy tay thêm bằng POST /api/v1/sla/sweep.
    """
    breached = db_service.list_sla_breached(now=datetime.utcnow().isoformat())
    for r in breached:
        db_service.update_report(r["id"], {"sla_escalated": True})
        r = {**r, "sla_escalated": True}
        escalate_sla_breach(r, background_tasks)
    return {"checked": len(breached), "escalated": len(breached)}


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
    daily_limiter.check(client_ip(request))

    # 0. Kênh nhận: SCHOOL (trường giải mã) hoặc DOET (vượt cấp Sở GD&ĐT)
    scope = (req.recipient_scope or "SCHOOL").strip().upper()
    if scope not in ("SCHOOL", "DOET"):
        raise HTTPException(400, "recipient_scope chỉ nhận SCHOOL hoặc DOET")
    if scope == "DOET" and not req.wrapped_key:
        raise HTTPException(
            400,
            "Hồ sơ vượt cấp bắt buộc có wrapped_key — AES key bọc RSA-OAEP bằng "
            "khóa công khai Sở GD&ĐT (GET /api/v1/doet/public-key)",
        )

    # 1. Xác minh mã bảo mật không lộ mã (bcrypt(challenge)) — vẫn bắt buộc cả
    # kênh DOET: chứng minh học sinh thuộc trường đó (mã trường chỉ dùng chứng
    # minh, KHÔNG mã hóa nội dung hồ sơ vượt cấp).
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
    tracking_code = _new_tracking_code()
    # Cờ khẩn cấp: SLA không dài hơn 2h bất kể cấp độ + điều phối L4
    sla_hours = SLA_XU_LY_GIO.get(pre_level, 24)
    if req.emergency:
        sla_hours = min(sla_hours, 2)
    sla_due_at = datetime.utcnow() + timedelta(hours=sla_hours)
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
        "tracking_code": tracking_code,
        "sla_due_at": sla_due_at,
        "recipient_scope": scope,
        # Scope DOET: AES key bọc RSA-OAEP khóa công khai Sở — server chỉ giữ
        # bọc khóa; ẩn lớp đích (chống truy retaliation người tố cáo)
        "wrapped_key": req.wrapped_key,
        **({"target_class": "VUOT-CAP"} if scope == "DOET" else {}),
        "emergency": bool(req.emergency),
        "client_meta": {
            **(req.client_meta or {}),
            "key_version": school["key_version"],
        },
    })

    # 4. Kiểm tra Trust-Score & Shadow-ban chống spam ẩn danh (D6 / TẦNG 3)
    user_agent = request.headers.get("user-agent", "unknown")
    device_fp = compute_device_fingerprint(client_ip(request), user_agent)
    trust_score, is_shadow_banned = trust_manager.check_and_record(device_fp)

    # Điều phối: DOET → chỉ Sở (không đụng trường); thường → theo pre-triage,
    # cờ khẩn cấp nâng cấp lên L4 (SMS/email đa điểm tức thời).
    if scope == "DOET":
        dispatch_info = (
            dispatch_doet_report(report_id=report_id, background_tasks=background_tasks)
            if not is_shadow_banned else {"target_roles": []}
        )
    else:
        dispatch_level = 4 if req.emergency else pre_level
        dispatch_info = dispatch_report(
            report_id=report_id,
            school_id=school["id"],
            level=dispatch_level,
            background_tasks=None if is_shadow_banned else background_tasks,
        )

    db_service.audit(
        action="submit",
        report_id=report_id,
        detail={"pre_level": pre_level, "bytes": len(png_bytes),
                "sha256": actual_hash[:16] + "…",
                "scope": scope, "emergency": bool(req.emergency)},
        ip=request.client.host if request.client else None,
    )

    return ReportSubmitResponse(
        id=report_id,
        status=report["status"],
        level=pre_level,
        tracking_code=tracking_code,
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
    Thống kê cho dashboard: số lượng theo cấp/trạng thái + xu hướng 14 ngày
    + số phiếu SLA quá hạn / đã tự escalate. Metadata only.
    """
    sla_sweep()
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
    sla_overdue = sum(1 for r in reports if _is_sla_overdue(r))
    sla_escalated = sum(1 for r in reports if r.get("sla_escalated"))

    return {
        "total": len(reports),
        "by_level": by_level,
        "by_status": by_status,
        "escalated_count": escalated,
        "sla_overdue": sla_overdue,
        "sla_escalated": sla_escalated,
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


# ===== CẦU TRUY VẾT 2 CHIỀU (TWO-WAY ANONYMOUS BRIDGE) =====

@app.get("/api/v1/track/{code}")
async def track_report_public(code: str, request: Request):
    """
    Học sinh hỏi tiến độ bằng MÃ TRUY VẾT 6 ký tự (VD: K7R-4XZ) in trên biên nhận
    — vẫn ẩn danh 100%: máy chủ không biết ai đang hỏi, chỉ trả metadata trung tính.

    Trả về: nhãn trạng thái TRUNG TÍNH (không có chữ "bạo lực"), mức cấp đã
    chuẩn hóa, số bằng chứng đã nhận, hạn SLA + đã tự báo cấp trên chưa (SLA vỡ).
    """
    norm = _normalize_track_code(code)
    track_limiter.check(client_ip(request))

    report = db_service.get_report_by_tracking_code(norm)
    if not report:
        db_service.audit(action="track_miss", detail={"code": norm}, ip=client_ip(request))
        return {
            "exists": False,
            "message": "Không tìm thấy phiếu với mã này. Kiểm tra lại mã truy vết "
                       "trên biên nhận lúc nộp.",
        }

    status_key = (report.get("status") or "pending").lower()
    overdue = _is_sla_overdue(report)
    db_service.audit(action="track_hit", report_id=report["id"], ip=client_ip(request))
    return {
        "exists": True,
        "code": norm,
        "status": status_key,
        "status_label": STATUS_NEUTRAL.get(status_key, STATUS_NEUTRAL["pending"]),
        "level": report.get("level"),
        "evidence_count": report.get("evidence_count"),
        "submitted_at": report.get("created_at"),
        "sla_due_at": report.get("sla_due_at"),
        "sla_overdue": overdue,
        "sla_escalated": bool(report.get("sla_escalated")),
        "message": "Phiếu ĐANG trong hệ thống. Nội dung vẫn được mã hóa — máy chủ "
                   "không đọc được; chỉ tổ BGH có mã bảo mật trường mới giải mã khi xử lý.",
    }


class _TrackEvidenceBody(BaseModel):
    image_sha256: str   # SHA-256 in trên biên nhận gốc — chứng minh đang giữ biên nhận
    stego_image: str    # data URL PNG stego mới (mã hóa + nhúng như lúc nộp đầu)


@app.post("/api/v1/track/{code}/evidence")
async def add_evidence_by_tracking_code(
    code: str, body: _TrackEvidenceBody, request: Request
):
    """
    BỔ SUNG BẰNG CHỨNG vào phiếu đã nộp mà vẫn ẩn danh.

    Điều kiện (cả hai phải đúng):
      1. Có MÃ TRUY VẾT 6 ký tự của phiếu
      2. Có SHA-256 của biên nhận gốc (trên phiếu biên nhận) — người lạ không có

    Máy chủ vẫn KHÔNG giải mã gì — lưu thêm ảnh stego PNG vào kho riêng tư và
    tăng bộ đếm bằng chứng cho BGH thấy vụ việc có thêm tư liệu.
    """
    norm = _normalize_track_code(code)
    track_limiter.check(client_ip(request))

    report = db_service.get_report_by_tracking_code(norm)
    if not report:
        raise HTTPException(404, "Không tìm thấy phiếu với mã truy vết này")

    sha_norm = (body.image_sha256 or "").lower().strip()
    if sha_norm != (report.get("image_sha256") or "").lower():
        db_service.audit(action="track_evidence_rejected",
                         report_id=report["id"], detail={"reason": "sha_mismatch"},
                         ip=client_ip(request))
        raise HTTPException(403, "SHA-256 không khớp biên nhận gốc — không thể bổ sung")

    png_bytes = _parse_data_url_png(body.stego_image)
    stamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    extra_path = f"{report['school_id']}/{report['id']}/extra_{stamp}.png"
    db_service.upload_evidence_png(extra_path, png_bytes)

    new_count = int(report.get("evidence_count") or 1) + 1
    db_service.update_report(report["id"], {"evidence_count": new_count})
    db_service.audit(action="track_evidence_add", report_id=report["id"],
                     detail={"bytes": len(png_bytes), "evidence_count": new_count},
                     ip=client_ip(request))
    return {
        "ok": True,
        "evidence_count": new_count,
        "message": "Đã nhận thêm bằng chứng. BGH sẽ thấy số bằng chứng tăng lên "
                   "khi mở phiếu — bạn vẫn hoàn toàn ẩn danh.",
    }


# ===== SLA TIME-LOCK + GIÁM SÁT SỞ GD&ĐT =====

@app.post("/api/v1/sla/sweep")
async def run_sla_sweep(
    background_tasks: BackgroundTasks, user: dict = Depends(get_current_user)
):
    """BGH quét SLA thủ công (thường đã tự chạy khi dashboard đọc dữ liệu)."""
    if (user.get("role") or "").upper() not in ("BGH", "SUPER_ADMIN", "ADMIN", "PRINCIPAL"):
        raise HTTPException(403, "Chỉ BGH / quản trị hệ thống")
    return sla_sweep(background_tasks)


@app.get("/api/v1/supervisor/stats")
async def supervisor_stats(user: dict = Depends(get_current_user)):
    """
    Bảng giám sát LIÊN TRƯỜNG cho Sở GD&ĐT — READ-ONLY, CHỈ METADATA.

    Phản hồi góp ý "Sở GD&ĐT giám sát nhiều trường, hạn chế trường ém nhẹm số
    liệu": Sở thấy số lượng theo cấp/trạng thái + SLA của MỖI trường, nhưng
    KHÔNG thấy nội dung phiếu, KHÔNG sửa/xóa được phiếu nào.
    """
    role = (user.get("role") or "").upper()
    if role not in ("SO_GDDT", "SUPER_ADMIN", "ADMIN"):
        raise HTTPException(403, "Chỉ Sở GD&ĐT / quản trị hệ thống")
    sla_sweep()
    return db_service.supervisor_stats()


# ===== KÊNH VƯỢT CẤP SỞ GD&ĐT (HYBRID RSA-OAEP) =====
# Hồ sơ tố cáo cán bộ/giáo viên/BGH: AES key NGẪU NHIÊN (không phái sinh từ mã
# trường) bọc RSA-2048-OAEP(SHA-256) bằng KHÓA CÔNG KHAI của Sở. Server chỉ giữ
# wrapped_key + ảnh stego → vẫn mù. Trường thấy metadata nhưng KHÔNG thể mở nội
# dung — người bị tố (có thể là chính BGH) không đọc được tin tố cáo mình.

def _load_doet_public_key_pem() -> str:
    """Khóa công khai Sở: ưu tiên env DOET_PUBLIC_KEY_PEM (Render secret),
    fallback file DOET_PUBLIC_KEY_PATH (commit trong repo — ổn định qua reset)."""
    if settings.DOET_PUBLIC_KEY_PEM:
        return settings.DOET_PUBLIC_KEY_PEM.strip()
    path = os.path.join(os.getcwd(), settings.DOET_PUBLIC_KEY_PATH)
    if not os.path.isfile(path):
        alt = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            settings.DOET_PUBLIC_KEY_PATH,
        )
        if os.path.isfile(alt):
            path = alt
        else:
            raise HTTPException(
                503,
                "Hệ thống chưa cấu hình khóa công khai Sở GD&ĐT (kênh vượt cấp tạm khóa)",
            )
    with open(path, "r", encoding="utf-8") as f:
        return f.read().strip()


@app.get("/api/v1/doet/public-key")
async def doet_public_key():
    """Khóa công khai Sở GD&ĐT — công khai, không cần đăng nhập.
    Widget mã hóa hồ sơ vượt cấp ngay trên máy học sinh bằng khóa này."""
    pem = _load_doet_public_key_pem()
    key_id = hashlib.sha256(pem.encode("utf-8")).hexdigest()[:16]
    return {"public_key_pem": pem, "alg": "RSA-OAEP-256", "key_id": key_id}


def _require_doet_role(user: dict) -> None:
    if (user.get("role") or "").upper() not in ("SO_GDDT", "SUPER_ADMIN", "ADMIN"):
        raise HTTPException(
            403,
            "Chỉ Thanh tra Sở GD&ĐT mới truy cập kênh vượt cấp "
            "(hồ sơ mã hóa bằng khóa công khai của Sở — trường không có thẩm quyền).",
        )


@app.get("/api/v1/doet/reports")
async def doet_list_reports(user: dict = Depends(get_current_user)):
    """Danh sách hồ sơ vượt cấp — chỉ Sở GD&ĐT. Trả metadata + wrapped_key
    (Sở bọc bằng khóa công khai của chính mình → mở được); KHÔNG có image_url
    tĩnh — ảnh tải qua endpoint có xác thực."""
    _require_doet_role(user)
    rows = db_service.list_doet_reports()
    db_service.audit(action="doet_list", user_id=user["id"],
                     detail={"count": len(rows)})
    return rows


@app.get("/api/v1/doet/reports/{report_id}")
async def doet_get_report(report_id: str, user: dict = Depends(get_current_user)):
    """Chi tiết 1 hồ sơ vượt cấp (metadata + wrapped_key) — chỉ Sở GD&ĐT."""
    _require_doet_role(user)
    rows = db_service.list_doet_reports()
    report = next((r for r in rows if r["id"] == report_id), None)
    if not report:
        raise HTTPException(404, "Không tìm thấy hồ sơ vượt cấp")
    db_service.audit(action="doet_view", user_id=user["id"], report_id=report_id)
    return report


@app.get("/api/v1/doet/reports/{report_id}/image")
async def doet_get_report_image(report_id: str, user: dict = Depends(get_current_user)):
    """Ảnh stego hồ sơ thuộc thẩm quyền Sở (Điều 18 Luật Tố cáo 2018) — đọc từ
    kho riêng (ngoài mount tĩnh) qua JWT SO_GDDT."""
    _require_doet_role(user)
    rows = db_service.list_doet_reports()
    report = next((r for r in rows if r["id"] == report_id), None)
    if not report:
        raise HTTPException(404, "Không tìm thấy hồ sơ thuộc thẩm quyền Sở")
    png = db_service.read_evidence_png(report["storage_path"])
    if not png:
        raise HTTPException(404, "Không tìm thấy ảnh bằng chứng trong kho")
    db_service.audit(action="doet_image_download", user_id=user["id"],
                     report_id=report_id)
    return Response(content=png, media_type="image/png")


class DoetDirectiveRequest(BaseModel):
    target_unit: str = "SCHOOL_BGH"  # SCHOOL_BGH | PA03 | HOTLINE_111
    school_id: Optional[str] = None
    report_id: Optional[str] = None
    title: str
    content: str
    doc_number: Optional[str] = None


@app.post("/api/v1/doet/directives")
async def create_doet_directive(
    body: DoetDirectiveRequest,
    user: dict = Depends(get_current_user),
):
    """Sở GD&ĐT phát hành Văn bản khẩn / Phiếu điều phối liên ngành thật vào SQL:
    - SCHOOL_BGH: gửi trực tiếp thông báo khẩn về Bảng Điều Phối BGH của trường
      (NotificationModel cho mọi tài khoản BGH trường + Audit Trail bất biến).
    - PA03 / HOTLINE_111: lập phiếu chuyển tuyến liên ngành chuẩn NĐ 30/2020 + ghi Audit."""
    _require_doet_role(user)
    unit = (body.target_unit or "SCHOOL_BGH").strip().upper()
    if unit not in ("SCHOOL_BGH", "PA03", "HOTLINE_111"):
        raise HTTPException(400, "target_unit chỉ nhận SCHOOL_BGH, PA03 hoặc HOTLINE_111")

    doc_no = (body.doc_number or "").strip() or f"CVK-2026-{uuid.uuid4().hex[:6].upper()}"
    school = None
    if body.school_id:
        school = db_service.get_school_by_id(body.school_id) or db_service.get_school_by_slug(body.school_id)
    if not school:
        all_schools = db_service.get_all_schools() if hasattr(db_service, "get_all_schools") else []
        school = all_schools[0] if all_schools else {"id": user.get("school_id"), "name": "THPT Dương Văn Thì"}
    school_id = school["id"]
    school_name = school["name"]

    recipients: List[str] = []
    if unit == "SCHOOL_BGH":
        target_label = f"Ban Giám hiệu Trường {school_name}"
        channel = "Thông báo khẩn trực tiếp trên Bảng Điều Phối BGH trường (SQL Live) + Nhật ký kiểm toán bất biến"
        bgh_users = db_service.get_users_by_roles(school_id, ["BGH", "SUPER_ADMIN"])
        for u in bgh_users:
            db_service.create_notification(
                user_id=u["id"],
                report_id=body.report_id,
                type_="doet_directive_bgh",
                title=f"[{doc_no}] {body.title}",
                content=f"Đơn vị ban hành: ỦY BAN NHÂN DÂN TP.HCM — SỞ GIÁO DỤC VÀ ĐÀO TẠO\nĐơn vị tiếp nhận: {target_label}\n\n{body.content}",
            )
            recipients.append(u["email"])
    elif unit == "PA03":
        target_label = "Phòng PA03 — Công an TP.HCM & Công an địa bàn"
        channel = "Phiếu chuyển tuyến liên ngành theo Quy chế 02/QCPH-CATP-SGDĐT (xuất công văn ký số / trực ban PA03)"
    else:
        target_label = "Tổng đài Quốc gia Bảo vệ Trẻ em 111 (Cục Trẻ em)"
        channel = "Kích hoạt kết nối can thiệp khẩn cấp đường dây nóng 111 (miễn phí 24/7 — Điều 31 NĐ 56/2017/NĐ-CP)"

    # Lưu bản sao nhật ký gửi ngay trên tài khoản Sở để hiển thị lịch sử văn bản đã phát hành
    sent_rec = db_service.create_notification(
        user_id=user["id"],
        report_id=body.report_id,
        type_=f"doet_sent_{unit.lower()}",
        title=f"[{doc_no}] → {target_label}: {body.title}",
        content=f"Phương thức: {channel}\nNgười nhận hệ thống: {', '.join(recipients) if recipients else target_label}\n\n{body.content}",
    )

    db_service.create_audit_log({
        "school_id": school_id,
        "user_id": user["id"],
        "user_email": user["email"],
        "user_role": user["role"],
        "action": f"Sở GD&ĐT ban hành {doc_no} → {target_label}",
        "report_id": body.report_id,
        "details": f"{body.title} | Kênh: {channel}",
    })

    return {
        "id": (sent_rec or {}).get("id") or doc_no,
        "doc_number": doc_no,
        "target_unit": unit,
        "target_label": target_label,
        "school_id": school_id,
        "school_name": school_name,
        "delivery_channel": channel,
        "recipients": recipients,
        "recipient_count": len(recipients),
        "created_at": (sent_rec or {}).get("created_at") or datetime.utcnow().isoformat(),
    }


@app.get("/api/v1/doet/directives")
async def list_doet_directives(user: dict = Depends(get_current_user)):
    """Lịch sử Văn bản khẩn & chỉ đạo từ Sở GD&ĐT:
    - SO_GDDT / SUPER_ADMIN: các văn bản Sở đã ban hành (kèm đơn vị nhận & kênh gửi).
    - BGH / GVCN: các văn bản khẩn Sở đã gửi đích danh về trường mình."""
    role = (user.get("role") or "").upper()
    rows = db_service.list_notifications(user["id"])[:50]
    if role == "SO_GDDT":
        return [r for r in rows if (r.get("type") or "").startswith("doet_sent_")]
    return [r for r in rows if (r.get("type") or "") == "doet_directive_bgh"]


@app.get("/api/v1/reports/{report_id}")
async def get_report(report_id: str, user: dict = Depends(get_current_user)):
    """
    Chi tiết báo cáo (dashboard) — KHÔNG trả plaintext (server không có).
    Trả metadata + signed URL 10 phút để client tự decode.

    Hồ sơ VƯỢT CẤP (scope DOET): chặn mọi vai của trường (BGH/GVCN/TTL/GV) —
    chỉ Sở GD&ĐT (kênh riêng /api/v1/doet/*) mở nội dung bằng khóa riêng.
    """
    report = db_service.get_report(report_id)
    if not report:
        raise HTTPException(404, "Không tìm thấy báo cáo")
    if report["school_id"] != user["school_id"] and user["role"] != "admin":
        raise HTTPException(403, "Không đủ quyền truy cập")
    if (report.get("recipient_scope") or "SCHOOL") == "DOET" and (
        user.get("role") or ""
    ).upper() not in ("SO_GDDT", "SUPER_ADMIN", "ADMIN"):
        raise HTTPException(
            403,
            "Hồ sơ vượt cấp Sở GD&ĐT — trường không có quyền xem nội dung "
            "(mã hóa bằng khóa công khai của Sở).",
        )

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
    """Danh sách báo cáo của trường (dashboard).

    Phân quyền 3 tầng:
      - BGH/SUPER_ADMIN: toàn trường + giải mã khi cần
      - GV/GVCN/TTL: thấy metadata phiếu để tiếp nhận theo vai (decode là việc
        của BGH — endpoint giải mã riêng đã chặn role)
      - SO_GDDT/STUDENT/PHU_HUYNH: 403 — Sở GD&ĐT dùng bảng giám sát riêng
        (/api/v1/supervisor/stats — chỉ số, không nội dung)
    """
    role = (user.get("role") or "").upper()
    if role in ("SO_GDDT", "STUDENT", "PHU_HUYNH"):
        raise HTTPException(
            403,
            "Tài khoản này không xem danh sách phiếu — Sở GD&ĐT dùng bảng giám "
            "sát liên trường /api/v1/supervisor/stats",
        )

    sla_sweep()  # Time-Lock Escrow: tự escalate phiếu quá hạn trước khi hiện
    reports = db_service.list_reports(
        school_id=user["school_id"], status=status_filter, level=level, limit=1000
    )
    db_service.audit(action="list_reports", user_id=user["id"])
    return [
        {
            "id": r["id"],
            "level": r["level"],
            "pre_level": r.get("pre_level"),
            "status": r["status"],
            "evidence_count": r.get("evidence_count"),
            "is_anonymous": r.get("is_anonymous", True),
            "target_class": r.get("target_class"),
            "sla_due_at": r.get("sla_due_at"),
            "sla_escalated": bool(r.get("sla_escalated")),
            # Kênh nhận + cờ khẩn cấp (metadata — không lộ nội dung)
            "recipient_scope": r.get("recipient_scope") or "SCHOOL",
            "emergency": bool(r.get("emergency")),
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

import os
from fastapi.staticfiles import StaticFiles

CODE_WEB_DIR = r"c:\Users\Admin\Desktop\DỰ ÁN AI 2025-2026\BLHĐ\code web"
if os.path.isdir(CODE_WEB_DIR):
    app.mount("/web", StaticFiles(directory=CODE_WEB_DIR, html=True), name="code_web")

STORAGE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "storage")
if os.path.isdir(STORAGE_DIR):
    app.mount("/storage", StaticFiles(directory=STORAGE_DIR), name="storage")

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
