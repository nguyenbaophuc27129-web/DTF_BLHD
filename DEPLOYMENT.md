# 🚢 STEG-SHIELD Deployment Guide

## Prerequisites

- GitHub account
- Railway account (miễn phí)
- Vercel account (miễn phí)
- Supabase account (miễn phí)

## Step 1: Database Setup (Supabase)

1. Đăng ký tại [supabase.com](https://supabase.com)

2. Tạo project mới:
   - Name: `steg-shield`
   - Region: Singapore (hoặc gần Việt Nam nhất)

3. Tạo schema (7 bảng + bucket `evidence-images` riêng tư):
   - Mở **SQL Editor** trong Supabase Dashboard
   - Copy toàn bộ nội dung file `backend/supabase_schema.sql` và chạy
   - Kết quả đúng: 7 bảng `schools, users, reports, dispatches, notifications, audit_logs, feedback` + bucket `evidence-images` (private)

4. Lấy thông tin kết nối:
   - Project URL → `SUPABASE_URL`
   - **service_role key** (Settings → API, khóa bí mật, KHÔNG để vào frontend) → `SUPABASE_KEY`
   - Database URL (Settings → Database, connection string) → `SUPABASE_DB_URL` (nếu dùng)

## Step 2: Backend Deployment (Railway)

1. Đăng ký tại [railway.app](https://railway.app)

2. Install Railway CLI:
```bash
npm i -g railway
railway login
```

3. Deploy backend:
```bash
cd steg-shield/backend

# Link to GitHub (hoặc deploy trực tiếp)
railway init

# Set environment variables
railway variables set SUPABASE_URL="your-supabase-url"
railway variables set SUPABASE_KEY="your-supabase-key"
railway variables set SUPABASE_DB_URL="your-supabase-db-url"
railway variables set SECRET_KEY="your-secret-key"
railway variables set ENCRYPTION_KEY="your-32-byte-encryption-key"

# Deploy
railway up
```

4. Lấy URL backend từ Railway Dashboard → `API_URL`

## Step 3: Frontend Deployment (Vercel)

1. Đăng ký tại [vercel.com](https://vercel.com)

2. Install Vercel CLI:
```bash
npm i -g vercel
vercel login
```

3. Deploy frontend:
```bash
cd steg-shield/frontend

# Set environment variable
vercel env add NEXT_PUBLIC_API_URL

# Deploy
vercel
```

4. Làm theo hướng dẫn để:
   - Link GitHub repo
   - Configure settings
   - Deploy

## Step 4: Configure CORS

Trong backend code, thêm frontend URL vào CORS settings:

```python
# backend/app/main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-frontend.vercel.app"],  # Add production URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## Step 5: Testing

1. Test production backend:
```bash
curl https://your-backend.railway.app/health
```

2. Test production frontend:
   - Mở `https://your-frontend.vercel.app`
   - Giữ tại góc phải dưới (3s) để kích hoạt
   - Test submit report

## Environment Variables Summary

### Backend
```
SUPABASE_URL=
SUPABASE_KEY=
SUPABASE_DB_URL=
SECRET_KEY=
ENCRYPTION_KEY=
FRONTEND_URL=https://your-frontend.vercel.app
```

### Frontend
```
NEXT_PUBLIC_API_URL=https://your-backend.railway.app
```

## Troubleshooting

### Backend không start
- Check logs: `railway logs`
- Verify environment variables
- Check database connection

### Frontend không connect được
- Verify CORS settings
- Check API URL
- Check browser console for errors

### AI Model không load
- Download model trước khi deploy
- Hoặc dùng model pre-downloaded

## Custom Domain (Optional)

### Vercel
1. Go to Project Settings → Domains
2. Add custom domain
3. Configure DNS records

### Railway
1. Go to Project Settings → Domains
2. Add custom domain
3. Configure DNS records

---

**Happy Deploying! 🚀**
