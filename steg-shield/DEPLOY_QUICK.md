# 🚀 DEPLOY 0 ĐỒNG — Firebase Hosting (web.app) + Hugging Face Space (bản 06/12)

> Link giám khảo dạng `https://<tên>.web.app` — như web.app cũ, giám khảo chỉ bấm là thấy,
> không cần cài gì. Backend API chạy trên Hugging Face Space (free cpu-basic).
> **Không thẻ, không phí, không lộ key**: token/secret chỉ đi qua file cục bộ hoặc Space Secrets.

## Đã chuẩn bị sẵn trên máy này (đã kiểm)

| Hạng mục | Trạng thái |
|---|---|
| Frontend export tĩnh | ✅ build PASS 14 route → `frontend/out/` (3,7MB) |
| Route động `[id]` | ✅ đã đổi thành `/dashboard/reports/view?id=...` (tĩnh được) |
| vitest | ✅ 40/40 PASS |
| `deploy_hf/` | ✅ Dockerfile (non-root, torch CPU, nấu sẵn PhoBERT) + script upload |
| firebase-tools CLI | ✅ 15.38.1 — **chưa login** |
| huggingface_hub | ✅ 1.8.0 (upload + đặt secrets qua API) |

## BƯỚC 1 — Hugging Face backend (~15-25 phút build, chỉ 1 lần)

1. Tạo token write: huggingface.co → Settings → Access Tokens → New token (type **Write**).
   **Lưu token vào file ngoài repo**, ví dụ `C:\Users\Admin\hf_token.txt` (KHÔNG gửi vào chat).
2. Chạy (thay đường dẫn file token):
   ```bash
   cd steg-shield/backend
   python deploy_hf/deploy_hf.py --token-file C:/Users/Admin/hf_token.txt
   ```
   Script tự: tạo Space `steg-shield-api` (sdk docker, free) → upload app → đặt secrets
   `SECRET_KEY` / `ENCRYPTION_KEY` (sinh ngẫu nhiên, không in ra màn hình).
3. Chờ build trên https://huggingface.co/spaces/<user>/steg-shield-api → thấy **Runtime URL**:
   `https://<user>-steg-shield-api.hf.space` — mở gốc thấy `{"status": "healthy"}`.

## BƯỚC 2 — Firebase Hosting frontend (link web.app)

1. `firebase login` (mở browser — bạn bấm xác nhận; từng deploy web.app cũ nên có sẵn tài khoản).
2. Tôi chạy giúp phần còn lại:
   ```bash
   cd steg-shield/frontend
   firebase projects:create steg-shield-dvt        # nếu id bị trùng → đổi đuôi
   firebase use steg-shield-dvt
   STATIC_EXPORT=1 NEXT_PUBLIC_API_URL=<Runtime URL bước 1> \
     NEXT_PUBLIC_PILOT_SLUG=thpt-duong-van-thi npx next build
   firebase deploy --only hosting
   ```
3. → **DOMAIN** `https://steg-shield-dvt.web.app` — link gửi giám khảo.

Quay lại bước 1 bổ sung CORS (đặt secret `FRONTEND_URL=<DOMAIN>` cho Space — tôi chạy
`deploy_hf.py` lần 2 với `--frontend-url`, Space tự restart; CORS đã `allow_origins=["*"]`
nên thực ra demo chạy được ngay cả khi bỏ qua bước này).

## BƯỚC 3 — Kiểm chứng 5 phút (trên DOMAIN thật)

1. `DOMAIN/secure-portal?school=thpt-duong-van-thi` → gửi báo cáo thử L4
   (mã bảo mật trường demo: `MA-BAO-MAT-2026` — seed tự nạp khi Space khởi động).
2. `DOMAIN/dashboard/login` → `bgh@duongvanthi.edu.vn / Bgh@2026` → decode → nhãn Cấp 4.
3. `DOMAIN/verify` → dán mã SHA-256 biên nhận → "tồn tại".
4. Widget nhúng: `DOMAIN/cong-hoc-tap.html` giữ logo 3 giây → cổng ẩn.

## Cần biết (giới hạn của bản free — nói thật khi BGK hỏi)

- Space free **ngủ sau 48h không truy cập**: request đầu chậm ~1-2 phút (bấm trước demo để đánh thức).
- DB demo là SQLite trong Space: **mất dữ liệu khi rebuild** (seed tự nạp lại). Muốn bền → Supabase sau.
- AWSome tránh claim "production-ready": nói "bản demo cloud free-tier, kiến trúc production dùng Supabase Postgres".

## Kế hoạch B — 2 tiếng trước giờ G

- Offline kit `bo-cai/chay_demo_offline.bat` + QR tới `web-khao-sat` (Render).
- Video 150s + 7 clip tính năng trong `video/remotion/out/` quay sẵn — không phụ thuộc mạng.

## Đã từng vỡ — đừng lặp

- Route động Next.js không export tĩnh được → đã chuyển hết sang query param (`view?id=`).
- `useSearchParams` không bọc Suspense vỡ build tĩnh → dùng `window.location.search`.
- Token HF/railway/vercel KHÔNG dán vào chat — lưu file, đọc bằng `--token-file`.
- Railway đã BỎ (tránh đốt credit) — không `railway init` nữa.
- KHÔNG commit `.env.local`, `*.db`, `out/` (đã có .gitignore chặn).
