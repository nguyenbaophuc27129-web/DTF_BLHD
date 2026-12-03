# -*- coding: utf-8 -*-
"""
Mô hình DB của web-khao-sat — ĐỘC LẬP với steg-shield (không import, không DB chung).

SurveyResponse.answers là cột JSON (n ≤ vài nghìn phiếu; thống kê tính bằng Python
< 100ms → không cần bảng normalize theo từng câu).
"""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import JSON, DateTime, Index, Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from .survey_config import FORM_VERSION


class Base(DeclarativeBase):
    pass


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class SurveyResponse(Base):
    __tablename__ = "survey_responses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=_utcnow, index=True
    )
    role: Mapped[str] = mapped_column(String(4))  # 'hs' | 'gv'
    # Hook cho đa trường — KHÔNG render input ở form; None khi thu tại 1 trường.
    school: Mapped[str | None] = mapped_column(String(160), nullable=True)
    form_version: Mapped[str] = mapped_column(String(8), default=FORM_VERSION)
    # sha256(ip + ngày VN) — KHÔNG BAO GIỜ lưu IP thô (salt theo ngày → chống
    # theo dõi xuyên ngày, vẫn chặn được spam lặp trong 1 ngày).
    ip_hash: Mapped[str] = mapped_column(String(64))
    answers: Mapped[dict] = mapped_column(JSON)

    __table_args__ = (
        Index("ix_survey_role_created", "role", "created_at"),
    )


class AdminUser(Base):
    __tablename__ = "admin_users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(200), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(200))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)
