#!/usr/bin/env bash
# STEG-SHIELD offline kit — mở cả 2 server demo từ 1 lệnh (macOS/Linux/Git Bash)
# Dùng: bash bo-cai/chay_demo_offline.sh   (Ctrl+C để dừng cả hai)
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

echo "[1/2] Backend:  http://127.0.0.1:8000  (từ steg-shield/backend — db seed chính thức)"
(cd "$ROOT/steg-shield/backend" && python -m uvicorn app.main:app --host 0.0.0.0 --port 8000) &
BACK_PID=$!

echo "[2/2] Frontend: http://localhost:3001"
(cd "$ROOT/steg-shield/frontend" && npm run dev) &
FRONT_PID=$!

trap 'kill $BACK_PID $FRONT_PID 2>/dev/null; exit 0' INT TERM

sleep 12
echo
echo "→ Mở trình duyệt: http://localhost:3001/"
echo "→ Tắt demo: Ctrl+C (tự kill cả 2 server)"
wait
