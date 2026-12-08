"""
STEG-SHIELD Auth Service
JWT HS256 + bcrypt cho dashboard giáo viên / BGH.

Học sinh KHÔNG cần tài khoản (nộp ẩn danh qua secure-portal).
"""
from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Dict

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings
from app.core.database import db_service

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
bearer_scheme = HTTPBearer(auto_error=False)


# ===================== PASSWORD =====================

def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    try:
        return pwd_context.verify(plain, hashed)
    except Exception:
        return False


# ===================== JWT =====================

def create_access_token(
    *, user_id: str, email: str, school_id: str, role: str
) -> str:
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    payload = {
        "sub": user_id,
        "email": email,
        "school_id": school_id,
        "role": role,
        "exp": expire,
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_access_token(token: str) -> Dict[str, Any]:
    try:
        return jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token không hợp lệ hoặc đã hết hạn",
        )


# ===================== FASTAPI DEPENDENCIES =====================

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> Dict[str, Any]:
    """Yêu cầu JWT hợp lệ → trả về dòng user trong DB."""
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Chưa đăng nhập",
        )
    payload = decode_access_token(credentials.credentials)
    user = db_service.get_user(payload["sub"])
    if not user and payload.get("email"):
        # Render free tier dùng SQLite ephemeral: khi redeploy/reset, seed_defaults
        # sinh UUID mới cho cùng email trong khi SECRET_KEY không đổi → tra fallback
        # theo email đã ký HS256 trong JWT để không báo 401 giữa phiên demo.
        user = db_service.get_user_by_email(payload["email"])
    if not user or not user.get("is_active"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Tài khoản không tồn tại hoặc đã bị khóa",
        )
    return user


def require_roles(*roles: str) -> Callable:
    """Chặn route theo vai trò: sai vai trò → 403."""

    async def dependency(
        user: Dict[str, Any] = Depends(get_current_user),
    ) -> Dict[str, Any]:
        if user["role"] not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Không đủ quyền truy cập",
            )
        return user

    return dependency
