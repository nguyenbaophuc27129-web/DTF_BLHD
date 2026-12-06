# STEG-SHIELD API — Hugging Face Space (Docker, FREE cpu-basic)
# Yêu cầu HF Spaces: container chạy với user uid=1000, app lắng nghe app_port (7860).
FROM python:3.11-slim

RUN useradd -m -u 1000 user

WORKDIR /app
RUN chown user:user /app

USER user
ENV PATH="/home/user/.local/bin:$PATH"
ENV PYTHONUNBUFFERED=1

# torch CPU TRƯỚC (bỏ wheel CUDA ~3GB — ảnh gọn, build nhanh)
RUN pip install --no-cache-dir torch==2.1.1 --index-url https://download.pytorch.org/whl/cpu

COPY --chown=user:user requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Nấu sẵn cache PhoBERT vào image → khởi động container không cần tải model
ENV HF_HOME=/app/hf_cache
RUN python -c "from transformers import AutoTokenizer, AutoModel; AutoTokenizer.from_pretrained('vinai/phobert-base'); AutoModel.from_pretrained('vinai/phobert-base')"

COPY --chown=user:user app ./app

ENV PORT=7860
EXPOSE 7860
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-7860}"]
