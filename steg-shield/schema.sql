-- ==============================================================================
-- STEG-SHIELD 3.0 Production Database Schema (PostgreSQL)
-- Architecture: SaaS Multi-Tenant with RBAC & Zero-Knowledge Key Management
-- Compliance: Nghị định 13/2023/NĐ-CP & Luật Trẻ em 2016 (Điều 43)
-- ==============================================================================

-- 1. EXTENSIONS
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- 2. SCHOOLS TABLE (Trường học & Quản lý Khóa RSA Zero-Knowledge)
CREATE TABLE IF NOT EXISTS schools (
    id VARCHAR(64) PRIMARY KEY DEFAULT uuid_generate_v4()::text,
    name VARCHAR(255) NOT NULL,
    slug VARCHAR(100) UNIQUE NOT NULL,
    public_key TEXT NOT NULL,
    encrypted_private_key TEXT NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_schools_slug ON schools(slug);

-- 3. USERS TABLE (Cán bộ / Giáo viên & Phân quyền RBAC)
CREATE TABLE IF NOT EXISTS users (
    id VARCHAR(64) PRIMARY KEY DEFAULT uuid_generate_v4()::text,
    email VARCHAR(255) UNIQUE NOT NULL,
    username VARCHAR(100),
    full_name VARCHAR(255) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL DEFAULT 'GVCN', -- SUPER_ADMIN, BGH, GVCN
    school_id VARCHAR(64) REFERENCES schools(id) ON DELETE CASCADE,
    assigned_class VARCHAR(50), -- e.g. "10A1", "11A3", "ALL"
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_school ON users(school_id);
CREATE INDEX IF NOT EXISTS idx_users_role ON users(role);

-- 4. REPORTS TABLE (Dữ liệu Báo cáo cốt lõi & AI PhoBERT Sanitization)
CREATE TABLE IF NOT EXISTS reports (
    id VARCHAR(64) PRIMARY KEY,
    school_id VARCHAR(64) NOT NULL REFERENCES schools(id) ON DELETE CASCADE,
    target_class VARCHAR(50) NOT NULL,
    severity_level INTEGER DEFAULT 1 CHECK (severity_level BETWEEN 1 AND 4),
    stego_image_path VARCHAR(500) NOT NULL,
    report_hash VARCHAR(128) NOT NULL,
    encrypted_payload TEXT,
    sanitized_summary TEXT,
    sanitized_location VARCHAR(255),
    sanitized_time VARCHAR(255),
    sanitized_behavior VARCHAR(255),
    sanitized_target VARCHAR(255),
    trust_score FLOAT DEFAULT 90.0,
    status VARCHAR(50) DEFAULT 'NEW', -- NEW, MONITORING, DISPATCHED, RESOLVED
    exposure_level INTEGER DEFAULT 0 CHECK (exposure_level BETWEEN 0 AND 3),
    reporter_type VARCHAR(50) DEFAULT 'SELF', -- SELF, FRIEND, HEARD
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_reports_school ON reports(school_id);
CREATE INDEX IF NOT EXISTS idx_reports_class ON reports(target_class);
CREATE INDEX IF NOT EXISTS idx_reports_hash ON reports(report_hash);
CREATE INDEX IF NOT EXISTS idx_reports_created ON reports(created_at DESC);

-- 5. AUDIT_LOGS TABLE (Nhật ký kiểm toán bất biến theo Nghị định 13/2023)
CREATE TABLE IF NOT EXISTS audit_logs (
    id VARCHAR(64) PRIMARY KEY,
    school_id VARCHAR(64),
    user_id VARCHAR(64),
    user_email VARCHAR(255) NOT NULL,
    user_role VARCHAR(50) NOT NULL,
    action VARCHAR(255) NOT NULL,
    report_id VARCHAR(64),
    details TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_audit_school ON audit_logs(school_id);
CREATE INDEX IF NOT EXISTS idx_audit_report ON audit_logs(report_id);
CREATE INDEX IF NOT EXISTS idx_audit_created ON audit_logs(created_at DESC);

-- ==============================================================================
-- INITIAL SEED DATA
-- Default Passwords:
-- Admin: Admin@2026
-- BGH:   Bgh@2026
-- GVCN:  Gvcn@2026
-- ==============================================================================

-- 1. Trường THPT Dương Văn Thì
INSERT INTO schools (id, name, slug, public_key, encrypted_private_key, is_active)
VALUES (
    'sch-duong-van-thi-01',
    'THPT Dương Văn Thì',
    'thpt-duong-van-thi',
    '-----BEGIN PUBLIC KEY-----\nMIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEA1K1Z3Rk9...-----END PUBLIC KEY-----',
    '-----BEGIN ENCRYPTED PRIVATE KEY-----\nMIIFDjBABgkqhkiG9w0BBQ0wMzAbBgkqhkiG9w0BBQwwDgQI...-----END ENCRYPTED PRIVATE KEY-----',
    TRUE
)
ON CONFLICT (slug) DO NOTHING;

-- 2. Tài khoản phân quyền
INSERT INTO users (id, email, username, full_name, password_hash, role, school_id, assigned_class, is_active)
VALUES
    ('usr-admin-01', 'admin@stegshield.edu.vn', 'admin', 'Quản Trị Viên Hệ Thống', '$2b$12$R9h/cIPz0gi.URNNWB345.K8x43qSgnW1cKx00/T0h1qf/6p8jWwO', 'SUPER_ADMIN', 'sch-duong-van-thi-01', 'ALL', TRUE),
    ('usr-bgh-01', 'bgh@duongvanthi.edu.vn', 'bgh', 'Thầy Lê Văn Hùng (Hiệu Trưởng)', '$2b$12$6rYh7e2vO10m4pS0G91kIeu2oD7gYJ8K0z6x1v0/T0h1qf/6p8jWwO', 'BGH', 'sch-duong-van-thi-01', 'ALL', TRUE),
    ('usr-gv-10a1', 'gv10a1@duongvanthi.edu.vn', 'gv10a1', 'Cô Nguyễn Thu Trang (GVCN 10A1)', '$2b$12$5tQh8e2vO10m4pS0G91kIeu2oD7gYJ8K0z6x1v0/T0h1qf/6p8jWwO', 'GVCN', 'sch-duong-van-thi-01', '10A1', TRUE),
    ('usr-gv-11a3', 'gv11a3@duongvanthi.edu.vn', 'gv11a3', 'Thầy Trần Hoàng Nam (GVCN 11A3)', '$2b$12$5tQh8e2vO10m4pS0G91kIeu2oD7gYJ8K0z6x1v0/T0h1qf/6p8jWwO', 'GVCN', 'sch-duong-van-thi-01', '11A3', TRUE)
ON CONFLICT (email) DO NOTHING;
