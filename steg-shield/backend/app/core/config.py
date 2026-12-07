"""
STEG-SHIELD Core Configuration
Cấu hình hệ thống và các biến môi trường
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Cấu hình ứng dụng"""

    # App Info
    APP_NAME: str = "STEG-SHIELD API"
    APP_VERSION: str = "1.0.0"
    APP_DESCRIPTION: str = "Hệ sinh thái AI chống bạo lực học đường"
    DEBUG: bool = False

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # Security
    SECRET_KEY: str = "YOUR_SECRET_KEY_CHANGE_IN_PRODUCTION"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours

    # Encryption (Steganography)
    ENCRYPTION_KEY: str = "YOUR_32_BYTE_ENCRYPTION_KEY"

    # Database (Supabase)
    SUPABASE_URL: Optional[str] = None
    SUPABASE_KEY: Optional[str] = None
    SUPABASE_DB_URL: Optional[str] = None

    # Redis (Cache/Queue)
    REDIS_URL: Optional[str] = None

    # AI Model Paths
    PHOBERT_MODEL_PATH: str = "vinai/phobert-base"
    PHOBERT_TOKENIZER_PATH: str = "vinai/phobert-base"

    # PhoBERT fine-tune trên HuggingFace Hub (Serverless Inference API).
    # Bỏ trống → chạy rule-based. Ví dụ: "ten-tai-khoan/phobert-stegshield"
    HF_MODEL_ID: Optional[str] = None
    HF_TOKEN: Optional[str] = None
    HF_TIMEOUT_SECONDS: int = 8

    # Frontend URL (CORS)
    FRONTEND_URL: str = "http://localhost:3001"

    # Notification Settings
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_FROM: Optional[str] = None

    # SMS Gateway (eSMS.vn) — cảnh báo SMS thật cho cấp 3/4
    SMS_API_KEY: Optional[str] = None
    SMS_API_SECRET: Optional[str] = None
    SMS_BRANDNAME: Optional[str] = None       # brandname đã đăng ký với eSMS
    SMS_SANDBOX: bool = False                 # True = chế độ test eSMS (không tốn phí)
    ALERT_SMS_PHONES: Optional[str] = None    # SĐT BGH nhận cảnh báo, phân cách dấu phẩy

    # Zero-Knowledge client crypto (phải khớp frontend/lib/crypto.ts)
    KDF_ITERATIONS: int = 150_000  # PBKDF2-SHA256
    MAX_STEGO_IMAGE_BYTES: int = 3 * 1024 * 1024  # giới hạn ảnh stego nhận vào

    # Kênh vượt cấp Sở GD&ĐT — khóa công khai RSA-2048 của Sở (hybrid RSA-OAEP).
    # Env override cho Render (DOET_PUBLIC_KEY_PEM); khi bỏ trống đọc file
    # DOET_PUBLIC_KEY_PATH (commit trong repo → ổn định qua reset SQLite).
    DOET_PUBLIC_KEY_PEM: Optional[str] = None
    DOET_PUBLIC_KEY_PATH: str = "app/keys/doet_public.pem"

    # Dispatch Settings
    EMERGENCY_PHONE: Optional[str] = None
    PRINCIPAL_EMAIL: Optional[str] = None
    PSYCHOLOGICAL_TEAM_EMAIL: Optional[str] = None

    # File Storage
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_IMAGE_TYPES: list = ["image/jpeg", "image/png", "image/jpg"]
    EVIDENCE_STORAGE_PATH: str = "storage/evidence"

    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 10
    RATE_LIMIT_REPORTS_PER_DAY: int = 5

    # Trust Score System
    MIN_TRUST_SCORE: int = 0
    MAX_TRUST_SCORE: int = 100
    SPAM_PENALTY: int = 20
    SUCCESSFUL_REPORT_REWARD: int = 5

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
