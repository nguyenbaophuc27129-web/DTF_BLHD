"""
STEG-SHIELD 3.0 Real Relational Database Layer
SQLAlchemy ORM + PostgreSQL (with resilient SQLite fallback for local standalone).
Full RBAC, Zero-Knowledge Keypair storage, Reports, and Immutable Audit Trail.
"""
import os
import uuid
import datetime
from typing import Optional, List, Dict, Any, Tuple

from sqlalchemy import (
    create_engine, Column, String, Integer, Float, Boolean, DateTime, Text, ForeignKey, inspect
)
from sqlalchemy.orm import declarative_base, sessionmaker, relationship, Session
from passlib.context import CryptContext
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
Base = declarative_base()


# ==============================================================================
# SQLALCHEMY MODELS
# ==============================================================================

class SchoolModel(Base):
    __tablename__ = "schools"

    id = Column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    slug = Column(String(100), unique=True, nullable=False, index=True)
    public_key = Column(Text, nullable=False)
    encrypted_private_key = Column(Text, nullable=False)
    # Zero-knowledge: salt PBKDF2 công khai + bcrypt(SHA-256(AES key)) của mã bảo mật trường
    key_version = Column(Integer, default=1)
    kdf_salt = Column(Text, nullable=True)
    secret_challenge_hash = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    users = relationship("UserModel", back_populates="school", cascade="all, delete-orphan")
    reports = relationship("ReportModel", back_populates="school", cascade="all, delete-orphan")


class UserModel(Base):
    __tablename__ = "users"

    id = Column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String(255), unique=True, nullable=False, index=True)
    username = Column(String(100), nullable=True)
    full_name = Column(String(255), nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False, default="GVCN")  # SUPER_ADMIN, BGH, GVCN
    school_id = Column(String(64), ForeignKey("schools.id", ondelete="CASCADE"), nullable=True)
    assigned_class = Column(String(50), nullable=True)  # e.g. "10A1", "11A3", "ALL"
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    school = relationship("SchoolModel", back_populates="users")


class ReportModel(Base):
    __tablename__ = "reports"

    id = Column(String(64), primary_key=True, default=lambda: f"RPT-2026-{uuid.uuid4().hex[:6].upper()}")
    school_id = Column(String(64), ForeignKey("schools.id", ondelete="CASCADE"), nullable=False, index=True)
    target_class = Column(String(50), nullable=False, index=True)
    severity_level = Column(Integer, default=1)  # 1 to 4
    stego_image_path = Column(String(500), nullable=False)
    report_hash = Column(String(128), nullable=False, index=True)
    encrypted_payload = Column(Text, nullable=True)
    sanitized_summary = Column(Text, nullable=True)
    sanitized_location = Column(String(255), nullable=True)
    sanitized_time = Column(String(255), nullable=True)
    sanitized_behavior = Column(String(255), nullable=True)
    sanitized_target = Column(String(255), nullable=True)
    trust_score = Column(Float, default=90.0)
    status = Column(String(50), default="NEW")  # NEW, MONITORING, DISPATCHED, RESOLVED
    exposure_level = Column(Integer, default=0)  # 0 to 3
    reporter_type = Column(String(50), default="SELF")  # SELF, FRIEND, HEARD
    created_at = Column(DateTime, default=datetime.datetime.utcnow, index=True)

    school = relationship("SchoolModel", back_populates="reports")


class AuditLogModel(Base):
    __tablename__ = "audit_logs"

    id = Column(String(64), primary_key=True, default=lambda: f"AUD-{uuid.uuid4().hex[:6].upper()}")
    school_id = Column(String(64), nullable=True, index=True)
    user_id = Column(String(64), nullable=True)
    user_email = Column(String(255), nullable=False)
    user_role = Column(String(50), nullable=False)
    action = Column(String(255), nullable=False)
    report_id = Column(String(64), nullable=True, index=True)
    details = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, index=True)


class PostModel(Base):
    """Bài đăng cổng học tập (mô phỏng K12Online) — nội dung ngụy trang,
    TÁCH BIỆT hoàn toàn với bảng reports của hệ STEG-SHIELD."""
    __tablename__ = "posts"

    id = Column(String(64), primary_key=True, default=lambda: f"PST-{uuid.uuid4().hex[:8]}")
    school_id = Column(String(64), ForeignKey("schools.id", ondelete="CASCADE"), nullable=False, index=True)
    # Không khóa ngoại — tài khoản bị xóa vẫn giữ bài; quyền sửa/xóa tra cứu runtime
    author_id = Column(String(64), nullable=False)
    author_name = Column(String(255), nullable=False)
    post_type = Column(String(20), nullable=False, index=True)  # BAI_GIANG|BAI_TAP|THONG_BAO|HOC_LIEU
    subject = Column(String(100), nullable=True)
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=True)
    target_class = Column(String(50), nullable=False, default="ALL", index=True)
    deadline = Column(DateTime, nullable=True)  # chỉ BAI_TAP — hạn nộp
    link_url = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)


# ==============================================================================
# DATABASE ENGINE & SESSION FACTORY
# ==============================================================================

def get_database_url() -> str:
    from app.core.config import settings
    # 1. Environment variable
    db_url = os.getenv("DATABASE_URL")
    if db_url:
        return db_url
    if getattr(settings, "SUPABASE_DB_URL", None):
        return settings.SUPABASE_DB_URL
    return "postgresql://postgres:postgres@localhost:5432/stegshield"


def create_resilient_engine():
    target_url = get_database_url()
    try:
        if target_url.startswith("postgres"):
            eng = create_engine(target_url, pool_pre_ping=True, connect_args={"connect_timeout": 3})
            with eng.connect():
                pass
            print(f"[Database] Connected to PostgreSQL successfully at {target_url.split('@')[-1]}")
            return eng
    except Exception as e:
        print("[Database] PostgreSQL not connected. Using local SQLite 'stegshield.db'")
    
    sqlite_url = "sqlite:///./stegshield.db"
    eng = create_engine(sqlite_url, connect_args={"check_same_thread": False})
    return eng


engine = create_resilient_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ==============================================================================
# CRYPTO HELPERS FOR SCHOOL KEYS
# ==============================================================================

def generate_rsa_keypair(passphrase: str = "BGH@2026") -> Tuple[str, str]:
    """Tạo cặp khóa RSA 2048-bit; khóa bí mật được mã hóa bằng mật khẩu cấp 2 BGH."""
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048
    )
    # Export public key PEM
    public_pem = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    ).decode("utf-8")

    # Export private key PEM encrypted with passphrase
    encrypted_private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.BestAvailableEncryption(passphrase.encode("utf-8"))
    ).decode("utf-8")

    return public_pem, encrypted_private_pem


def unlock_private_key(encrypted_pem: str, passphrase: str) -> str:
    """Giải mã khóa bí mật RSA khi BGH nhập đúng passphrase."""
    try:
        priv_key = serialization.load_pem_private_key(
            encrypted_pem.encode("utf-8"),
            password=passphrase.encode("utf-8")
        )
        decrypted_pem = priv_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        ).decode("utf-8")
        return decrypted_pem
    except Exception as e:
        raise ValueError("Mật khẩu cấp 2 của Ban Giám Hiệu không chính xác.") from e


# ==============================================================================
# DATABASE SERVICE (SINGLETON WRAPPER)
# ==============================================================================

class DatabaseService:
    def __init__(self):
        self.init_db()

    def init_db(self):
        Base.metadata.create_all(bind=engine)
        self._migrate_sqlite_school_zk_columns()
        self.seed_defaults()

    def _migrate_sqlite_school_zk_columns(self):
        """SQLite cũ chưa có cột ZK (kdf_salt...) — thêm nếu thiếu, giữ nguyên dữ liệu."""
        if engine.url.get_backend_name() != "sqlite":
            return
        insp = inspect(engine)
        cols = {c["name"] for c in insp.get_columns("schools")}
        stmts = []
        if "key_version" not in cols:
            stmts.append("ALTER TABLE schools ADD COLUMN key_version INTEGER DEFAULT 1")
        if "kdf_salt" not in cols:
            stmts.append("ALTER TABLE schools ADD COLUMN kdf_salt TEXT")
        if "secret_challenge_hash" not in cols:
            stmts.append("ALTER TABLE schools ADD COLUMN secret_challenge_hash TEXT")
        if stmts:
            from sqlalchemy import text as _text
            with engine.begin() as conn:
                for s in stmts:
                    conn.execute(_text(s))

    def seed_defaults(self):
        db: Session = SessionLocal()
        try:
            # 1. Seed School THPT Dương Văn Thì
            school = db.query(SchoolModel).filter(SchoolModel.slug == "thpt-duong-van-thi").first()
            if not school:
                pub_key, enc_priv_key = generate_rsa_keypair("BGH@2026")
                school = SchoolModel(
                    id=str(uuid.uuid4()),
                    name="THPT Dương Văn Thì",
                    slug="thpt-duong-van-thi",
                    public_key=pub_key,
                    encrypted_private_key=enc_priv_key,
                    is_active=True
                )
                db.add(school)
                db.commit()
                db.refresh(school)
                # School created
                pass

            # Zero-knowledge cho SQLite local: salt PBKDF2 công khai + challenge
            # của mã bảo mật demo "MA-BAO-MAT-2026" (khớp lib/crypto.ts 150.000 vòng).
            # PROD (Supabase) dùng giá trị từ seed_pilot.py — không đụng vào ở đây.
            if not school.kdf_salt:
                import base64 as _b64
                import hashlib as _hashlib
                from app.core.config import settings as _settings
                demo_salt = _b64.b64encode(b"DVT-Pilot-Salt26").decode()  # 16 byte, công khai
                demo_secret = "MA-BAO-MAT-2026"
                key_bits = _hashlib.pbkdf2_hmac(
                    "sha256", demo_secret.encode("utf-8"),
                    _b64.b64decode(demo_salt), _settings.KDF_ITERATIONS, dklen=32,
                )
                challenge = _hashlib.sha256(key_bits).hexdigest()
                school.kdf_salt = demo_salt
                school.key_version = 1
                school.secret_challenge_hash = pwd_context.hash(challenge)
                db.commit()
                db.refresh(school)

            # 2. Seed Users
            users_to_seed = [
                {
                    "email": "admin@stegshield.edu.vn",
                    "full_name": "Quản Trị Viên Hệ Thống",
                    "role": "SUPER_ADMIN",
                    "password": "Admin@2026",
                    "school_id": school.id,
                    "assigned_class": "ALL",
                },
                {
                    "email": "bgh@duongvanthi.edu.vn",
                    "full_name": "Thầy Lê Văn Hùng (Hiệu Trưởng)",
                    "role": "BGH",
                    "password": "Bgh@2026",
                    "school_id": school.id,
                    "assigned_class": "ALL",
                },
                {
                    "email": "gv10a1@duongvanthi.edu.vn",
                    "full_name": "Cô Nguyễn Thu Trang (GVCN 10A1)",
                    "role": "GVCN",
                    "password": "Gvcn@2026",
                    "school_id": school.id,
                    "assigned_class": "10A1",
                },
                {
                    "email": "gv11a3@duongvanthi.edu.vn",
                    "full_name": "Thầy Trần Hoàng Nam (GVCN 11A3)",
                    "role": "GVCN",
                    "password": "Gvcn@2026",
                    "school_id": school.id,
                    "assigned_class": "11A3",
                },
                {
                    "email": "sogddt@hcm.edu.vn",
                    "full_name": "Chuyên viên Sở GD&ĐT TP.HCM",
                    "role": "SO_GDDT",
                    "password": "SoGDDT@2026",
                    "school_id": school.id,
                    "assigned_class": "ALL",
                },
                # ===== HỌC SINH (đăng nhập cổng học tập bằng username) =====
                {
                    "email": "nguyenvanan@hs.duongvanthi.edu.vn",
                    "full_name": "Nguyễn Văn An",
                    "role": "STUDENT",
                    "password": "An@2026",
                    "school_id": school.id,
                    "assigned_class": "11A1",
                },
                {
                    "email": "tran_thi_binh@hs.duongvanthi.edu.vn",
                    "full_name": "Trần Thị Bình",
                    "role": "STUDENT",
                    "password": "Binh@2026",
                    "school_id": school.id,
                    "assigned_class": "11A1",
                },
                {
                    "email": "le_bao_chau@hs.duongvanthi.edu.vn",
                    "full_name": "Lê Bảo Châu",
                    "role": "STUDENT",
                    "password": "Chau@2026",
                    "school_id": school.id,
                    "assigned_class": "10A4",
                },
                # ===== PHỤ HUYNH (đăng nhập bằng số điện thoại) =====
                {
                    "email": "0912345678@ph.duongvanthi.edu.vn",
                    "full_name": "Phụ huynh em Nguyễn Văn An (10A1)",
                    "role": "PHU_HUYNH",
                    "password": "Phuhuynh@2026",
                    "school_id": school.id,
                    "assigned_class": "11A1",
                },
            ]

            for u_data in users_to_seed:
                existing = db.query(UserModel).filter(UserModel.email == u_data["email"].lower()).first()
                if not existing:
                    u = UserModel(
                        id=str(uuid.uuid4()),
                        email=u_data["email"].lower(),
                        username=u_data["email"].split("@")[0],
                        full_name=u_data["full_name"],
                        password_hash=pwd_context.hash(u_data["password"]),
                        role=u_data["role"],
                        school_id=u_data["school_id"],
                        assigned_class=u_data["assigned_class"],
                        is_active=True
                    )
                    db.add(u)
            db.commit()

            # 3. Seed "cổng học tập như thật" (mô phỏng K12Online):
            #    ~20 GV (4 GVCN mới + 14 GV bộ môn) + ~102 HS, mật khẩu chung Dvt@2026.
            #    Idempotent theo email — chạy lần 2+ bỏ qua hoàn toàn (không hash bcrypt).
            #    Lưu ý: báo cáo/verify KHÔNG bị đụng tới — đây chỉ nội dung cổng học tập.
            from app.core.seed_data import TEACHER_SEEDS, build_student_seeds, SHARED_PASSWORD

            existing_users = db.query(UserModel).all()
            reserved: set = set()
            for u in existing_users:
                if u.username:
                    reserved.add(u.username.lower())
                reserved.add(u.email.split("@")[0].lower())
            # GV đang được thêm trong lần chạy này chưa nằm trong DB → reserve trước
            # để username học sinh không trùng email-local của GV.
            reserved |= {t["email"].split("@")[0].lower() for t in TEACHER_SEEDS}

            school_accounts = [
                {
                    "email": t["email"],
                    "username": t["email"].split("@")[0],
                    "full_name": t["full_name"],
                    "role": t["role"],
                    "assigned_class": t["assigned_class"],
                    "password": SHARED_PASSWORD,
                    "school_id": school.id,
                }
                for t in TEACHER_SEEDS
            ] + [
                {
                    "email": s["email"],
                    "username": s["username"],
                    "full_name": s["full_name"],
                    "role": s["role"],
                    "assigned_class": s["assigned_class"],
                    "password": s["password"],
                    "school_id": school.id,
                }
                for s in build_student_seeds(reserved=reserved)
            ]

            for u_data in school_accounts:
                existing = db.query(UserModel).filter(UserModel.email == u_data["email"].lower()).first()
                if not existing:
                    db.add(UserModel(
                        id=str(uuid.uuid4()),
                        email=u_data["email"].lower(),
                        username=u_data["username"],
                        full_name=u_data["full_name"],
                        password_hash=pwd_context.hash(u_data["password"]),
                        role=u_data["role"],
                        school_id=u_data["school_id"],
                        assigned_class=u_data["assigned_class"],
                        is_active=True
                    ))
            db.commit()

            # 4. Seed nội dung cổng học tập (bài giảng/bài tập/học liệu/thông báo)
            self.seed_posts(school)
            # Không chèn dữ liệu mẫu giả (mock/fake) cho BÁO CÁO — để người dùng
            # gửi báo cáo thật và lưu vào SQL thật. Posts trên KHÔNG phải báo cáo.

        finally:
            db.close()

    def seed_posts(self, school) -> None:
        """Seed bài đăng cổng học tập — CHỈ khi bảng posts của trường còn rỗng."""
        db: Session = SessionLocal()
        try:
            existing = db.query(PostModel).filter(PostModel.school_id == school.id).first()
            if existing:
                return

            from datetime import timedelta
            from app.core.seed_data import POST_SEEDS

            users = db.query(UserModel).filter(UserModel.school_id == school.id).all()
            by_email = {u.email: u for u in users}
            now = datetime.datetime.utcnow()

            for p in POST_SEEDS:
                author = by_email.get(p["author"].lower())
                if not author:
                    print(f"[Seed posts] Bỏ qua bài '{p['title']}' — thiếu tác giả {p['author']}")
                    continue
                deadline = None
                if p.get("deadline_days") is not None:
                    deadline = now + timedelta(days=int(p["deadline_days"]))
                db.add(PostModel(
                    id=f"PST-{uuid.uuid4().hex[:8]}",
                    school_id=school.id,
                    author_id=author.id,
                    author_name=author.full_name,
                    post_type=p["post_type"],
                    subject=p.get("subject", ""),
                    title=p["title"],
                    content=p["content"],
                    target_class=p["target_class"],
                    deadline=deadline,
                    # days_ago 0-28: bài đăng rải trong tháng — như cổng trường thật
                    created_at=now - timedelta(days=int(p["days_ago"])),
                ))
            db.commit()
            print(f"[Seed posts] Đã seed {len(POST_SEEDS)} bài cổng học tập cho {school.name}")
        finally:
            db.close()

    # ===================== SCHOOLS =====================
    def get_school_by_id(self, school_id: str) -> Optional[Dict[str, Any]]:
        db = SessionLocal()
        try:
            s = db.query(SchoolModel).filter(SchoolModel.id == school_id).first()
            if not s:
                return None
            return {
                "id": s.id,
                "name": s.name,
                "slug": s.slug,
                "public_key": s.public_key,
                "encrypted_private_key": s.encrypted_private_key,
                "key_version": s.key_version or 1,
                "kdf_salt": s.kdf_salt,
                "secret_challenge_hash": s.secret_challenge_hash,
                "is_active": s.is_active,
                "created_at": s.created_at.isoformat() if s.created_at else None
            }
        finally:
            db.close()

    def get_school_by_slug(self, slug: str) -> Optional[Dict[str, Any]]:
        db = SessionLocal()
        try:
            s = db.query(SchoolModel).filter(SchoolModel.slug == slug).first()
            if not s:
                return None
            return {
                "id": s.id,
                "name": s.name,
                "slug": s.slug,
                "public_key": s.public_key,
                "encrypted_private_key": s.encrypted_private_key,
                "is_active": s.is_active,
                "key_version": s.key_version or 1,
                "kdf_salt": s.kdf_salt,
                "secret_challenge_hash": s.secret_challenge_hash,
                "created_at": s.created_at.isoformat() if s.created_at else None
            }
        finally:
            db.close()

    def get_all_schools(self) -> List[Dict[str, Any]]:
        db = SessionLocal()
        try:
            schools = db.query(SchoolModel).filter(SchoolModel.is_active == True).all()
            return [
                {
                    "id": s.id,
                    "name": s.name,
                    "slug": s.slug,
                    "public_key": s.public_key,
                    "created_at": s.created_at.isoformat() if s.created_at else None
                }
                for s in schools
            ]
        finally:
            db.close()

    def create_school(self, name: str, slug: str, passphrase: str = "BGH@2026") -> Dict[str, Any]:
        db = SessionLocal()
        try:
            pub_key, enc_priv_key = generate_rsa_keypair(passphrase)
            school = SchoolModel(
                id=str(uuid.uuid4()),
                name=name,
                slug=slug,
                public_key=pub_key,
                encrypted_private_key=enc_priv_key,
                is_active=True
            )
            db.add(school)
            db.commit()
            db.refresh(school)
            return {
                "id": school.id,
                "name": school.name,
                "slug": school.slug,
                "public_key": school.public_key,
            }
        finally:
            db.close()

    # ===================== USERS =====================
    def get_user(self, user_id: str) -> Optional[Dict[str, Any]]:
        db = SessionLocal()
        try:
            u = db.query(UserModel).filter(UserModel.id == user_id).first()
            if not u:
                return None
            return {
                "id": u.id,
                "email": u.email,
                "username": u.username,
                "full_name": u.full_name,
                "password_hash": u.password_hash,
                "role": u.role,
                "school_id": u.school_id,
                "assigned_class": u.assigned_class,
                "is_active": u.is_active,
                "created_at": u.created_at,
            }
        finally:
            db.close()

    def get_user_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        """Đăng nhập học sinh (username) / phụ huynh (SĐT) — cổng học tập."""
        db = SessionLocal()
        try:
            u = db.query(UserModel).filter(UserModel.username == username.lower().strip()).first()
            if not u:
                return None
            return {
                "id": u.id,
                "email": u.email,
                "username": u.username,
                "full_name": u.full_name,
                "password_hash": u.password_hash,
                "role": u.role,
                "school_id": u.school_id,
                "assigned_class": u.assigned_class,
                "is_active": u.is_active,
            }
        finally:
            db.close()

    def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        db = SessionLocal()
        try:
            u = db.query(UserModel).filter(UserModel.email == email.lower().strip()).first()
            if not u:
                return None
            return {
                "id": u.id,
                "email": u.email,
                "username": u.username,
                "full_name": u.full_name,
                "password_hash": u.password_hash,
                "role": u.role,
                "school_id": u.school_id,
                "assigned_class": u.assigned_class,
                "is_active": u.is_active,
                "created_at": u.created_at,
            }
        finally:
            db.close()

    def create_user(self, fields: Dict[str, Any]) -> Dict[str, Any]:
        db = SessionLocal()
        try:
            u = UserModel(
                id=fields.get("id") or str(uuid.uuid4()),
                email=fields["email"].lower().strip(),
                username=fields.get("username") or fields["email"].split("@")[0],
                full_name=fields["full_name"],
                password_hash=fields["password_hash"],
                role=fields.get("role", "GVCN"),
                school_id=fields.get("school_id"),
                assigned_class=fields.get("assigned_class", "10A1"),
                is_active=fields.get("is_active", True)
            )
            db.add(u)
            db.commit()
            db.refresh(u)
            return {
                "id": u.id,
                "email": u.email,
                "full_name": u.full_name,
                "role": u.role,
                "school_id": u.school_id,
                "assigned_class": u.assigned_class,
                "created_at": u.created_at
            }
        finally:
            db.close()

    def get_users_by_school(self, school_id: str) -> List[Dict[str, Any]]:
        db = SessionLocal()
        try:
            users = db.query(UserModel).filter(UserModel.school_id == school_id).all()
            return [
                {
                    "id": u.id,
                    "email": u.email,
                    "full_name": u.full_name,
                    "role": u.role,
                    "school_id": u.school_id,
                    "assigned_class": u.assigned_class,
                    "is_active": u.is_active,
                    "created_at": u.created_at.isoformat() if u.created_at else None
                }
                for u in users
            ]
        finally:
            db.close()

    def update_user_role(self, user_id: str, new_role: str, assigned_class: Optional[str] = None) -> Optional[Dict[str, Any]]:
        db = SessionLocal()
        try:
            u = db.query(UserModel).filter(UserModel.id == user_id).first()
            if not u:
                return None
            u.role = new_role
            if assigned_class is not None:
                u.assigned_class = assigned_class
            db.commit()
            db.refresh(u)
            return {
                "id": u.id,
                "email": u.email,
                "full_name": u.full_name,
                "role": u.role,
                "assigned_class": u.assigned_class
            }
        finally:
            db.close()

    # ===================== REPORTS =====================
    def create_report(self, fields: Dict[str, Any]) -> Dict[str, Any]:
        db = SessionLocal()
        try:
            rpt = ReportModel(
                id=fields.get("id") or f"RPT-2026-{uuid.uuid4().hex[:6].upper()}",
                school_id=fields["school_id"],
                target_class=fields.get("target_class", "10A1"),
                severity_level=fields.get("severity_level", 1),
                stego_image_path=fields.get("stego_image_path", ""),
                report_hash=fields.get("report_hash", ""),
                encrypted_payload=fields.get("encrypted_payload", ""),
                sanitized_summary=fields.get("sanitized_summary", ""),
                sanitized_location=fields.get("sanitized_location", ""),
                sanitized_time=fields.get("sanitized_time", ""),
                sanitized_behavior=fields.get("sanitized_behavior", ""),
                sanitized_target=fields.get("sanitized_target", ""),
                trust_score=fields.get("trust_score", 90.0),
                status=fields.get("status", "NEW"),
                exposure_level=fields.get("exposure_level", 0),
                reporter_type=fields.get("reporter_type", "SELF"),
                created_at=datetime.datetime.utcnow()
            )
            db.add(rpt)
            db.commit()
            db.refresh(rpt)
            return {
                "id": rpt.id,
                "school_id": rpt.school_id,
                "target_class": rpt.target_class,
                "severity_level": rpt.severity_level,
                "status": rpt.status,
                "sanitized_summary": rpt.sanitized_summary,
                "created_at": rpt.created_at.isoformat()
            }
        finally:
            db.close()

    def get_report(self, report_id: str) -> Optional[Dict[str, Any]]:
        db = SessionLocal()
        try:
            r = db.query(ReportModel).filter(ReportModel.id == report_id).first()
            if not r:
                return None
            return {
                "id": r.id,
                "school_id": r.school_id,
                "target_class": r.target_class,
                "severity_level": r.severity_level,
                "level": r.severity_level,
                "pre_level": r.severity_level,
                "stego_image_path": r.stego_image_path,
                "storage_path": r.stego_image_path,
                "report_hash": r.report_hash,
                "image_sha256": r.report_hash,
                "encrypted_payload": r.encrypted_payload,
                "sanitized_summary": r.sanitized_summary,
                "sanitized_location": r.sanitized_location,
                "sanitized_time": r.sanitized_time,
                "sanitized_behavior": r.sanitized_behavior,
                "sanitized_target": r.sanitized_target,
                "trust_score": r.trust_score,
                "status": r.status,
                "exposure_level": r.exposure_level,
                "reporter_type": r.reporter_type,
                "evidence_count": 1,
                "is_anonymous": True,
                "created_at": r.created_at.isoformat() if r.created_at else None
            }
        finally:
            db.close()

    def get_report_by_sha256(self, sha256_hex: str) -> Optional[Dict[str, Any]]:
        """Tra cứu công khai /verify — chỉ trả metadata, không có nội dung."""
        db = SessionLocal()
        try:
            r = db.query(ReportModel).filter(ReportModel.report_hash == sha256_hex).first()
            if not r:
                return None
            return {
                "id": r.id,
                "school_id": r.school_id,
                "level": r.severity_level,
                "status": r.status,
                "created_at": r.created_at.isoformat() if r.created_at else None
            }
        finally:
            db.close()

    def list_reports(self, school_id: str, target_class: Optional[str] = None, role: str = "BGH") -> List[Dict[str, Any]]:
        db = SessionLocal()
        try:
            query = db.query(ReportModel)
            if school_id:
                query = query.filter(ReportModel.school_id == school_id)
            
            # RBAC filter: GVCN can ONLY see reports for their assigned class
            if role == "GVCN" and target_class and target_class != "ALL":
                query = query.filter(ReportModel.target_class == target_class)
            
            reports = query.order_by(ReportModel.created_at.desc()).all()
            return [
                {
                    "id": r.id,
                    "school_id": r.school_id,
                    "target_class": r.target_class,
                    "cls": r.target_class,
                    "severity_level": r.severity_level,
                    "level": r.severity_level,
                    "stego_image_path": r.stego_image_path,
                    "report_hash": r.report_hash,
                    "encrypted_payload": r.encrypted_payload,
                    "sanitized_summary": r.sanitized_summary,
                    "sanitized_location": r.sanitized_location,
                    "sanitized_time": r.sanitized_time,
                    "sanitized_behavior": r.sanitized_behavior,
                    "sanitized_target": r.sanitized_target,
                    "trust_score": r.trust_score,
                    "status": r.status,
                    "exposure_level": r.exposure_level,
                    "reporter_type": r.reporter_type,
                    "created_at": r.created_at.isoformat() if r.created_at else None
                }
                for r in reports
            ]
        finally:
            db.close()

    def update_report(self, report_id: str, fields: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        db = SessionLocal()
        try:
            r = db.query(ReportModel).filter(ReportModel.id == report_id).first()
            if not r:
                return None
            for k, v in fields.items():
                if hasattr(r, k):
                    setattr(r, k, v)
            db.commit()
            db.refresh(r)
            return self.get_report(report_id)
        finally:
            db.close()

    # ===================== POSTS (cổng học tập) =====================
    @staticmethod
    def _post_dict(r: PostModel) -> Dict[str, Any]:
        return {
            "id": r.id,
            "school_id": r.school_id,
            "author_id": r.author_id,
            "author_name": r.author_name,
            "post_type": r.post_type,
            "subject": r.subject or "",
            "title": r.title,
            "content": r.content or "",
            "target_class": r.target_class,
            "deadline": r.deadline.isoformat() if r.deadline else None,
            "link_url": r.link_url,
            "created_at": r.created_at.isoformat() if r.created_at else None,
            "updated_at": r.updated_at.isoformat() if r.updated_at else None,
        }

    def create_post(self, fields: Dict[str, Any]) -> Dict[str, Any]:
        db = SessionLocal()
        try:
            post = PostModel(
                id=fields.get("id") or f"PST-{uuid.uuid4().hex[:8]}",
                school_id=fields["school_id"],
                author_id=fields["author_id"],
                author_name=fields.get("author_name", ""),
                post_type=fields["post_type"],
                subject=fields.get("subject", ""),
                title=fields["title"],
                content=fields.get("content", ""),
                target_class=fields.get("target_class", "ALL"),
                deadline=fields.get("deadline"),
                link_url=fields.get("link_url"),
                # Seed truyền created_at tường minh để rải ngày; API tạo mới = bây giờ
                created_at=fields.get("created_at") or datetime.datetime.utcnow(),
            )
            db.add(post)
            db.commit()
            db.refresh(post)
            return self._post_dict(post)
        finally:
            db.close()

    def get_post(self, post_id: str) -> Optional[Dict[str, Any]]:
        db = SessionLocal()
        try:
            r = db.query(PostModel).filter(PostModel.id == post_id).first()
            return self._post_dict(r) if r else None
        finally:
            db.close()

    def list_posts(
        self,
        school_id: str,
        viewer_class: Optional[str] = None,
        viewer_role: str = "STUDENT",
        post_type: Optional[str] = None,
        target_class: Optional[str] = None,
        limit: int = 200,
    ) -> List[Dict[str, Any]]:
        """Visibility theo vai (role đã normalize .upper() bởi endpoint):
        - STUDENT: bài target ALL hoặc đúng lớp mình
        - PHU_HUYNH: chỉ THONG_BAO (ALL + lớp con)
        - GV/GVCN/BGH/SO_GDDT/SUPER_ADMIN: toàn trường (luôn lọc school_id)
        """
        role = (viewer_role or "STUDENT").upper()
        db = SessionLocal()
        try:
            q = db.query(PostModel).filter(PostModel.school_id == school_id)
            if role == "STUDENT":
                q = q.filter(PostModel.target_class.in_(["ALL", viewer_class or "__none__"]))
            elif role == "PHU_HUYNH":
                q = q.filter(PostModel.post_type == "THONG_BAO")
                q = q.filter(PostModel.target_class.in_(["ALL", viewer_class or "__none__"]))
            if post_type:
                q = q.filter(PostModel.post_type == post_type.upper())
            if target_class:
                q = q.filter(PostModel.target_class == target_class)
            rows = q.order_by(PostModel.created_at.desc()).limit(limit).all()
            return [self._post_dict(r) for r in rows]
        finally:
            db.close()

    def update_post(self, post_id: str, fields: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        db = SessionLocal()
        try:
            r = db.query(PostModel).filter(PostModel.id == post_id).first()
            if not r:
                return None
            for k, v in fields.items():
                if hasattr(r, k) and k != "id" and k != "created_at":
                    setattr(r, k, v)
            r.updated_at = datetime.datetime.utcnow()
            db.commit()
            db.refresh(r)
            return self._post_dict(r)
        finally:
            db.close()

    def delete_post(self, post_id: str) -> bool:
        db = SessionLocal()
        try:
            r = db.query(PostModel).filter(PostModel.id == post_id).first()
            if not r:
                return False
            db.delete(r)
            db.commit()
            return True
        finally:
            db.close()

    # ===================== AUDIT LOGS =====================
    def create_audit_log(self, fields: Dict[str, Any]) -> Dict[str, Any]:
        db = SessionLocal()
        try:
            log = AuditLogModel(
                id=fields.get("id") or f"AUD-{uuid.uuid4().hex[:6].upper()}",
                school_id=fields.get("school_id"),
                user_id=fields.get("user_id"),
                user_email=fields.get("user_email", "system"),
                user_role=fields.get("user_role", "SYSTEM"),
                action=fields.get("action", ""),
                report_id=fields.get("report_id"),
                details=fields.get("details", ""),
                created_at=datetime.datetime.utcnow()
            )
            db.add(log)
            db.commit()
            db.refresh(log)
            return {
                "id": log.id,
                "action": log.action,
                "user_email": log.user_email,
                "user_role": log.user_role,
                "report_id": log.report_id,
                "time": log.created_at.strftime("%H:%M:%S"),
                "created_at": log.created_at.isoformat()
            }
        finally:
            db.close()

    def get_audit_logs(self, school_id: Optional[str] = None, limit: int = 50) -> List[Dict[str, Any]]:
        db = SessionLocal()
        try:
            query = db.query(AuditLogModel)
            if school_id:
                query = query.filter(AuditLogModel.school_id == school_id)
            logs = query.order_by(AuditLogModel.created_at.desc()).limit(limit).all()
            return [
                {
                    "id": l.id,
                    "action": l.action,
                    "user_email": l.user_email,
                    "actor": l.user_email.split("@")[0],
                    "user_role": l.user_role,
                    "role": l.user_role,
                    "report_id": l.report_id,
                    "details": l.details,
                    "time": l.created_at.strftime("%H:%M:%S") if l.created_at else "",
                    "created_at": l.created_at.isoformat() if l.created_at else None
                }
                for l in logs
            ]
        finally:
            db.close()

    # Backward compatibility stub
    def audit(self, action: str, user_id: Optional[str] = None, report_id: Optional[str] = None, detail: Any = None, ip: Optional[str] = None):
        user = self.get_user(user_id) if user_id else None
        self.create_audit_log({
            "school_id": user.get("school_id") if user else None,
            "user_id": user_id,
            "user_email": user.get("email") if user else "anonymous",
            "user_role": user.get("role") if user else "STUDENT",
            "action": action,
            "report_id": report_id,
            "details": str(detail) if detail else None
        })

    def upload_evidence_png(self, storage_path: str, png_bytes: bytes):
        target = os.path.join(os.getcwd(), storage_path)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "wb") as f:
            f.write(png_bytes)

    def create_signed_url(self, storage_path: str, expires_in: int = 600) -> str:
        return f"/api/files/{storage_path}"

    def get_school_name(self, school_id: str) -> Optional[str]:
        s = self.get_school_by_id(school_id)
        return s["name"] if s else None


db_service = DatabaseService()
