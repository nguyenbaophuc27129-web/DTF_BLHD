# -*- coding: utf-8 -*-
"""
Bảo mật của web-khao-sat: bcrypt, JWT HS256 24h, ip_hash riêng tư, RateLimiter.

Tách khỏi main.py để db.init_db() dùng hash_password mà không gây import vòng.
"""
from __future__ import annotations

import hashlib
import os
import time
from collections import deque
from datetime import datetime, timedelta, timezone
from typing import Any

import jwt
from passlib.context import CryptContext

# Pin bcrypt==4.0.1 (requirements.txt) — passlib 1.7.4 warning "error reading
# bcrypt version" nếu để bcrypt mới; context vẫn hoạt động đúng.
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

DEFAULT_ADMIN_EMAIL = "admin@stegshield.vn"
DEFAULT_ADMIN_PASSWORD = "steg-shield-2026"

SECRET_KEY = os.environ.get("SECRET_KEY") or (
    "tam-thoi-" + hashlib.sha256(os.uname().nodename.encode()).hexdigest()[:32]
    if hasattr(os, "uname")
    else "tam-thoi-web-khao-sat"
)
JWT_ALGORITHM = "HS256"
TOKEN_TTL_SECONDS = 86400  # 24h


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(password: str, hashed: str) -> bool:
    try:
        return pwd_context.verify(password, hashed)
    except ValueError:
        return False


def create_access_token(subject: str) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": subject,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(seconds=TOKEN_TTL_SECONDS)).timestamp()),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=JWT_ALGORITHM)


def decode_access_token(token: str) -> dict[str, Any] | None:
    """Trả về payload nếu token hợp lệ, None nếu hết hạn/sai chữ ký."""
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[JWT_ALGORITHM])
    except jwt.PyJWTError:
        return None


def ip_hash_for(ip: str, when: datetime) -> str:
    """sha256(ip + 'YYYY-MM-DD' ngày Việt Nam) — salt theo ngày VN (UTC+7).

    Không bao giờ lưu IP thô; salt theo ngày chống theo dõi xuyên ngày,
    vẫn đủ để rate-limit spam lặp trong cùng 1 ngày.
    """
    vn_day = when.astimezone(timezone(timedelta(hours=7))).strftime("%Y-%m-%d")
    return hashlib.sha256(f"{ip}|{vn_day}".encode()).hexdigest()


class RateLimiter:
    """Rate limit in-memory ~15 dòng: N request/IP trong 1 phút (deque timestamp)."""

    def __init__(self, max_requests: int = 5, window_seconds: int = 60):
        self.max = max_requests
        self.window = window_seconds
        self._hits: dict[str, deque[float]] = {}

    def allow(self, key: str) -> bool:
        now = time.monotonic()
        dq = self._hits.setdefault(key, deque())
        while dq and now - dq[0] > self.window:
            dq.popleft()
        if len(dq) >= self.max:
            return False
        dq.append(now)
        return True
