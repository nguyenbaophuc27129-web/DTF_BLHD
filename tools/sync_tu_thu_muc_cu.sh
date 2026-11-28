#!/usr/bin/env bash
# Đồng bộ working tree (file chưa commit + file bị .gitignore) từ thư mục cũ
#   BLHĐ/steg-shield  ->  BLHĐ/DFL_TOP30/steg-shield
# Chạy từ thư mục DFL_TOP30:  bash tools/sync_tu_thu_muc_cu.sh
# Chỉ dùng trong giai đoạn chuyển đổi. Khi làm việc chính thức, sửa code
# trực tiếp trong DFL_TOP30/steg-shield và KHÔNG quay lại thư mục cũ.
set -e
cd "$(dirname "$0")/.."

OLD="../steg-shield"
NEW="steg-shield"

for f in \
  backend/app/core/database.py \
  backend/app/main.py \
  backend/app/models/schema.py \
  backend/stegshield.db \
  backend/supabase_schema.sql \
  backend/tests/conftest.py \
  frontend/app/page.tsx \
  frontend/next.config.js \
  TAI_KHOAN_DEMO.md \
  backend/app/core/seed_data.py \
  backend/tests/test_posts.py \
  frontend/.env.local ; do
  if [ -f "$OLD/$f" ]; then
    cp "$OLD/$f" "$NEW/$f"
    echo "copied  $f"
  else
    echo "MISSING $f"
  fi
done

rm -rf "$NEW/backend/scripts" "$NEW/backend/storage" "$NEW/frontend/public/storage"
cp -r "$OLD/backend/scripts" "$NEW/backend/scripts"
cp -r "$OLD/backend/storage" "$NEW/backend/storage"
cp "$OLD"/frontend/public/*.html "$NEW/frontend/public/"
cp "$OLD/frontend/public/k12_banner.png" "$NEW/frontend/public/"
cp -r "$OLD/frontend/public/storage" "$NEW/frontend/public/storage"
echo "== Xong. Kiểm tra: git status --short | grep -v '^R ' =="
