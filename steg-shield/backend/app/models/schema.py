"""
STEG-SHIELD Data Models
Các schema dữ liệu cho hệ thống
"""
from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class UserRole(str, Enum):
    """Vai trò người dùng — bộ chuẩn uppercase (khớp database.py + supabase_schema.sql)
    và bộ chữ cũ lowercase (giữ tương thích dữ liệu/test hiện có)."""
    # Bộ chuẩn hiện hành
    SUPER_ADMIN = "SUPER_ADMIN"
    BGH = "BGH"
    GVCN = "GVCN"
    GV = "GV"
    SO_GDDT = "SO_GDDT"
    STUDENT = "STUDENT"
    PHU_HUYNH = "PHU_HUYNH"
    # Bộ chữ cũ (lowercase)
    STUDENT_LOWER = "student"
    GVCN_LOWER = "gvcn"
    PSYCHOLOGIST = "psychologist"
    PRINCIPAL = "principal"
    ADMIN = "admin"


class ReportLevel(str, Enum):
    """Cấp độ báo cáo"""
    LEVEL_1 = "1"  # Xanh: Mâu thuẫn nhỏ - GVCN
    LEVEL_2 = "2"  # Vàng: Tẩy chay, nói xấu - TTVT
    LEVEL_3 = "3"  # Cam: Đe dọa danh dự - BGH
    LEVEL_4 = "4"  # Đỏ: Bạo lực vật lý - Cảnh sát


class ReportStatus(str, Enum):
    """Trạng thái báo cáo"""
    PENDING = "pending"
    ANALYZING = "analyzing"
    DISPATCHED = "dispatched"
    RESOLVED = "resolved"
    FALSE_ALARM = "false_alarm"


class ViolenceType(str, Enum):
    """Loại bạo lực"""
    PHYSICAL = "physical"  # Bạo lực vật lý
    VERBAL = "verbal"  # Bạo lực ngôn từ
    SOCIAL = "social"  # Cô lập, tẩy chay
    CYBER = "cyber"  # Trên không gian mạng
    PSYCHOLOGICAL = "psychological"  # Mỉa mai, thao túng


# ===== USER SCHEMAS =====

class UserBase(BaseModel):
    """Base user schema"""
    email: EmailStr
    full_name: str
    role: UserRole
    student_id: Optional[str] = None  # Mã học sinh


class UserCreate(UserBase):
    """Tạo user mới"""
    password: str


class UserUpdate(BaseModel):
    """Cập nhật user"""
    full_name: Optional[str] = None
    student_id: Optional[str] = None
    trust_score: Optional[int] = None


class User(UserBase):
    """User response"""
    id: str
    trust_score: int = 50
    is_active: bool = True
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ===== EVIDENCE SCHEMAS =====

class EvidenceItem(BaseModel):
    """Item bằng chứng"""
    type: str  # "text", "image", "audio"
    content: str  # Text content hoặc base64
    timestamp: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class EvidenceData(BaseModel):
    """Dữ liệu bằng chứng (trước khi mã hóa)"""
    messages: List[str] = []  # Tin nhắn
    images: List[str] = []  # Ảnh base64
    audio: List[str] = []  # Audio base64
    description: Optional[str] = None
    victim_name: Optional[str] = None
    perpetrator_name: Optional[str] = None
    incident_date: Optional[str] = None
    additional_context: Optional[str] = None


class StegoEncodeRequest(BaseModel):
    """Request mã hóa bằng chứng vào ảnh"""
    evidence: EvidenceData
    cover_image: str  # Base64 của ảnh bìa


class StegoDecodeRequest(BaseModel):
    """Request giải mã ảnh"""
    stego_image: str  # Base64 của ảnh đã nhúng tin


class StegoEncodeResponse(BaseModel):
    """Response mã hóa"""
    success: bool
    encoded_image: str  # Base64 của ảnh đã nhúng tin
    image_hash: str  # Hash để xác minh


class StegoDecodeResponse(BaseModel):
    """Response giải mã"""
    success: bool
    evidence: Optional[EvidenceData] = None
    error: Optional[str] = None


# ===== REPORT SCHEMAS =====

class ReportCreate(BaseModel):
    """(Deprecated 1.x) Tạo báo cáo cũ — giữ lại cho demo offline"""
    encoded_image: str  # Ảnh đã nhúng tin
    is_anonymous: bool = True  # Báo cáo ẩn danh


class ReportSubmitRequest(BaseModel):
    """Hợp đồng ZK: học sinh mã hóa + nhúng tin NGAY TRÊN MÁY.

    Server chỉ nhận ảnh stego (PNG) + hash + metadata.
    `challenge` = SHA-256 hex của AES key đã phái sinh → xác minh mã
    bảo mật mà KHÔNG lộ mã.
    """
    school_slug: str
    stego_image: str  # data URL PNG (đã nhúng ciphertext SGSH)
    image_sha256: str  # hex SHA-256 của bytes ảnh — chống thay đổi
    challenge: str  # hex SHA-256 của AES key → đối chiếu bcrypt của trường
    pre_level: Optional[int] = Field(None, ge=1, le=4)  # cấp độ pre-triage phía client
    evidence_count: int = Field(0, ge=0, le=50)  # học sinh tự khai
    client_meta: Dict[str, Any] = {}  # {key_version, capacity_used_bytes, ...}
    # Kênh nhận: SCHOOL (mặc định — trường giải mã) hoặc DOET (vượt cấp Sở GD&ĐT)
    recipient_scope: str = "SCHOOL"
    # Scope DOET bắt buộc: AES key NGẪU NHIÊN bọc RSA-OAEP-256 bằng khóa công
    # khai Sở (base64) — server chỉ giữ bọc khóa, không giải được (zero-knowledge)
    wrapped_key: Optional[str] = None
    # Cờ KHẨN CẤP học sinh bấm — boolean định tuyến (dispatch L4), không phải nội dung
    emergency: bool = False


class ReportSubmitResponse(BaseModel):
    """Response rút gọn sau submit (không có gì nhạy cảm)"""
    id: str
    status: ReportStatus
    level: Optional[int] = None
    tracking_code: Optional[str] = None  # cầu truy vết 2 chiều — học sinh lưu mã này
    dispatched_to: List[str] = []
    created_at: datetime


class SchoolPublicInfo(BaseModel):
    """Thông tin công khai của trường cho SecretGate (KHÔNG có hash)"""
    slug: str
    name: str
    key_version: int
    kdf_salt: str  # base64 — công khai, dùng chung PBKDF2


class ReportAnalysisResult(BaseModel):
    """Kết quả phân tích AI"""
    level: ReportLevel
    confidence: float  # 0-1
    violence_type: ViolenceType
    risk_factors: List[str] = []
    sentiment_score: float  # -1 đến 1
    recommendation: str
    key_phrases: List[str] = []
    # Điền khi phân tích qua /reports/{id}/analyze: có tái điều phối không
    outcome: Optional[Dict[str, Any]] = None


class Report(BaseModel):
    """Báo cáo response"""
    id: str
    user_id: Optional[str] = None  # None nếu anonymous
    level: ReportLevel
    status: ReportStatus
    analysis: Optional[ReportAnalysisResult] = None
    evidence_count: int
    is_anonymous: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ReportDetail(Report):
    """Chi tiết báo cáo"""
    evidence: List[EvidenceItem]
    dispatch_history: List[Dict[str, Any]] = []
    resolution_notes: Optional[str] = None


# ===== DISPATCH SCHEMAS =====

class DispatchTarget(BaseModel):
    """Target điều phối"""
    role: UserRole
    user_id: Optional[str] = None
    notified: bool = False
    notified_at: Optional[datetime] = None
    acknowledged: bool = False
    acknowledged_at: Optional[datetime] = None


class DispatchRecord(BaseModel):
    """Bản ghi điều phối"""
    report_id: str
    level: ReportLevel
    targets: List[DispatchTarget]
    created_at: datetime


# ===== NOTIFICATION SCHEMAS =====

class NotificationType(str, Enum):
    """Loại thông báo"""
    NEW_REPORT = "new_report"
    REPORT_ASSIGNED = "report_assigned"
    REPORT_RESOLVED = "report_resolved"
    EMERGENCY_ALERT = "emergency_alert"
    SYSTEM = "system"


class Notification(BaseModel):
    """Thông báo"""
    id: str
    user_id: str
    type: NotificationType
    title: str
    content: str
    report_id: Optional[str] = None
    is_read: bool = False
    created_at: datetime

    class Config:
        from_attributes = True


# ===== AUTH SCHEMAS =====

class Token(BaseModel):
    """JWT Token"""
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class TokenData(BaseModel):
    """Data trong token"""
    user_id: str
    email: str
    role: UserRole
    exp: int


class LoginRequest(BaseModel):
    """Login request"""
    email: EmailStr
    password: str


class LoginResponse(BaseModel):
    """Login response"""
    token: Token
    user: User


# ===== HEALTH CHECK =====

class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    timestamp: datetime
    version: str
    services: Dict[str, str] = {}
