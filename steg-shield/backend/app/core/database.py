"""
STEG-SHIELD 3.0 Real Relational Database Layer
SQLAlchemy ORM + PostgreSQL (with resilient SQLite fallback for local standalone).
Full RBAC, Zero-Knowledge Keypair storage, Reports, and Immutable Audit Trail.
"""
import os
import json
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

# Hai bộ tên vai trong repo (bộ chuẩn uppercase + bộ chữ cũ lowercase trong
# dữ liệu/test cũ) — get_users_by_roles quy về một chuẩn trước khi so khớp.
ROLE_ALIASES = {
    "principal": "BGH",
    "psychologist": "TTL",
    "admin": "SUPER_ADMIN",
    "gvcn": "GVCN",
    "gv": "GV",
    "bgh": "BGH",
    "ttl": "TTL",
    "super_admin": "SUPER_ADMIN",
    "so_gddt": "SO_GDDT",
    "student": "STUDENT",
    "phu_huynh": "PHU_HUYNH",
}


def canon_role(role: Optional[str]) -> str:
    return ROLE_ALIASES.get((role or "").lower().strip(), (role or "").upper())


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
    # Thông tin hành chính đơn vị & người đứng đầu (do Sở GD&ĐT quản lý phân quyền)
    unit_code = Column(String(64), nullable=True)
    address = Column(String(255), nullable=True)
    head_name = Column(String(255), nullable=True)
    head_title = Column(String(120), nullable=True)
    head_phone = Column(String(50), nullable=True)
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
    severity_level = Column(Integer, default=1)  # 1 to 4 — cấp độ hiện hành (AI chỉ nâng, không giáng)
    pre_level = Column(Integer, nullable=True)  # cấp độ pre-triage phía học sinh trước khi AI tinh chỉnh
    stego_image_path = Column(String(500), nullable=False)
    report_hash = Column(String(128), nullable=False, index=True)
    # Cầu truy vết 2 chiều: học sinh giữ mã này (VD "DVT-904") để hỏi tiến độ
    # / bổ sung bằng chứng mà vẫn ẩn danh 100% — không kèm bất kỳ định danh nào.
    tracking_code = Column(String(20), nullable=True, unique=True, index=True)
    # Kênh nhận hồ sơ: SCHOOL (trường giải mã bằng mã bảo mật trường) hoặc
    # DOET (vượt cấp Sở GD&ĐT — AES key ngẫu nhiên bọc RSA, trường mù hoàn toàn)
    recipient_scope = Column(String(20), default="SCHOOL")
    # AES key bọc bằng RSA-OAEP-256 khóa công khai Sở (chỉ scope DOET)
    wrapped_key = Column(Text, nullable=True)
    # Cờ KHẨN CẤP học sinh bấm — boolean định tuyến điều phối, KHÔNG phải nội dung
    # (giữ nguyên zero-knowledge: server chỉ biết CÓ bấm, không biết nội dung)
    emergency = Column(Boolean, default=False)
    evidence_count = Column(Integer, default=1)
    client_meta = Column(Text, nullable=True)  # JSON: key_version, capacity_used_bytes...
    # Time-Lock Escrow: hạn xử lý SLA theo cấp — quá hạn mà chưa "resolved"
    # → hệ thống TỰ ĐỘNG đánh dấu escalated + báo lên cấp giám sát (Sở GD&ĐT).
    sla_due_at = Column(DateTime, nullable=True)
    sla_escalated = Column(Boolean, default=False)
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


class NotificationModel(Base):
    """Thông báo in-app cho GV/BGH/TTL — điều phối theo cấp độ."""
    __tablename__ = "notifications"

    id = Column(String(64), primary_key=True, default=lambda: f"NTF-{uuid.uuid4().hex[:8]}")
    user_id = Column(String(64), nullable=False, index=True)
    report_id = Column(String(64), nullable=True, index=True)
    type = Column(String(50), nullable=False, default="new_report")
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=True)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, index=True)


class DispatchModel(Base):
    """Bản ghi điều phối — ai được nhận cảnh báo cho phiếu nào (hỗ trợ tái điều phối)."""
    __tablename__ = "dispatches"

    id = Column(String(64), primary_key=True, default=lambda: f"DSP-{uuid.uuid4().hex[:8]}")
    report_id = Column(String(64), nullable=False, index=True)
    level = Column(Integer, nullable=False)
    target_roles = Column(String(255), nullable=True)  # "GVCN,BGH" — chuỗi role chuẩn hóa
    created_at = Column(DateTime, default=datetime.datetime.utcnow, index=True)


class FeedbackModel(Base):
    """GV chấm lại AI (đúng/sai) — vòng lặp retrain; sample_text chỉ khi GV đồng ý."""
    __tablename__ = "feedback"

    id = Column(String(64), primary_key=True, default=lambda: f"FBK-{uuid.uuid4().hex[:8]}")
    report_id = Column(String(64), nullable=False, index=True)
    user_id = Column(String(64), nullable=True)
    is_correct = Column(Boolean, default=True)
    suggested_level = Column(Integer, nullable=True)
    comment = Column(Text, nullable=True)
    sample_text = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, index=True)


class PcccDeviceModel(Base):
    """Thiết bị điện thoại/máy tính của cán bộ được phân quyền nhận chuông PCCC 1 chạm.
    Tự động lưu khi thầy cô bấm 'Cài app PCCC (1 chạm)'."""
    __tablename__ = "pccc_devices"

    id = Column(String(64), primary_key=True, default=lambda: f"DEV-{uuid.uuid4().hex[:8].upper()}")
    school_id = Column(String(64), nullable=False, index=True)
    user_id = Column(String(64), nullable=True, index=True)
    user_email = Column(String(255), nullable=False)
    user_name = Column(String(255), nullable=False)
    user_role = Column(String(50), nullable=False)
    device_key = Column(String(128), nullable=False, unique=True, index=True)
    device_label = Column(String(255), nullable=True)
    platform = Column(String(64), nullable=True)
    permission_state = Column(String(32), default="granted")
    push_endpoint = Column(Text, nullable=True)
    push_p256dh = Column(Text, nullable=True)
    push_auth = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    last_seen_at = Column(DateTime, default=datetime.datetime.utcnow)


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
        self._migrate_sqlite_report_columns()
        self.seed_defaults()

    def _migrate_sqlite_school_zk_columns(self):
        """SQLite cũ chưa có cột ZK (kdf_salt...) / cột truy vết + SLA trên reports
        — thêm nếu thiếu, giữ nguyên dữ liệu."""
        if engine.url.get_backend_name() != "sqlite":
            return
        insp = inspect(engine)
        stmts = []
        cols = {c["name"] for c in insp.get_columns("schools")}
        if "key_version" not in cols:
            stmts.append("ALTER TABLE schools ADD COLUMN key_version INTEGER DEFAULT 1")
        if "kdf_salt" not in cols:
            stmts.append("ALTER TABLE schools ADD COLUMN kdf_salt TEXT")
        if "secret_challenge_hash" not in cols:
            stmts.append("ALTER TABLE schools ADD COLUMN secret_challenge_hash TEXT")
        if "unit_code" not in cols:
            stmts.append("ALTER TABLE schools ADD COLUMN unit_code VARCHAR(64)")
        if "address" not in cols:
            stmts.append("ALTER TABLE schools ADD COLUMN address VARCHAR(255)")
        if "head_name" not in cols:
            stmts.append("ALTER TABLE schools ADD COLUMN head_name VARCHAR(255)")
        if "head_title" not in cols:
            stmts.append("ALTER TABLE schools ADD COLUMN head_title VARCHAR(120)")
        if "head_phone" not in cols:
            stmts.append("ALTER TABLE schools ADD COLUMN head_phone VARCHAR(50)")
        if insp.has_table("reports"):
            rpt_cols = {c["name"] for c in insp.get_columns("reports")}
            if "pre_level" not in rpt_cols:
                stmts.append("ALTER TABLE reports ADD COLUMN pre_level INTEGER")
            if "tracking_code" not in rpt_cols:
                stmts.append("ALTER TABLE reports ADD COLUMN tracking_code VARCHAR(20)")
            if "evidence_count" not in rpt_cols:
                stmts.append("ALTER TABLE reports ADD COLUMN evidence_count INTEGER DEFAULT 1")
            if "client_meta" not in rpt_cols:
                stmts.append("ALTER TABLE reports ADD COLUMN client_meta TEXT")
            if "sla_due_at" not in rpt_cols:
                stmts.append("ALTER TABLE reports ADD COLUMN sla_due_at DATETIME")
            if "sla_escalated" not in rpt_cols:
                stmts.append("ALTER TABLE reports ADD COLUMN sla_escalated BOOLEAN DEFAULT 0")
        if stmts:
            from sqlalchemy import text as _text
            with engine.begin() as conn:
                for s in stmts:
                    conn.execute(_text(s))

    def _migrate_sqlite_report_columns(self):
        """SQLite cũ chưa có cột kênh vượt cấp (recipient_scope/wrapped_key/emergency)
        — thêm nếu thiếu, idempotent; Render tạo mới bằng create_all."""
        if engine.url.get_backend_name() != "sqlite":
            return
        insp = inspect(engine)
        if not insp.has_table("reports"):
            return
        stmts = []
        rpt_cols = {c["name"] for c in insp.get_columns("reports")}
        if "recipient_scope" not in rpt_cols:
            stmts.append("ALTER TABLE reports ADD COLUMN recipient_scope VARCHAR(20) DEFAULT 'SCHOOL'")
        if "wrapped_key" not in rpt_cols:
            stmts.append("ALTER TABLE reports ADD COLUMN wrapped_key TEXT")
        if "emergency" not in rpt_cols:
            stmts.append("ALTER TABLE reports ADD COLUMN emergency BOOLEAN DEFAULT 0")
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
            elif school.name == "THPT Dương Văn Thị":
                school.name = "THPT Dương Văn Thì"
                db.commit()
                db.refresh(school)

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

            # Điền mặc định thông tin hành chính đơn vị cho trường thí điểm nếu chưa có
            meta_changed = False
            if not getattr(school, "unit_code", None):
                school.unit_code = "79-THPT-DVT"
                meta_changed = True
            if not getattr(school, "address", None):
                school.address = "161 Lã Xuân Oai, P. Tăng Nhơn Phú, TP. Thủ Đức, TP.HCM"
                meta_changed = True
            if not getattr(school, "head_name", None):
                school.head_name = "Thầy Lê Văn Hùng"
                meta_changed = True
            if not getattr(school, "head_title", None):
                school.head_title = "Hiệu trưởng"
                meta_changed = True
            if not getattr(school, "head_phone", None):
                school.head_phone = "028 2250 8887"
                meta_changed = True
            if meta_changed:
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
                {
                    "email": "tuvan@duongvanthi.edu.vn",
                    "full_name": "Cô Phạm Minh Thu (Tổ Tư vấn Tâm lý)",
                    "role": "TTL",
                    "password": "Tuvan@2026",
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

    def list_management_users_all(self) -> List[Dict[str, Any]]:
        """Danh sách đầu mối cấp Sở (SO_GDDT) và Ban lãnh đạo điểm trường (BGH)
        để Sở GD&ĐT phân quyền cấp trường — KHÔNG chạm nội bộ giáo viên/bộ phận
        (QLHS, TTL, GVCN, GV do Ban Giám hiệu nhà trường tự chủ phân quyền)."""
        db = SessionLocal()
        try:
            school_rows = db.query(SchoolModel).all()
            schools = {s.id: s for s in school_rows}
            users = db.query(UserModel).all()
            result = []
            for u in users:
                r_up = (u.role or "").upper()
                if r_up not in ("SO_GDDT", "BGH"):
                    continue
                sc = schools.get(u.school_id)
                is_so = r_up == "SO_GDDT"
                result.append({
                    "id": u.id,
                    "email": u.email,
                    "full_name": u.full_name,
                    "role": u.role,
                    "school_id": u.school_id,
                    "school_name": "Sở GD&ĐT TP.HCM" if is_so else (sc.name if sc else "Đơn vị trực thuộc"),
                    "unit_code": "SGDĐT-HCM" if is_so else (getattr(sc, "unit_code", None) or ""),
                    "unit_address": "66-68 Lê Thánh Tôn, Q.1, TP.HCM" if is_so else (getattr(sc, "address", None) or ""),
                    "head_name": u.full_name if is_so else (getattr(sc, "head_name", None) or u.full_name),
                    "head_title": "Lãnh đạo / Chuyên viên Sở" if is_so else (getattr(sc, "head_title", None) or "Hiệu trưởng"),
                    "head_phone": "028 3829 1023" if is_so else (getattr(sc, "head_phone", None) or ""),
                    "assigned_class": u.assigned_class,
                    "is_active": bool(u.is_active),
                    "created_at": u.created_at.isoformat() if u.created_at else None,
                })
            return result
        finally:
            db.close()

    def create_doet_unit_and_head(
        self,
        unit_name: str,
        account_email: str,
        password: str,
        head_name: str,
        head_title: str = "Hiệu trưởng",
        head_phone: str = "",
        unit_code: str = "",
        address: str = "",
        role: str = "BGH",
        school_secret: str = "MA-BAO-MAT-2026",
    ) -> Dict[str, Any]:
        """Sở GD&ĐT tạo mới đơn vị trường học (hoặc đầu mối cấp Sở) kèm tài khoản
        người đứng đầu và khởi tạo khóa bảo mật Zero-Knowledge cho đơn vị đó."""
        import base64 as _b64
        import hashlib as _hashlib
        import re as _re
        import unicodedata as _ud
        from app.core.config import settings as _settings

        email_norm = account_email.strip().lower()
        role_norm = (role or "BGH").strip().upper()
        if role_norm not in ("BGH", "SO_GDDT"):
            raise ValueError("Sở GD&ĐT chỉ cấp tài khoản vai trò BGH hoặc SO_GDDT.")

        db = SessionLocal()
        try:
            if db.query(UserModel).filter(UserModel.email == email_norm).first():
                raise ValueError(f"Tài khoản đơn vị '{email_norm}' đã tồn tại trong hệ thống.")

            school = None
            if role_norm == "SO_GDDT":
                school = db.query(SchoolModel).first()
            else:
                # Tạo slug chuẩn không dấu từ tên đơn vị
                ascii_name = _ud.normalize("NFKD", unit_name).encode("ascii", "ignore").decode("ascii").lower()
                base_slug = _re.sub(r"[^a-z0-9]+", "-", ascii_name).strip("-") or f"unit-{uuid.uuid4().hex[:6]}"
                school = db.query(SchoolModel).filter(SchoolModel.slug == base_slug).first()
                if not school:
                    pub_pem, enc_priv_pem = generate_rsa_keypair("BGH@2026")
                    raw_salt = os.urandom(16)
                    salt_b64 = _b64.b64encode(raw_salt).decode()
                    key_bits = _hashlib.pbkdf2_hmac(
                        "sha256",
                        (school_secret or "MA-BAO-MAT-2026").encode("utf-8"),
                        raw_salt,
                        _settings.KDF_ITERATIONS,
                        dklen=32,
                    )
                    challenge_hex = _hashlib.sha256(key_bits).hexdigest()
                    school = SchoolModel(
                        id=str(uuid.uuid4()),
                        name=unit_name.strip(),
                        slug=base_slug,
                        public_key=pub_pem,
                        encrypted_private_key=enc_priv_pem,
                        key_version=1,
                        kdf_salt=salt_b64,
                        secret_challenge_hash=pwd_context.hash(challenge_hex),
                        unit_code=(unit_code or f"79-{base_slug[:10].upper()}").strip(),
                        address=address.strip(),
                        head_name=head_name.strip(),
                        head_title=(head_title or "Hiệu trưởng").strip(),
                        head_phone=head_phone.strip(),
                        is_active=True,
                    )
                    db.add(school)
                    db.flush()
                else:
                    # Cập nhật thông tin hành chính đơn vị nếu đã có slug
                    if unit_code.strip():
                        school.unit_code = unit_code.strip()
                    if address.strip():
                        school.address = address.strip()
                    if head_name.strip():
                        school.head_name = head_name.strip()
                    if head_title.strip():
                        school.head_title = head_title.strip()
                    if head_phone.strip():
                        school.head_phone = head_phone.strip()

            display_name = head_name.strip()
            if head_title.strip() and head_title.strip().lower() not in display_name.lower():
                display_name = f"{display_name} ({head_title.strip()})"

            user = UserModel(
                id=str(uuid.uuid4()),
                email=email_norm,
                username=email_norm.split("@")[0],
                full_name=display_name,
                password_hash=pwd_context.hash(password),
                role=role_norm,
                school_id=school.id if school else None,
                assigned_class="ALL",
                is_active=True,
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            if school:
                db.refresh(school)

            return {
                "school": {
                    "id": school.id,
                    "name": school.name,
                    "slug": school.slug,
                    "unit_code": school.unit_code,
                    "address": school.address,
                    "head_name": school.head_name,
                    "head_title": school.head_title,
                    "head_phone": school.head_phone,
                } if school else None,
                "user": {
                    "id": user.id,
                    "email": user.email,
                    "full_name": user.full_name,
                    "role": user.role,
                    "school_id": user.school_id,
                    "school_name": school.name if school else "Sở GD&ĐT TP.HCM",
                    "is_active": bool(user.is_active),
                },
            }
        finally:
            db.close()

    def upsert_pccc_device(self, fields: Dict[str, Any]) -> Dict[str, Any]:
        """Tự động lưu / cập nhật thiết bị nhận chuông PCCC của thầy cô được phân quyền."""
        db = SessionLocal()
        try:
            dkey = fields["device_key"]
            row = db.query(PcccDeviceModel).filter(PcccDeviceModel.device_key == dkey).first()
            now = datetime.datetime.utcnow()
            if row:
                row.school_id = fields.get("school_id") or row.school_id
                row.user_id = fields.get("user_id") or row.user_id
                row.user_email = fields.get("user_email") or row.user_email
                row.user_name = fields.get("user_name") or row.user_name
                row.user_role = fields.get("user_role") or row.user_role
                row.device_label = fields.get("device_label") or row.device_label
                row.platform = fields.get("platform") or row.platform
                row.permission_state = fields.get("permission_state") or row.permission_state
                if fields.get("push_endpoint") is not None:
                    row.push_endpoint = fields.get("push_endpoint")
                if fields.get("push_p256dh") is not None:
                    row.push_p256dh = fields.get("push_p256dh")
                if fields.get("push_auth") is not None:
                    row.push_auth = fields.get("push_auth")
                row.is_active = True
                row.last_seen_at = now
            else:
                row = PcccDeviceModel(
                    id=f"DEV-{uuid.uuid4().hex[:8].upper()}",
                    school_id=fields["school_id"],
                    user_id=fields.get("user_id"),
                    user_email=fields.get("user_email", "tram-truc-pccc@duongvanthi.edu.vn"),
                    user_name=fields.get("user_name", "Trạm trực PCCC"),
                    user_role=fields.get("user_role", "BGH"),
                    device_key=dkey,
                    device_label=fields.get("device_label", "Thiết bị di động"),
                    platform=fields.get("platform", "web"),
                    permission_state=fields.get("permission_state", "granted"),
                    push_endpoint=fields.get("push_endpoint"),
                    push_p256dh=fields.get("push_p256dh"),
                    push_auth=fields.get("push_auth"),
                    is_active=True,
                    created_at=now,
                    last_seen_at=now,
                )
                db.add(row)
            db.commit()
            db.refresh(row)
            return {
                "id": row.id,
                "school_id": row.school_id,
                "user_id": row.user_id,
                "user_email": row.user_email,
                "user_name": row.user_name,
                "user_role": row.user_role,
                "device_key": row.device_key,
                "device_label": row.device_label,
                "platform": row.platform,
                "permission_state": row.permission_state,
                "has_push_subscription": bool(row.push_endpoint),
                "is_active": bool(row.is_active),
                "last_seen_at": row.last_seen_at.isoformat() if row.last_seen_at else None,
            }
        finally:
            db.close()

    def list_pccc_devices(self, school_id: Optional[str] = None) -> List[Dict[str, Any]]:
        db = SessionLocal()
        try:
            q = db.query(PcccDeviceModel).filter(PcccDeviceModel.is_active == True)
            if school_id:
                q = q.filter(PcccDeviceModel.school_id == school_id)
            rows = q.order_by(PcccDeviceModel.last_seen_at.desc()).limit(100).all()
            return [
                {
                    "id": r.id,
                    "school_id": r.school_id,
                    "user_id": r.user_id,
                    "user_email": r.user_email,
                    "user_name": r.user_name,
                    "user_role": r.user_role,
                    "device_label": r.device_label,
                    "platform": r.platform,
                    "permission_state": r.permission_state,
                    "has_push_subscription": bool(r.push_endpoint),
                    "last_seen_at": r.last_seen_at.isoformat() if r.last_seen_at else None,
                }
                for r in rows
            ]
        finally:
            db.close()

    def update_user_role(
        self,
        user_id: str,
        new_role: str,
        assigned_class: Optional[str] = None,
        is_active: Optional[bool] = None,
    ) -> Optional[Dict[str, Any]]:
        db = SessionLocal()
        try:
            u = db.query(UserModel).filter(UserModel.id == user_id).first()
            if not u:
                return None
            u.role = new_role
            if assigned_class is not None:
                u.assigned_class = assigned_class
            if is_active is not None:
                u.is_active = bool(is_active)
            db.commit()
            db.refresh(u)
            return {
                "id": u.id,
                "email": u.email,
                "full_name": u.full_name,
                "role": u.role,
                "school_id": u.school_id,
                "assigned_class": u.assigned_class,
                "is_active": bool(u.is_active),
            }
        finally:
            db.close()

    # ===================== REPORTS =====================
    def create_report(self, fields: Dict[str, Any]) -> Dict[str, Any]:
        db = SessionLocal()
        try:
            level = fields.get("level", fields.get("severity_level", 1))
            pre_level = fields.get("pre_level", level)
            sla_due = fields.get("sla_due_at")
            if isinstance(sla_due, str):
                try:
                    sla_due = datetime.datetime.fromisoformat(sla_due)
                except ValueError:
                    sla_due = None
            client_meta = fields.get("client_meta")
            rpt = ReportModel(
                id=fields.get("id") or f"RPT-2026-{uuid.uuid4().hex[:6].upper()}",
                school_id=fields["school_id"],
                target_class=fields.get("target_class", "10A1"),
                severity_level=level,
                pre_level=pre_level,
                stego_image_path=fields.get("stego_image_path", "")
                or fields.get("storage_path", ""),
                report_hash=fields.get("report_hash", "")
                or fields.get("image_sha256", ""),
                tracking_code=fields.get("tracking_code"),
                evidence_count=fields.get("evidence_count", 1),
                client_meta=client_meta if isinstance(client_meta, str)
                else json.dumps(client_meta or {}, ensure_ascii=False),
                sla_due_at=sla_due,
                sla_escalated=bool(fields.get("sla_escalated", False)),
                recipient_scope=fields.get("recipient_scope", "SCHOOL"),
                wrapped_key=fields.get("wrapped_key"),
                emergency=bool(fields.get("emergency", False)),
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
                "level": rpt.severity_level,
                "pre_level": rpt.pre_level if rpt.pre_level is not None else rpt.severity_level,
                "status": rpt.status,
                "tracking_code": rpt.tracking_code,
                "image_sha256": rpt.report_hash,
                "evidence_count": rpt.evidence_count if rpt.evidence_count is not None else 1,
                "sla_due_at": rpt.sla_due_at.isoformat() if rpt.sla_due_at else None,
                "sla_escalated": bool(rpt.sla_escalated),
                "recipient_scope": rpt.recipient_scope or "SCHOOL",
                "wrapped_key": rpt.wrapped_key,
                "emergency": bool(rpt.emergency),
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
                "tracking_code": r.tracking_code,
                "evidence_count": r.evidence_count if r.evidence_count is not None else 1,
                "sla_due_at": r.sla_due_at.isoformat() if r.sla_due_at else None,
                "sla_escalated": bool(r.sla_escalated),
                "recipient_scope": r.recipient_scope or "SCHOOL",
                "wrapped_key": r.wrapped_key,
                "emergency": bool(r.emergency),
                "is_anonymous": True,
                "created_at": r.created_at.isoformat() if r.created_at else None
            }
        finally:
            db.close()

    def get_report_by_tracking_code(self, code: str) -> Optional[Dict[str, Any]]:
        """Cầu truy vết 2 chiều — tra cứu theo mã 6 ký tự, CHỈ trả metadata
        trung tính (không nội dung, không định danh ai gửi)."""
        db = SessionLocal()
        try:
            r = db.query(ReportModel).filter(
                ReportModel.tracking_code == (code or "").upper().strip()
            ).first()
            if not r:
                return None
            return {
                "id": r.id,
                "school_id": r.school_id,
                "level": r.severity_level,
                "pre_level": r.pre_level if r.pre_level is not None else r.severity_level,
                "status": r.status,
                "evidence_count": r.evidence_count if r.evidence_count is not None else 1,
                "image_sha256": r.report_hash,
                "sla_due_at": r.sla_due_at.isoformat() if r.sla_due_at else None,
                "sla_escalated": bool(r.sla_escalated),
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
        finally:
            db.close()

    def get_report_by_sha256(self, sha256_hex: str) -> Optional[Dict[str, Any]]:
        """Tra cứu công khai /verify — chỉ trả metadata, không có nội dung."""
        db = SessionLocal()
        try:
            r = db.query(ReportModel).filter(
                ReportModel.report_hash == (sha256_hex or "").lower()
            ).first()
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

    def list_reports(
        self,
        school_id: str,
        target_class: Optional[str] = None,
        role: str = "BGH",
        status: Optional[str] = None,
        level: Optional[int] = None,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        db = SessionLocal()
        try:
            query = db.query(ReportModel)
            if school_id:
                query = query.filter(ReportModel.school_id == school_id)

            # RBAC filter: GVCN can ONLY see reports for their assigned class
            if canon_role(role) == "GVCN" and target_class and target_class != "ALL":
                query = query.filter(ReportModel.target_class == target_class)
            if status:
                query = query.filter(ReportModel.status == status)
            if level:
                query = query.filter(ReportModel.severity_level == level)

            reports = (
                query.order_by(ReportModel.created_at.desc())
                .limit(max(1, int(limit)))
                .all()
            )
            return [
                {
                    "id": r.id,
                    "school_id": r.school_id,
                    "target_class": r.target_class,
                    "cls": r.target_class,
                    "severity_level": r.severity_level,
                    "level": r.severity_level,
                    "pre_level": r.pre_level if r.pre_level is not None else r.severity_level,
                    "stego_image_path": r.stego_image_path,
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
                    "evidence_count": r.evidence_count if r.evidence_count is not None else 1,
                    "sla_due_at": r.sla_due_at.isoformat() if r.sla_due_at else None,
                    "sla_escalated": bool(r.sla_escalated),
                    # KHÔNG trả wrapped_key — trường không có gì để mở hồ sơ DOET
                    "recipient_scope": r.recipient_scope or "SCHOOL",
                    "emergency": bool(r.emergency),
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
                    if k == "client_meta" and not isinstance(v, str):
                        v = json.dumps(v, ensure_ascii=False)
                    if k == "sla_due_at" and isinstance(v, str):
                        try:
                            v = datetime.datetime.fromisoformat(v)
                        except ValueError:
                            continue
                    setattr(r, k, v)
            db.commit()
            db.refresh(r)
            return self.get_report(report_id)
        finally:
            db.close()

    # ===================== DISPATCH / NOTIFICATION / FEEDBACK =====================
    def get_users_by_roles(self, school_id: str, roles: List[str]) -> List[Dict[str, Any]]:
        """Tìm user theo nhóm vai — quy về chuẩn qua canon_role() nên dùng được
        cả bộ uppercase (BGH, GVCN, TTL, SO_GDDT...) lẫn bộ chữ cũ
        (principal, psychologist, admin...) trong dữ liệu/test."""
        wanted = {canon_role(r) for r in roles}
        db = SessionLocal()
        try:
            users = db.query(UserModel).filter(
                UserModel.school_id == school_id,
                UserModel.is_active == True,  # noqa: E712
            ).all()
            out = []
            for u in users:
                if canon_role(u.role) not in wanted:
                    continue
                out.append({
                    "id": u.id,
                    "email": u.email,
                    "full_name": u.full_name,
                    "role": u.role,
                    "school_id": u.school_id,
                    "assigned_class": u.assigned_class,
                    "is_active": u.is_active,
                })
            return out
        finally:
            db.close()

    def get_users_by_role_all(self, role: str) -> List[Dict[str, Any]]:
        """Tìm user theo MỘT vai trên TOÀN HỆ THỐNG (không lọc trường) —
        dùng để điều phối hồ sơ vượt cấp cho mọi chuyên viên SO_GDDT."""
        wanted = canon_role(role)
        db = SessionLocal()
        try:
            users = db.query(UserModel).filter(
                UserModel.is_active == True,  # noqa: E712
            ).all()
            return [
                {
                    "id": u.id,
                    "email": u.email,
                    "full_name": u.full_name,
                    "role": u.role,
                    "school_id": u.school_id,
                    "assigned_class": u.assigned_class,
                    "is_active": u.is_active,
                }
                for u in users
                if canon_role(u.role) == wanted
            ]
        finally:
            db.close()

    def list_doet_reports(self, limit: int = 200) -> List[Dict[str, Any]]:
        """Danh sách hồ sơ VƯỢT CẤP (scope DOET) cho Thanh tra Sở GD&ĐT —
        trả metadata + wrapped_key + đường dẫn ảnh nội bộ để Sở tự tải qua
        endpoint có xác thực (KHÔNG có image_url tĩnh công khai)."""
        db = SessionLocal()
        try:
            rows = (
                db.query(ReportModel)
                .filter(ReportModel.recipient_scope == "DOET")
                .order_by(ReportModel.created_at.desc())
                .limit(max(1, int(limit)))
                .all()
            )
            return [
                {
                    "id": r.id,
                    "school_id": r.school_id,
                    "level": r.severity_level,
                    "pre_level": r.pre_level if r.pre_level is not None else r.severity_level,
                    "status": r.status,
                    "target_class": r.target_class,
                    "evidence_count": r.evidence_count if r.evidence_count is not None else 1,
                    "image_sha256": r.report_hash,
                    "wrapped_key": r.wrapped_key,
                    "storage_path": r.stego_image_path,
                    "emergency": bool(r.emergency),
                    "sla_due_at": r.sla_due_at.isoformat() if r.sla_due_at else None,
                    "sla_escalated": bool(r.sla_escalated),
                    "created_at": r.created_at.isoformat() if r.created_at else None,
                }
                for r in rows
            ]
        finally:
            db.close()

    def create_notification(self, user_id: str, report_id: Optional[str],
                            type_: str, title: str, content: str) -> Dict[str, Any]:
        db = SessionLocal()
        try:
            n = NotificationModel(
                user_id=user_id, report_id=report_id, type=type_,
                title=title, content=content,
            )
            db.add(n)
            db.commit()
            db.refresh(n)
            return {
                "id": n.id, "user_id": n.user_id, "report_id": n.report_id,
                "type": n.type, "title": n.title, "content": n.content,
                "is_read": bool(n.is_read),
                "created_at": n.created_at.isoformat() if n.created_at else None,
            }
        finally:
            db.close()

    def list_notifications(self, user_id: str, limit: int = 100) -> List[Dict[str, Any]]:
        db = SessionLocal()
        try:
            rows = (
                db.query(NotificationModel)
                .filter(NotificationModel.user_id == user_id)
                .order_by(NotificationModel.created_at.desc())
                .limit(limit)
                .all()
            )
            return [
                {
                    "id": n.id, "user_id": n.user_id, "report_id": n.report_id,
                    "type": n.type, "title": n.title, "content": n.content,
                    "is_read": bool(n.is_read),
                    "created_at": n.created_at.isoformat() if n.created_at else None,
                }
                for n in rows
            ]
        finally:
            db.close()

    def mark_notification_read(self, notification_id: str, user_id: str) -> bool:
        db = SessionLocal()
        try:
            n = db.query(NotificationModel).filter(
                NotificationModel.id == notification_id,
                NotificationModel.user_id == user_id,
            ).first()
            if not n:
                return False
            n.is_read = True
            db.commit()
            return True
        finally:
            db.close()

    def create_dispatch(self, report_id: str, level: int,
                        target_roles: List[str]) -> Dict[str, Any]:
        db = SessionLocal()
        try:
            d = DispatchModel(
                report_id=report_id, level=int(level),
                target_roles=",".join(canon_role(r) for r in target_roles),
            )
            db.add(d)
            db.commit()
            db.refresh(d)
            return {
                "id": d.id, "report_id": d.report_id, "level": d.level,
                "target_roles": (d.target_roles or "").split(","),
                "created_at": d.created_at.isoformat() if d.created_at else None,
            }
        finally:
            db.close()

    def list_dispatches_for_report(self, report_id: str) -> List[Dict[str, Any]]:
        db = SessionLocal()
        try:
            rows = (
                db.query(DispatchModel)
                .filter(DispatchModel.report_id == report_id)
                .order_by(DispatchModel.created_at.asc())
                .all()
            )
            return [
                {
                    "id": d.id, "report_id": d.report_id, "level": d.level,
                    "target_roles": (d.target_roles or "").split(","),
                    "created_at": d.created_at.isoformat() if d.created_at else None,
                }
                for d in rows
            ]
        finally:
            db.close()

    def create_feedback(self, report_id: str, user_id: Optional[str], is_correct: bool,
                        suggested_level: Optional[int] = None, comment: Optional[str] = None,
                        sample_text: Optional[str] = None) -> Dict[str, Any]:
        db = SessionLocal()
        try:
            f = FeedbackModel(
                report_id=report_id, user_id=user_id, is_correct=is_correct,
                suggested_level=suggested_level, comment=comment,
                sample_text=sample_text,
            )
            db.add(f)
            db.commit()
            db.refresh(f)
            return {
                "id": f.id, "report_id": f.report_id, "user_id": f.user_id,
                "is_correct": bool(f.is_correct),
                "suggested_level": f.suggested_level,
                "comment": f.comment, "sample_text": f.sample_text,
            }
        finally:
            db.close()

    # ===================== SLA (Time-Lock Escrow) + SUPERVISOR =====================
    def list_sla_breached(self, now: Optional[str] = None) -> List[Dict[str, Any]]:
        """Phiếu quá hạn SLA chưa 'resolved'/'false_alarm' và CHƯA escalated —
        đầu vào cho cơ chế Time-Lock chống ém nhẹm."""
        now_dt = datetime.datetime.fromisoformat(now) if isinstance(now, str) else (now or datetime.datetime.utcnow())
        db = SessionLocal()
        try:
            rows = db.query(ReportModel).filter(
                ReportModel.sla_due_at.isnot(None),
                ReportModel.sla_escalated == False,  # noqa: E712
                ReportModel.sla_due_at < now_dt,
            ).all()
            out = []
            for r in rows:
                if (r.status or "").lower() in ("resolved", "false_alarm"):
                    continue
                out.append({
                    "id": r.id,
                    "school_id": r.school_id,
                    "level": r.severity_level,
                    "status": r.status,
                    "sla_due_at": r.sla_due_at.isoformat() if r.sla_due_at else None,
                })
            return out
        finally:
            db.close()

    def supervisor_stats(self) -> Dict[str, Any]:
        """Bảng giám sát LIÊN TRƯỜNG cho Sở GD&ĐT — CHỈ metadata (NĐ 13/2023):
        số lượng theo cấp/trạng thái + SLA + ngưỡng báo động đỏ > 48h (Điều 31
        NĐ 56/2017/NĐ-CP) theo từng trường. Sở không thấy, không sửa, không xóa
        được nội dung phiếu nội bộ (chống bệnh thành tích)."""
        db = SessionLocal()
        try:
            rows = db.query(ReportModel).all()
            all_schools = self.get_all_schools()
            schools = {s["id"]: s["name"] for s in all_schools}
            now = datetime.datetime.utcnow()
            by_level = {str(i): 0 for i in range(1, 5)}
            by_status: Dict[str, int] = {}
            per_school: Dict[str, Dict[str, Any]] = {}
            for s in all_schools:
                per_school[s["id"]] = {
                    "school_id": s["id"],
                    "name": s["name"],
                    "total": 0,
                    "resolved": 0,
                    "in_progress": 0,
                    "by_level": {str(i): 0 for i in range(1, 5)},
                    "sla_escalated": 0,
                    "sla_overdue": 0,
                    "overdue_48h": 0,
                }
            breached = 0
            overdue_48h_total = 0
            for r in rows:
                lvl = str(r.severity_level or 1)
                by_level[lvl] = by_level.get(lvl, 0) + 1
                st = (r.status or "NEW")
                st_low = st.lower()
                by_status[st] = by_status.get(st, 0) + 1
                entry = per_school.setdefault(r.school_id, {
                    "school_id": r.school_id,
                    "name": schools.get(r.school_id, "—"),
                    "total": 0,
                    "resolved": 0,
                    "in_progress": 0,
                    "by_level": {str(i): 0 for i in range(1, 5)},
                    "sla_escalated": 0,
                    "sla_overdue": 0,
                    "overdue_48h": 0,
                })
                entry["total"] += 1
                entry["by_level"][lvl] = entry["by_level"].get(lvl, 0) + 1
                is_closed = st_low in ("resolved", "false_alarm")
                if is_closed:
                    entry["resolved"] += 1
                else:
                    entry["in_progress"] += 1
                overdue = (
                    r.sla_due_at is not None
                    and r.sla_due_at < now
                    and not is_closed
                )
                is_over_48h = (
                    r.created_at is not None
                    and (now - r.created_at).total_seconds() > 48 * 3600
                    and not is_closed
                )
                if r.sla_escalated:
                    entry["sla_escalated"] += 1
                if overdue:
                    entry["sla_overdue"] += 1
                if is_over_48h:
                    entry["overdue_48h"] += 1
                    overdue_48h_total += 1
                if r.sla_escalated or overdue or is_over_48h:
                    breached += 1
            return {
                "total": len(rows),
                "by_level": by_level,
                "by_status": by_status,
                "sla_breached": breached,
                "overdue_48h": overdue_48h_total,
                "schools": list(per_school.values()),
            }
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

    def read_evidence_png(self, storage_path: str) -> Optional[bytes]:
        """Đọc bytes ảnh bằng chứng từ đĩa — cùng gốc đường dẫn với
        upload_evidence_png (cwd). Ảnh v1 nằm NGOÀI mount tĩnh /storage
        nên chỉ có thể tải qua endpoint có xác thực."""
        target = os.path.join(os.getcwd(), storage_path)
        try:
            with open(target, "rb") as f:
                return f.read()
        except OSError:
            return None

    def create_signed_url(self, storage_path: str, expires_in: int = 600) -> str:
        return f"/api/files/{storage_path}"

    def get_school_name(self, school_id: str) -> Optional[str]:
        s = self.get_school_by_id(school_id)
        return s["name"] if s else None


db_service = DatabaseService()
