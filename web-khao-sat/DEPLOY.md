# DEPLOY web-khao-sat lên Railway

> **Đọc trước:** ngày khảo sát chính thức (03/12) kế hoạch gốc là **chạy tại trường
> bằng `chay_web.bat` trong LAN** — không phụ thuộc internet. Railway dùng khi cần
> link công khai (BGH xem từ xa, dự phòng, demo sau giờ G).
> Railway không còn gói free vĩnh viễn: trial khởi tạo có tín dụng dùng một lần,
> sau đó gói Hobby tính phí thấp. **Ngay sau khi đóng phiếu, tải CSV về máy** —
> dữ liệu quý hơn server.

## Vì sao Railway

- Giống stack steg-shield (nhóm đã quen), deploy trực tiếp từ GitHub repo này.
- Có **Volume** gắn disk thật → SQLite (`web_khao_sat.db`) **không mất** khi
  restart/redeploy. (Serverless thuần — Vercel Functions, Cloud Run không volume —
  KHÔNG dùng được với SQLite.)

## 5 bước (≈ 10 phút)

### Bước 1 — Tạo project từ GitHub

1. Đăng nhập https://railway.com → **New Project** → **Deploy from GitHub repo**.
2. Chọn repo `nguyenbaophuc27129-web/DTF_BLHD` (cần cấp quyền truy cập cho Railway
   ở lần đầu).
3. Railway sẽ build cả repo — **chưa vội**, sang bước 2 để chỉ build thư mục đúng.

### Bước 2 — Trỏ Root Directory vào `web-khao-sat`

Service → tab **Settings** → mục **Build/Deploy** → **Root Directory** = `web-khao-sat`
→ Save → **Deploy** lại. Railway dùng `nixpacks.toml` + `Procfile` trong thư mục đó:
Python 3.13, cài `requirements.txt` (+ best-effort `requirements-export.txt` cho
`.sav`), start `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`.

### Bước 3 — Variables (thay cho file `.env`)

Service → tab **Variables** → **Raw Editor**, dán:

```
SECRET_KEY=<sinh bằng lệnh dưới — KHÔNG dùng giá trị mẫu>
ADMIN_EMAIL=admin@stegshield.vn
ADMIN_PASSWORD=<mật khẩu thật, KHÔNG dùng steg-shield-2026>
DATABASE_URL=sqlite:////data/web_khao_sat.db
```

Sinh `SECRET_KEY`:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

⚠️ `DATABASE_URL` có **4 dấu gạch chéo**: `sqlite:////data/...` = đường dẫn tuyệt đối
`/data/...` trên volume.

### Bước 4 — Volume cho SQLite (bắt buộc)

Service → tab **Storage** (hoặc **Volumes**) → **New Volume** → **Mount path** = `/data`
→ gắn vào service web.

> Bỏ bước này thì DB ghi vào ổ container tạm — **mất toàn bộ phiếu khi redeploy**.
> Kiểm chứng: sau khi deploy xong, nộp thử 1 phiếu → restart service → dashboard
> vẫn thấy phiếu đó.

### Bước 5 — Domain

Service → tab **Settings** → **Networking** → **Generate Domain** → nhận
`https://<tên>.up.railway.app` (HTTPS tự có). Ba trang cần mở thử:

```
https://<tên>.up.railway.app/             ← landing + counter
https://<tên>.up.railway.app/khao-sat.html
https://<tên>.up.railway.app/admin.html   ← login bằng Variables ở Bước 3
```

## Sau khi deploy — checklist trước khi phát link

- [ ] Làm xong **CHECKLIST TRƯỚC KHI PHÁT THẬT** trong `README.md`: điền SĐT Phòng
      Tham vấn (`phòng ___, SĐT ___` trong `backend/survey_config.py` + footer
      `web/index.html`), đổi mật khẩu admin, `SECRET_KEY` thật.
- [ ] Nộp thử 1 phiếu HS + 1 GV → dashboard hiện đúng ≤ 5s.
- [ ] Tải thử đủ 5 file export từ dashboard (`.sav` phải báo 503 nếu build bỏ qua
      pyreadstat — bình thường, dùng CSV + `.sps`).
- [ ] Link admin **không đăng công khai** — chỉ nhóm dự án/BGH.

## Vận hành

| Việc | Cách |
|---|---|
| Sửa code | `git push` → Railway tự redeploy; **phiếu không mất** (nằm trên volume) |
| Backup dữ liệu | Dashboard → nút **CSV** tải về; làm NGAY sau khi đóng phiếu + định kỳ trong ngày |
| Xem log | Service → tab **Deployments/Logs** (cảnh báo admin mặc định hiện ở đây nếu quên Variables) |
| Server ngủ/đông | Free/hobby có thể giới hạn RAM/CPU — ngày khảo sát lớn nên vẫn ưu tiên chạy LAN tại trường |
| Dừng chi phí | Sau khi xuất CSV về máy: Settings → **Delete Service** (volume xoá theo — đã backup thì không sợ) |

## Nếu không dùng Railway

- **Firebase `*.web.app`**: cần Cloud Run (container) + DB ngoài (Supabase Postgres,
  đổi `DATABASE_URL` sang `postgresql+psycopg://...`) — phức tạp hơn, chỉ chọn nếu
  bắt buộc tên miền `web.app`.
- **Render free**: dễ deploy nhưng disk tạm thời → bắt buộc gắn Postgres, và free
  Postgres có hạn dùng — không khuyến nghị cho phiếu khảo sát thật.
