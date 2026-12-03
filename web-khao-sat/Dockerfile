# STEG-SHIELD web-khao-sat — image dùng cho Cloud Run / Docker (DEPLOY_MIEN_PHI.md, phương án B)
# Local: docker build -t khao-sat . && docker run -p 8050:8050 -e SECRET_KEY=xxx khao-sat
FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt requirements-export.txt ./
RUN pip install --no-cache-dir -r requirements.txt \
    && (pip install --no-cache-dir -r requirements-export.txt || true)

COPY backend ./backend
COPY web ./web

ENV PORT=8050
EXPOSE 8050

CMD ["sh", "-c", "uvicorn backend.main:app --host 0.0.0.0 --port ${PORT}"]
