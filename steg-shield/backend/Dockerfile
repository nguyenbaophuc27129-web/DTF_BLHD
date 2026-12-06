FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements — bản gọn cho Render free (512MB, không torch):
# AI tự chạy rule-based; bản đầy đủ torch dùng requirements.txt khi chạy local/offline kit.
COPY requirements-render.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements-render.txt

# Copy application
COPY . .

# Expose port
EXPOSE 8000

# Run application — Railway/Render.inject PORT; local giữ 8000
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
