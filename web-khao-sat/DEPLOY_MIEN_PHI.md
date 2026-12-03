# DEPLOY MIỄN PHÍ DÀI HẠN — web-khao-sat cho 1500+ người khảo sát

> Mục tiêu: một link công khai (HTTPS) **miễn phí vĩnh viễn** (không phụ thuộc tín dụng
> trial), chịu được 1500+ phiếu + người xem landing, chạy tiếp cả tháng mà không mất tiền
> hay mất dữ liệu. File `DEPLOY.md` cũ là hướng dẫn Railway — dùng cho **ngày khảo sát
> chính thức** (tín dụng trial một lần), còn file này là kế hoạch **lâu dài**.

## 0. Toán sức chứa — vì sao free tier đủ dùng

| Đại lượng | Số | Free tier | Hệ số dư |
|---|---|---|---|
| 1 phiếu (JSON answers) | ~1–2 KB | — | — |
| 1500 phiếu + admin | **~5 MB** | Supabase Postgres free 500 MB | **~100×** |
| Request poll (mỗi tab mở 1 câu/5s) | 60 tab mở ≈ 12 req/s | Cloud Run free 2 triệu req/tháng | dư xa |
| Băng thông landing (~110 KB/lượt × 5000 lượt/tháng) | ~550 MB | Render free 100 GB/tháng | ~180× |
| CPU xử lý (stats <100 ms bằng Python) | không đáng kể | — | — |

Kết luận: bài toán 1500+ phiếu là bài toán **nhẹ** — mọi giới hạn free tier đều dư,
thứ duy nhất phải đúng kỹ thuật là **không được lưu SQLite vào disk tạm thời**.

## 1. Chọn phương án

| Phương án | Chi phí | Ngủ khi im lặng? | Dữ liệu bền? | Khó dễ | Dùng khi |
|---|---|---|---|---|---|
| **A. Render free + Supabase Postgres** (khuyến nghị) | 0đ vĩnh viễn | Có — ~50s người đầu tiên | Có (DB ngoài) | ★☆☆ | Mặc định |
| **B. Cloud Run + Supabase Postgres** | 0đ (2 triệu req/tháng) | Scale-to-zero, dậy ~3–5s | Có (DB ngoài) | ★★☆ | Muốn không ngủ lâu |
| **C. Railway** (`DEPLOY.md` cũ) | trial một lần | Không | Có (volume) | ★☆☆ | Ngày khảo sát chính thức |
| **D. LAN tại trường** (`chay_web.bat`) | 0đ | Không | Có (máy trường) | ☆☆☆ | Không cần link internet |

Nguyên tắc chung của A và B: **web host không giữ dữ liệu** (không SQLite),
SQLite chỉ thay bằng **Supabase Postgres free** — app đã hỗ trợ sẵn qua biến
`DATABASE_URL` (driver `psycopg` đã thêm vào `requirements.txt`).

---

## 2. Phương án A — Render free + Supabase Postgres (≈ 20 phút)

### Bước A1 — Tạo database miễn phí trên Supabase (lưu 10 phút)

1. Đăng nhập https://supabase.com → **New project** (chọn region gần nhất: Singapore).
2. Đặt database password (lưu lại) → chờ tạo xong (~2 phút).
3. Menu **Connect** (hoặc Project Settings → Database) → lấy chuỗi **Session Pooler**
   (port 5432, có sẵn `?sslmode=require`). Nó có dạng:
   ```
   postgresql://postgres.<proj>:<pass>@aws-0-<region>.pooler.supabase.com:5432/postgres
   ```
4. Đổi scheme cho SQLAlchemy (thêm `+psycopg`) — biến env sẽ dùng:
   ```
   DATABASE_URL=postgresql+psycopg://postgres.<proj>:<pass>@aws-0-<region>.pooler.supabase.com:5432/postgres?sslmode=require
   ```

> Vì sao Session Pooler: Supabase ngừng cấp IPv4 direct connection cho free mới;
> pooler hoạt động qua IPv4 và giữ connection nhẹ cho web app nhỏ.

### Bước A2 — Deploy web service trên Render

1. Đăng nhập https://render.com bằng GitHub → **New → Web Service** → chọn repo
   `nguyenbaophuc27129-web/DTF_BLHD` (cấp quyền lần đầu).
2. Cấu hình:
   - **Root Directory**: `web-khao-sat`
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`
   - **Instance Type**: **Free**
3. Tab **Environment** → thêm biến (Raw):

   ```
   SECRET_KEY=<python -c "import secrets; print(secrets.token_urlsafe(48))">
   ADMIN_EMAIL=<email thật của nhóm>
   ADMIN_PASSWORD=<mật khẩu thật — KHÔNG dùng mật khẩu mặc định>
   DATABASE_URL=<chuỗi Bước A1>
   ```

4. **Create Web Service** → chờ build (~4 phút) → nhận domain
   `https://<ten>.onrender.com`.

### Bước A3 — Kiểm chứng

- [ ] Mở `https://<ten>.onrender.com/` — landing hiện counter (n `= 0` thì hiện `—`).
- [ ] Nộp 1 phiếu HS + 1 GV tại `/khao-sat.html` → `/admin.html` login thấy ≤ 5s.
- [ ] **Test bền vững**: nộp thử 1 phiếu → Render Dashboard → **Manual Deploy →
  Restart service** → đợi dậy → phiếu vẫn còn (đây là ý nghĩa của Postgres ngoài).
- [ ] Tải đủ 5 file export (`.sav` 503 là bình thường nếu build bỏ qua pyreadstat —
  dùng CSV + `.sps`).

### Bước A4 — Chấp nhận và né "cold start"

Render free **ngủ sau 15 phút im lặng**; người click đầu tiên chờ ~50 giây.

- Trong giờ khảo sát: mở sẵn 1 tab `/admin.html` và bật **UptimeRobot** (free,
  ping `https://<ten>.onrender.com/api/public/summary` mỗi 5 phút) — service không ngủ.
- UptimeRobot không tốn gì và không vi phạm điều khoản Render (traffic thật của tab
  dashboard cộng lại cũng nhỏ).

---

## 3. Phương án B — Cloud Run + Supabase (không ngủ lâu, hơi kỹ thuật)

Cloud Run free tier (2 triệu request/tháng, 360k GB-giây) là free **vĩnh viễn** của
Google, scale về 0 khi không ai dùng và dậy lại trong ~3–5 giây — trải nghiệm tốt
hơn Render, đổi lại cần `gcloud` một lần.

```bash
cd web-khao-sat
gcloud run deploy khao-sat \
  --source . \
  --region asia-southeast1 \
  --allow-unauthenticated \
  --set-env-vars "DATABASE_URL=<chuỗi A1>,SECRET_KEY=<khoa>,ADMIN_EMAIL=<email>,ADMIN_PASSWORD=<mk>" \
  --min-instances 0 --max-instances 2
```

(`--source .` tự build từ `Dockerfile` có sẵn trong thư mục này; cần bộ `gcloud`
đăng nhập project có bật billing **free tier** — không bị tính tiền nếu dưới ngưỡng.)
Nếu muốn dứt điểm cold start: `--min-instances 1` vẫn nằm trong free tier cho lưu
lượng này (1 instance luôn chạy ≈ 173 GB-giờ/tháng < 360k giây free).

---

## 4. Sau khi lên mạng — checklist trước khi phát link

- [ ] Hoàn tất **CHECKLIST TRƯỚC KHI PHÁT THẬT** trong `README.md`: điền SĐT Phòng
  Tham vấn (2 chỗ `phòng ___, SĐT ___` trong `backend/survey_config.py` + footer
  `web/index.html`), đổi `ADMIN_*`, `SECRET_KEY` thật.
- [ ] Link `/admin.html` **không đăng công khai** — chỉ nhóm dự án/BGH.
- [ ] Nộp thử HS + GV, dashboard ≤ 5s, tải thử CSV mở bằng Excel (tiếng Việt đúng
  nhờ BOM).
- [ ] **Backup là của bạn**: dashboard → nút **CSV** → tải về ngay sau khi đóng phiếu
  + cuối mỗi tuần. Cloud free có thể đổi chính sách bất cứ lúc nào; file CSV trong
  máy là thứ duy nhất chắc chắn.

## 5. Giới hạn trung thực của phương án miễn phí

- **Render free**: ngủ 15 phút (đã có UptimeRobot), CPU chậm — 1500 phiếu vẫn ổn
  nhưng đừng trông tải hàng nghìn tab dashboard cùng lúc.
- **Supabase free**: project tạm dừng sau **7 ngày không hoạt động** (đây là lý do
  UptimeRobot ping cả API — request vào Postgres giữ project "sống"); 500 MB đủ
  ~100× nhu cầu của 1500 phiếu.
- **Cloud Run**: cần thẻ để kích hoạt Google account nhưng dưới ngưỡng free thì
  không tính tiền; kiểm tra tab Billing hàng tháng.
- Dù chọn gì: **CSV về máy sau khi đóng phiếu là luật** — "dữ liệu quý hơn server".
