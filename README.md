# 🛡️ STEG-SHIELD - Hệ sinh thái AI chống bạo lực học đường

## 📋 Giới thiệu

STEG-SHIELD là một sáng kiến công nghệ nhằm bảo vệ học sinh trước bạo lực học đường trên không gian mạng. Hệ thống kết hợp 3 công nghệ tiên tiến:

1. **Cổng tiếp nhận vô hình** - Tích hợp vào website trường học
2. **Công nghệ giấu tin (Steganography)** - Mã hóa bằng chứng vào ảnh
3. **AI phân tích bạo lực trắng** - Nhận diện mỉa mai, tẩy chay, cô lập

## 🏆 Thành tích

- 🥇 Giải nhất quốc gia "Sáng kiến phòng chống bạo lực học đường" 2026
- 🏆 Top 250 toàn quốc AI Young Guru 2026

## 🛠️ Tech Stack

### Backend
- Python 3.11+
- FastAPI
- PyTorch + Transformers (PhoBERT)
- Pillow + stepic + cryptography
- Supabase (PostgreSQL)

### Frontend
- Next.js 14
- TypeScript
- TailwindCSS
- Framer Motion

### Deploy
- Railway (Backend)
- Vercel (Frontend)

## 📁 Cấu trúc dự án

```
steg-shield/
├── backend/
│   ├── app/
│   │   ├── api/          # API endpoints
│   │   ├── core/         # Configuration
│   │   ├── models/       # Data schemas
│   │   ├── services/     # Business logic
│   │   │   ├── steganography.py
│   │   │   ├── ai_engine.py
│   │   │   └── dispatcher.py
│   │   └── main.py       # FastAPI app
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/
│   ├── app/              # Next.js app
│   ├── components/       # React components
│   ├── lib/              # Utilities
│   ├── package.json
│   └── ...
└── docs/
```

## 🚀 Quick Start

### Backend Setup

```bash
cd backend

# Tạo virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Chỉnh sửa .env với các giá trị của bạn

# Chạy server
uvicorn app.main:app --reload
```

Backend sẽ chạy tại `http://localhost:8000`

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Chạy development server
npm run dev
```

Frontend sẽ chạy tại `http://localhost:3000`

## 🔐 Tính năng

### 1. Cổng tiếp nhận vô hình

- Easter Egg activation (Giữ 3 giây để kích hoạt)
- Panic Mode (Ctrl+Shift+X để chuyển giao diện)
- Giao diện ngụy trang

### 2. Steganography Module

- LSB (Least Significant Bit) steganography
- AES-256 encryption
- Nhúng by chứng vào ảnh bình thường

### 3. AI Engine

- PhoBERT cho sentiment analysis tiếng Việt
- Phân loại 4 cấp độ:
  - Level 1 (Xanh): Mâu thuẫn nhỏ
  - Level 2 (Vàng): Tẩy chay, nói xấu
  - Level 3 (Cam): Đe dọa danh dự
  - Level 4 (Đỏ): Bạo lực vật lý

### 4. Dispatch System

- Tự động gửi thông báo theo cấp độ
- Level 1 → GVCN
- Level 2 → Tổ tư vấn tâm lý
- Level 3 → BGH + GVCN
- Level 4 → BGH + Cơ quan chức năng

## 📝 API Documentation

Xem API docs tại `http://localhost:8000/docs` khi backend đang chạy

### Main Endpoints

```
POST   /api/v1/steganography/encode
POST   /api/v1/steganography/decode
POST   /api/v1/reports/submit
POST   /api/v1/ai/analyze
GET    /api/v1/reports/:id
```

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

## 🚢 Deployment

### Backend (Railway)

```bash
# Login
railway login

# Initialize project
railway init

# Deploy
railway up
```

### Frontend (Vercel)

```bash
# Install Vercel CLI
npm i -g vercel

# Deploy
vercel
```

Xem [DEPLOYMENT.md](./DEPLOYMENT.md) để biết chi tiết.

## 🔒 Security

- Mã hóa AES-256 cho by chứng
- TLS cho transport
- Rate limiting
- Trust Score System

## 📄 License

Đây là dự án phi lợi nhuận phục vụ mục đích giáo dục.

## 👨‍💻 Tác giả

**Nguyễn Bảo Phúc**
- Lớp 11A4, THPT Dương Văn Thì
- GVHD: Cô Lê Thị Nguyệt Châu

## 🙏 Cảm ơn

- Trường THPT Dương Văn Thì
- Cô Lê Thị Nguyệt Châu
- Ba mẹ và bạn bè

---

**STEG-SHIELD - Bảo vệ một cách vô hình, hiện diện ở mọi nơi**
