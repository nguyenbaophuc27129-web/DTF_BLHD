---
title: STEG-SHIELD API
emoji: 🛡️
colorFrom: blue
colorTo: orange
sdk: docker
app_port: 7860
pinned: false
---

# STEG-SHIELD API — Hugging Face Space

Backend FastAPI của STEG-SHIELD (chống bạo lực học đường — zero-knowledge).

- PhoBERT (`vinai/phobert-base`) nấu sẵn vào cache của image lúc build.
- SECRET_KEY / ENCRYPTION_KEY đặt bằng **Space Secrets** (không nằm trong code).
- DB demo: SQLite tự seed trường `thpt-duong-van-thi` lúc khởi động (mất dữ liệu khi rebuild — chấp nhận cho demo).
- Miễn phí gói cpu-basic; ngủ sau 48h không ai truy cập (request đầu tiên sau khi ngủ chậm hơn ~1 phút).
