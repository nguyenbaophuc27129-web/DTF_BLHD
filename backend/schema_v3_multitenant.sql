-- ====================================================================
-- STEG-SHIELD 3.0 — SaaS Multi-tenant Database Schema (PostgreSQL)
-- Chuẩn hóa theo Bản đặc tả kỹ thuật MVP (Phần 2: Database Schema)
-- ====================================================================

-- Kích hoạt pgcrypto cho UUID và băm mật khẩu
create extension if not exists "pgcrypto";

-- Định nghĩa các ENUM Types
do $$ begin
  create type user_role as enum ('BGH', 'GVCN', 'TAM_LY');
exception when duplicate_object then null; end $$;

do $$ begin
  create type severity_level as enum ('XANH', 'VANG', 'CAM', 'DO');
exception when duplicate_object then null; end $$;

do $$ begin
  create type report_status as enum ('NEW', 'IN_PROGRESS', 'RESOLVED');
exception when duplicate_object then null; end $$;

-- --------------------------------------------------------------------
-- 1. Table Schools (Thông tin Trường học — Đa người thuê Multi-tenant)
-- --------------------------------------------------------------------
create table if not exists schools (
  school_id     uuid primary key default gen_random_uuid(),
  school_name   varchar(255) not null,
  slug          varchar(100) unique not null,
  public_key    text not null,                 -- Khóa công khai RSA của trường (dùng mã hóa client-side)
  is_active     boolean not null default true,
  created_at    timestamptz not null default now(),
  updated_at    timestamptz not null default now()
);

-- --------------------------------------------------------------------
-- 2. Table Users (Tài khoản Nhà trường — Cán bộ / BGH / GVCN)
-- --------------------------------------------------------------------
create table if not exists users (
  user_id               uuid primary key default gen_random_uuid(),
  school_id             uuid not null references schools(school_id) on delete cascade,
  username              varchar(100) not null,
  email                 varchar(255) unique not null,
  password_hash         varchar(255) not null,
  role                  user_role not null default 'GVCN',
  class_assigned        varchar(50),           -- Dành cho GVCN (VD: '10A1', '11A3')
  private_key_encrypted text not null,         -- Khóa bí mật RSA được mã hóa bằng mật khẩu của user (Zero-Knowledge)
  is_active             boolean not null default true,
  created_at            timestamptz not null default now()
);

create index if not exists idx_users_school on users(school_id);
create index if not exists idx_users_role on users(role);

-- --------------------------------------------------------------------
-- 3. Table Reports (Dữ liệu Báo cáo Cốt lõi)
-- --------------------------------------------------------------------
create table if not exists reports (
  report_id             uuid primary key default gen_random_uuid(),
  school_id             uuid not null references schools(school_id) on delete cascade,
  class_id              varchar(50) not null,
  stego_image_url       text not null,         -- Đường dẫn lưu bức ảnh đã nhúng bằng chứng (LSB PNG)
  report_hash           varchar(64) not null,  -- Mã băm SHA-256 của bằng chứng gốc để bảo đảm tính toàn vẹn pháp lý
  severity_level        severity_level not null default 'XANH', -- Do PhoBERT AI tự động gán
  sanitized_summary     text not null,         -- Đoạn tóm tắt ĐÃ KHỬ ĐỊNH DANH (Do PhoBERT trích xuất)
  status                report_status not null default 'NEW',
  trust_score           integer not null default 85,
  is_observe_mode       boolean not null default false, -- Nạn nhân định tốc độ (Observe Mode)
  created_at            timestamptz not null default now(),
  resolved_at           timestamptz,
  auto_purge_at         timestamptz            -- Ngày tự hủy vĩnh viễn (90 ngày theo NĐ 13/2023/NĐ-CP)
);

create index if not exists idx_reports_school on reports(school_id);
create index if not exists idx_reports_class on reports(class_id);
create index if not exists idx_reports_severity on reports(severity_level);
create index if not exists idx_reports_status on reports(status);

-- --------------------------------------------------------------------
-- 4. Table Audit_Logs (Nhật ký mở khóa bằng chứng Cấp Đỏ — Không thể xóa sửa)
-- --------------------------------------------------------------------
create table if not exists audit_logs (
  log_id        uuid primary key default gen_random_uuid(),
  school_id     uuid not null references schools(school_id) on delete cascade,
  report_id     uuid not null references reports(report_id) on delete cascade,
  user_id       uuid not null references users(user_id) on delete cascade,
  action        varchar(100) not null default 'UNLOCK_EVIDENCE_LEVEL_2',
  ip_address    varchar(45),
  user_agent    text,
  reason        text not null,                 -- Lý do trích xuất bằng chứng khẩn cấp
  created_at    timestamptz not null default now()
);

-- ====================================================================
-- RLS POLICIES (Row-Level Security — Phân quyền theo RBAC)
-- =================================----------------===================
alter table schools enable row level security;
alter table users enable row level security;
alter table reports enable row level security;
alter table audit_logs enable row level security;

-- GVCN: Chỉ xem báo cáo lớp mình, cấp XANH/VANG
-- BGH & TAM_LY: Xem toàn trường, BGH có quyền mở khóa Cấp DO
