# -*- coding: utf-8 -*-
"""
Engine + session + init_db của web-khao-sat (độc lập với steg-shield).

DATABASE_URL lấy từ env; thiếu → SQLite ./web_khao_sat.db trong thư mục web-khao-sat.
Test dùng `sqlite:///:memory:` → StaticPool để mọi connection dùng chung 1 DB trong RAM.
"""
from __future__ import annotations

import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

load_dotenv()  # .env cùng thư mục làm việc — không có thì env thường vẫn chạy


def get_database_url() -> str:
    return os.environ.get("DATABASE_URL", "sqlite:///./web_khao_sat.db")


_URL = get_database_url()
_connect_args = {"check_same_thread": False} if _URL.startswith("sqlite") else {}
_kwargs: dict = {"connect_args": _connect_args}
if _URL == "sqlite:///:memory:":
    # Test: 1 DB RAM duy nhất dùng chung cho mọi connection trong process
    _kwargs["poolclass"] = StaticPool

engine = create_engine(_URL, **_kwargs)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> list[str]:
    """create_all + auto-seed admin nếu bảng rỗng.

    Trả về danh sách cảnh báo (in ra console lúc startup):
      - admin đang dùng email/mật khẩu mặc định từ .env.example
      - SECRET_KEY rơi về giá trị tạm (token login vỡ khi restart)
    """
    from .models import AdminUser, Base  # import muộn tránh vòng
    from .security import DEFAULT_ADMIN_EMAIL, DEFAULT_ADMIN_PASSWORD, hash_password

    Base.metadata.create_all(bind=engine)
    warnings: list[str] = []
    with Session(engine) as db:
        if db.query(AdminUser).count() == 0:
            email = os.environ.get("ADMIN_EMAIL", DEFAULT_ADMIN_EMAIL)
            password = os.environ.get("ADMIN_PASSWORD", DEFAULT_ADMIN_PASSWORD)
            if email == DEFAULT_ADMIN_EMAIL or password == DEFAULT_ADMIN_PASSWORD:
                warnings.append(
                    "!!! CANH BAO: dang dung EMAIL/MAT KHAU ADMIN MAC DINH "
                    f"({DEFAULT_ADMIN_EMAIL} / {DEFAULT_ADMIN_PASSWORD}). "
                    "DOI lai trong file .env TRUOC KHI PHAT THAT."
                )
            db.add(AdminUser(email=email, password_hash=hash_password(password)))
            db.commit()
    secret = os.environ.get("SECRET_KEY")
    if not secret or secret == "doi-khoa-nay-di-sinh-1-khoa-bang-secrets-token_urlsafe":
        warnings.append(
            "!!! CANH BAO: SECRET_KEY thieu/ghi chu mac dinh -> dung khoa TAM, "
            "token login se vo hieu khi restart. Dat SECRET_KEY trong .env."
        )
    return warnings
