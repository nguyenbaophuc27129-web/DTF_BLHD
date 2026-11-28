-- ============================================================
-- STEG-SHIELD 2.0 — Supabase Schema (Zero-Knowledge Pilot)
-- Chạy file này trong Supabase SQL Editor (một lần duy nhất).
--
-- Nguyên tắc zero-knowledge:
--   Server CHỈ lưu ảnh stego (PNG) + hash + metadata.
--   KHÔNG có cột plaintext nào. Không ai đọc được nội dung
--   nếu không có mã bảo mật trường + client-side decode.
-- ============================================================

-- Bật extension gen_random_uuid (có sẵn trên Supabase)
create extension if not exists "pgcrypto";

-- ------------------------------------------------------------
-- 1. schools — trường thí điểm
--    kdf_salt: salt công khai cho PBKDF2 (không cần bí mật,
--              nhưng là của riêng trường để tránh rainbow table)
--    secret_challenge_hash: bcrypt( SHA-256(mã bảo mật) )
--    → server không bao giờ biết mã bảo mật thô
-- ------------------------------------------------------------
create table if not exists schools (
  id                    uuid primary key default gen_random_uuid(),
  slug                  text unique not null,           -- vd: 'dvt-pilot'
  name                  text not null,                  -- vd: 'THPT Dương Văn Dì'
  key_version           integer not null default 1,     -- phục vụ xoay khóa sau này
  kdf_salt              text not null,                  -- base64, 16 byte
  secret_challenge_hash text not null,                  -- bcrypt của SHA-256 hex
  is_active             boolean not null default true,
  created_at            timestamptz not null default now()
);

-- ------------------------------------------------------------
-- 2. users — giáo viên / BGH / admin
--    Học sinh KHÔNG có tài khoản (nộp ẩn danh qua portal)
-- ------------------------------------------------------------
create table if not exists users (
  id            uuid primary key default gen_random_uuid(),
  school_id     uuid not null references schools(id) on delete cascade,
  email         text unique not null,
  password_hash text not null,          -- bcrypt (passlib)
  full_name     text not null,
  role          text not null check (role in
                ('SUPER_ADMIN','BGH','GVCN','GV','SO_GDDT','STUDENT','PHU_HUYNH')),
  phone         text,
  is_active     boolean not null default true,
  created_at    timestamptz not null default now()
);

create index if not exists idx_users_school_role on users(school_id, role);

-- ------------------------------------------------------------
-- 3. reports — chỉ lưu ảnh stego + hash + metadata
--    KHÔNG có cột plaintext nào ở đây
-- ------------------------------------------------------------
create table if not exists reports (
  id             uuid primary key default gen_random_uuid(),
  school_id      uuid not null references schools(id) on delete cascade,
  storage_path   text not null,          -- path trong bucket 'evidence-images'
  image_sha256   text not null,          -- hash ảnh stego để chống thay đổi
  pre_level      integer check (pre_level between 1 and 4),  -- cấp độ pre-triage phía học sinh
  level          integer check (level between 1 and 4),      -- cấp độ sau phân tích AI
  status         text not null default 'pending'
                 check (status in ('pending','analyzing','dispatched','resolved','false_alarm')),
  is_anonymous   boolean not null default true,
  evidence_count integer not null default 0,  -- học sinh tự khai (tin nhắn/ảnh/ghi âm)
  analysis       jsonb,                  -- kết quả /analyze (không chứa plaintext)
  client_meta    jsonb,                  -- {key_version, capacity_used, ...} từ client
  created_at     timestamptz not null default now(),
  updated_at     timestamptz not null default now()
);

create index if not exists idx_reports_school_created on reports(school_id, created_at desc);
create index if not exists idx_reports_status on reports(status);

-- ------------------------------------------------------------
-- 4. dispatches — lịch sử điều phối (1 báo cáo có thể nhiều lần
--    khi AI nâng cấp mức độ)
-- ------------------------------------------------------------
create table if not exists dispatches (
  id          uuid primary key default gen_random_uuid(),
  report_id   uuid not null references reports(id) on delete cascade,
  level       integer not null check (level between 1 and 4),
  target_roles jsonb not null default '[]',   -- ["gvcn","principal"]
  created_at  timestamptz not null default now()
);

create index if not exists idx_dispatches_report on dispatches(report_id);

-- ------------------------------------------------------------
-- 5. notifications — hộp thư in-app của giáo viên
-- ------------------------------------------------------------
create table if not exists notifications (
  id         uuid primary key default gen_random_uuid(),
  user_id    uuid not null references users(id) on delete cascade,
  report_id  uuid references reports(id) on delete cascade,
  type       text not null check (type in
             ('new_report','report_assigned','report_escalated','report_resolved','emergency_alert','system')),
  title      text not null,
  content    text not null,
  is_read    boolean not null default false,
  created_at timestamptz not null default now()
);

create index if not exists idx_notifications_user on notifications(user_id, is_read, created_at desc);

-- ------------------------------------------------------------
-- 6. audit_logs — mỗi lần xem / giải mã / phân tích đều ghi
-- ------------------------------------------------------------
create table if not exists audit_logs (
  id         uuid primary key default gen_random_uuid(),
  user_id    uuid references users(id) on delete set null,  -- null = hành động ẩn danh
  report_id  uuid references reports(id) on delete set null,
  action     text not null,        -- submit | view | decode | analyze | dispatch | login | export
  detail     jsonb,
  ip         inet,
  created_at timestamptz not null default now()
);

create index if not exists idx_audit_report on audit_logs(report_id, created_at desc);
create index if not exists idx_audit_user on audit_logs(user_id, created_at desc);

-- ------------------------------------------------------------
-- 7. feedback — vòng lặp retrain (giáo viên chấm lại AI)
-- ------------------------------------------------------------
create table if not exists feedback (
  id              uuid primary key default gen_random_uuid(),
  report_id       uuid not null references reports(id) on delete cascade,
  user_id         uuid not null references users(id) on delete cascade,
  is_correct      boolean not null,          -- AI đánh giá đúng không?
  suggested_level integer check (suggested_level between 1 and 4),
  comment         text,
  -- văn bản GIÁO VIÊN chủ động đóng góp để retrain (không phải plaintext
  -- học sinh — chỉ điền khi giáo viên đồng ý đóng góp dữ liệu)
  sample_text     text,
  created_at      timestamptz not null default now()
);

create index if not exists idx_feedback_report on feedback(report_id);

-- ------------------------------------------------------------
-- 8. posts — bài đăng cổng học tập (mô phỏng K12Online)
--    Nội dung ngụy trang của cổng học tập công khai: bài giảng,
--    bài tập, học liệu, thông báo do GV/BGH đăng. TÁCH BIỆT hoàn toàn
--    với bảng reports của hệ STEG-SHIELD (không liên quan bằng chứng).
-- ------------------------------------------------------------
create table if not exists posts (
  id           text primary key,               -- 'PST-' + hex, do backend sinh
  school_id    uuid not null references schools(id) on delete cascade,
  author_id    uuid,                           -- không FK: user bị xóa vẫn giữ bài
  author_name  text not null,
  post_type    text not null check (post_type in
               ('BAI_GIANG','BAI_TAP','THONG_BAO','HOC_LIEU')),
  subject      text,
  title        text not null,
  content      text,
  target_class text not null default 'ALL',    -- 'ALL' hoặc '10A1'…
  deadline     timestamptz,                    -- chỉ BAI_TAP: hạn nộp
  link_url     text,
  created_at   timestamptz not null default now(),
  updated_at   timestamptz not null default now()
);

create index if not exists idx_posts_school_created on posts(school_id, created_at desc);
create index if not exists idx_posts_type on posts(post_type);
create index if not exists idx_posts_target on posts(target_class);

-- ------------------------------------------------------------
-- RLS: backend dùng service-role key (bỏ qua RLS).
-- Bật RLS + không policy nào = client anon/authed KHÔNG đọc
-- trực tiếp được bất kỳ bảng nào → mọi truy cập phải qua API.
-- ------------------------------------------------------------
alter table schools      enable row level security;
alter table users        enable row level security;
alter table reports      enable row level security;
alter table dispatches   enable row level security;
alter table notifications enable row level security;
alter table audit_logs   enable row level security;
alter table feedback     enable row level security;
alter table posts        enable row level security;

-- ------------------------------------------------------------
-- Storage: bucket riêng tư 'evidence-images'
-- (Supabase UI: Storage → New bucket → Name: evidence-images,
--  Public: OFF. Các lệnh dưới đây tạo bucket + policy từ chối hết)
-- ------------------------------------------------------------
insert into storage.buckets (id, name, public)
values ('evidence-images', 'evidence-images', false)
on conflict (id) do nothing;

-- Không tạo policy đọc/ghi nào cho bucket → chỉ service-role key
-- của backend (qua signed URL do server tạo) truy cập được.
