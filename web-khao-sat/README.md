# web-khao-sat — Web quảng bá + khảo sát chính thức STEG-SHIELD

Web app **tách rời hoàn toàn** khỏi sản phẩm `steg-shield/`: 1 process FastAPI
phục vụ cả web tĩnh lẫn API, **không import gì** từ code sản phẩm, không dùng
chung DB — steg-shield tắt thì web này vẫn chạy đầy đủ.

| Trang | Đường dẫn | Dành cho ai |
|---|---|---|
| Landing quảng bá | `/` (index.html) | mọi người — hero + số liệu chuẩn `02_SO_CHUAN_DUY_NHAT.md` + counter realtime |
| Khảo sát ẩn danh | `/khao-sat.html` | HS (11 câu) / GV (10 câu) — bản 03/12 chuẩn IEEE/APA |
| Dashboard admin | `/admin.html` | nhóm dự án/BGH — thống kê realtime (poll 5s) + xuất SPSS/R |

## Chạy 1-click (port 8050)

Double-click **`chay_web.bat`** — tự `pip install`, start server, mở browser.

```
http://127.0.0.1:8050/            ← landing + counter
http://127.0.0.1:8050/khao-sat.html
http://127.0.0.1:8050/admin.html  ← login admin
```

Chạy tay nếu cần:

```bash
python -m pip install -r requirements.txt
python -m uvicorn backend.main:app --port 8050
```

Muốn link công khai cho BGH xem từ xa: deploy lên Railway (có Volume lưu SQLite,
không mất phiếu khi redeploy) — xem **`DEPLOY.md`**. Ngày khảo sát chính thức vẫn
chạy tại trường trong LAN (không phụ thuộc internet).

## `.env` — bắt buộc làm trước khi phát thật

```bash
copy .env.example .env
# sinh khóa bí mật:
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Sửa trong `.env`: `SECRET_KEY`, `ADMIN_EMAIL`, `ADMIN_PASSWORD`, `DATABASE_URL`
(mặc định SQLite `./web_khao_sat.db`). Thiếu `SECRET_KEY` → server dùng khóa tạm
+ in cảnh báo — **token đăng nhập vỡ khi restart**, chỉ dùng để chạy thử.

Admin tự seed lúc startup nếu DB rỗng. Xóa nhầm `web_khao_sat.db` → restart là
tự tạo lại (phiếu khảo sát mất — nếu đã có phiếu thật thì đừng xóa!).

## Xuất dữ liệu cho SPSS / R (5 nút trong dashboard)

| Nút | File | Ghi chú |
|---|---|---|
| `.sav` | khao_sat_raw.sav | **Tùy chọn** — cần `pip install -r requirements-export.txt` (pyreadstat). Máy không có → nút báo 503, dùng 2 nút dưới là đủ |
| `CSV` | khao_sat_raw.csv | utf-8-sig (Excel mở tiếng Việt đúng); mã câu ở dòng đầu, mã số option từ 1 |
| `Codebook` | codebook.md | bảng biến: tên, nhãn, giá trị, n, missing |
| `analysis.R` | analysis.R | mở RStudio, đặt cùng thư mục với CSV rồi `source('analysis.R')` — chạy sẵn prop.test (ý nghĩa thống kê của Delta), chisq.test (khối × chứng kiến), t.test (niềm tin theo khối) |
| `.sps` | khao_sat_syntax.sps | **Luôn hoạt động kể cả khi không có pyreadstat**: đặt cạnh CSV, mở bằng SPSS và Run All — nó tự `GET DATA` đọc CSV + gắn nhãn |

Wide table: 1 dòng/phiếu; option thứ `k` trong config → giá trị `k`;
câu chọn nhiều GV03 tách one-hot `GV03_1..GV03_6` (MULTIPLE RESPONSE của SPSS).

## Tách biệt kỹ thuật với steg-shield

- Không import module nào của `steg-shield/`; DB riêng `web_khao_sat.db`.
- Port 8050 (tránh 8000 của backend sản phẩm, 3001 của frontend).
- Bảo mật: bcrypt (pin `bcrypt==4.0.1` — passlib 1.7.4 vỡ với bcrypt mới), JWT HS256 24h.
- Riêng tư: **không lưu IP thô** — chỉ `sha256(ip + ngày VN)` (salt theo ngày,
  chống theo dõi xuyên ngày); rate limit 5 lần nộp/IP/phút.
- Timeline thống kê bucket theo UTC+7 cố định (không phụ thuộc tzdata trên Windows).

## Chart.js vendored — tại sao nằm trong repo

`web/assets/chart.umd.min.js` (v4, ~200KB) được tải thủ công 1 lần và commit
luôn — hội trường thi thường **không có mạng**, không dùng CDN được.
Nếu thiếu file: dashboard vẫn hiện đủ số, chỉ mất 3 biểu đồ và có cảnh báo.
Tải lại: lấy `dist/chart.umd.min.js` từ Chart.js v4 (GitHub releases / jsdelivr).

## Test

```bash
python -m pytest          # toàn bộ test phải xanh
```

Triết lý repo: mọi số assert đều **tính ra từ data seed** (bảng phân bố ghi rõ
trong docstring từng test) — không có kỳ vọng hard-code không giải thích được.

## CHECKLIST TRƯỚC KHI PHÁT THẬT

- [ ] **Điền thông tin Phòng Tham vấn** — 2 placeholder `phòng ___, SĐT ___`
      trong `backend/survey_config.py` (cả `HS_CONFIRM_MESSAGE` và
      `GV_CONFIRM_MESSAGE`) + footer `web/index.html`.
- [ ] **Đổi mật khẩu admin** — tạo `.env`, không dùng mặc định
      `admin@stegshield.vn / steg-shield-2026`.
- [ ] **Đặt `SECRET_KEY` thật** trong `.env` (khóa tạm vỡ token khi restart).
- [ ] Xác nhận server chạy trong mạng trường (LAN/wifi trường) đúng như kế
      hoạch phát qua GVCN; landing chỉ trích số có nguồn `02_SO_CHUAN_DUY_NHAT.md`.
- [ ] Chạy `python -m pytest` xanh ngay trước buổi phát.
