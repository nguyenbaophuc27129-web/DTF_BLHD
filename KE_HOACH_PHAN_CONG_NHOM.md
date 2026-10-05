# STEG-SHIELD — KẾ HOẠCH TRIỂN KHAI CHI TIẾT (6/10 → 30/10/2026)

> **Bối cảnh:** toàn bộ phần lập trình ĐÃ XONG (zero-knowledge portal, dashboard,
> AI, rate limit, offline queue, feedback, tài liệu — 33 pytest + 27 vitest xanh).
> Việc còn lại = **triển khai hạ tầng + dữ liệu/model + hồ sơ + video + kiểm chứng**.
> **Deadline cứng: 25/10 nộp hồ sơ Vòng 2. Nội bộ chốt sớm hơn: 23/10.**

Mỗi việc trong kế hoạch bên dưới có đủ 4 phần:
**Chuẩn bị** (cần có gì trước khi bắt) → **Thực hiện** (bấm/copy từng bước) →
**Bằng chứng nộp nhóm** (bằng chứng "xong") → **Lỗi hay gặp** (cách xử lý).

---

# PHẦN 0 — CHUẨN BỊ CHUNG (làm ngay 6/10, trước mọi việc)

## 0.1 Mỗi thành viên cần có

| Cần | Chi tiết |
|---|---|
| Gmail riêng | Đăng ký Supabase/Brevo/Colab/Drive đều bằng Gmail |
| Tài khoản GitHub | Đăng ký miễn phí github.com — cần để deploy Railway/Vercel |
| Máy tính + Chrome | Portal/dashboard chạy trên trình duyệt, không cần cài gì |
| Ứng dụng lưu mật khẩu | Bitwarden (miễn phí, chia sẻ được) — KHÔNG lưu mật khẩu trong Zalo |
| Đọc trước 3 file | `DEPLOYMENT.md`, `docs/ONBOARDING_BGH.md`, `docs/SECURITY_MODEL.md` — không cần hiểu code, chỉ cần hiểu luồng |

## 0.2 Bảng thông tin dùng chung — điền 1 lần, ai cũng phải biết

| Thông tin | Giá trị | Ai giữ |
|---|---|---|
| Domain frontend (prod) | `https://________________.vercel.app` | K1 điền sau A4 |
| API backend (prod) | `https://________________.up.railway.app` | K1 điền sau A2 |
| Slug trường pilot | `dvt-pilot` | cố định, không đổi |
| Mã bảo mật trường | (tự đặt, VD `DVT-2026`) | K1 giữ, trao trực tiếp cho H1 khi họp BGH |
| Link portal cho học sinh | `<domain>/secure-portal?school=dvt-pilot` | H1 dùng cho poster QR |
| Repo GitHub | `github.com/____/steg-shield` (private) | K2 tạo ở A1 |

## 0.3 Thư mục Drive chung

Tạo Google Drive thư mục `STEG-SHIELD — Bằng chứng` với 5 thư mục con:
`A-hatang`, `B-du-lieu`, `C-kiem-chung`, `D-ho-so-video`, `E-hoan-thien`.
Mọi ảnh chụp/số liệu/video đều nộp vào đây — "xong" = có bằng chứng trong thư mục này.

---

# PHẦN 1 — PHÂN VAI

| Vai | Người | Người dự phòng | Quyền hạn |
|---|---|---|---|
| **K1 — Kỹ thuật chính** | Phúc | K2 | Người DUY NHẤT deploy production, giữ mật khẩu gốc, quyết định cắt/bỏ việc khi kẹt |
| **K2 — Kỹ thuật phụ** | ___ | K1 | Deploy phụ, backup, hỗ trợ kiểm chứng |
| **D1 — Dữ liệu & AI** | ___ | K1 | Data viết tay, ViHSD, Colab, MODEL_CARD |
| **H1 — Hồ sơ & đối ngoại** | ___ | K1 | Hồ sơ 11 mục, hỏi BTC, liên hệ GVHD/BGH |
| **V1 — Video & hình ảnh** | ___ | H1 | Video demo, ảnh prod, poster QR |
| **Q1 — Kiểm thử chất lượng** | ___ | K2 | 10 bước kiểm chứng, đo 60s, báo cáo test hằng ngày |

Đội 3 người: K1 + D1(đồng thời H1) + Q1(đồng thời V1/K2).

---

# PHẦN 2 — CHI TIẾT TỪNG VIỆC

## MỐC A — HẠ TẦNG LÊN MẠNG (6/10 → 8/10) · K1 + K2

### A1. Đưa code lên GitHub (K2) — làm ĐẦU TIÊN vì Railway/Vercel deploy từ GitHub

- **Chuẩn bị:** máy K2 đã cài Git; repo local đã có sẵn lịch sử commit.
- **Thực hiện:**
  1. Vào github.com → New repository → tên `steg-shield` → chọn **Private** → Create (không tick README).
  2. Copy URL repo (dạng `https://github.com/<tên>/steg-shield.git`).
  3. Trên máy K2, trong thư mục `steg-shield` chạy:
     ```bash
     git remote add origin <URL-REPO>
     git branch -M main
     git push -u origin main
     ```
  4. GitHub → Settings → Collaborators → mời email GitHub của cả nhóm.
- **Bằng chứng:** link repo trong nhóm; các thành viên clone được: `git clone <URL>`.
- **Lỗi hay gặp:** push bị từ chối vì phân quyền → kiểm tra đã được mời collaborator; quên không thấy file `data/training/` → bình thường, kiểm tra `.gitignore`.

### A2. Supabase — database (K1)

- **Chuẩn bị:** Gmail K1; file `backend/supabase_schema.sql` (đã có trong repo).
- **Thực hiện:**
  1. Vào supabase.com → **Sign in with Google** → cho phép các quyền.
  2. New project: Name `steg-shield`; Database Password → bấm **Generate** và LƯU NGAY vào Bitwarden; Region chọn **Singapore**; Create project (~2 phút khởi tạo).
  3. Menu trái → **SQL Editor** → New query → dán TOÀN BỘ nội dung `supabase_schema.sql` → Run. Kết quả phải in `Success`.
  4. Menu trái → **Table Editor**: kiểm tra đủ 7 bảng: `schools, users, reports, dispatches, notifications, audit_logs, feedback`.
  5. Menu trái → **Storage**: thấy bucket `evidence-images`, bấm vào phải hiện **Private**.
  6. **Settings → API**: copy `Project URL` (→ `SUPABASE_URL`) và key `service_role` (bấm Reveal → `SUPABASE_KEY`). Lưu cả hai vào Bitwarden.
- **Bằng chứng:** 1 ảnh chụp Table Editor đủ 7 bảng + 1 ảnh bucket private →Drive/A-hatang.
- **Lỗi hay gặp:** SQL báo lỗi bảng tồn tại → chạy lại được (schema có `if not exists`); không tìm thấy `service_role` → đang ở trang API của sai project.

### A3. Railway — backend (K1)

- **Chuẩn bị:** A1 xong (repo trên GitHub); các giá trị Supabase từ A2.
- **Thực hiện:**
  1. Vào railway.app → **Login with GitHub** → xác minh tài khoản (Railway có thể yêu cầu xác minh số điện thoại/thẻ ảo để bật trial free — làm ngay, kẹt thì báo nhóm).
  2. New Project → **Deploy from GitHub repo** → chọn `steg-shield` → Railway hỏi deploy root → chọn **backend** (nếu không hỏi: vào service → Settings → **Root Directory** gõ `backend` → Save).
  3. Railway tự nhận Dockerfile và build (~3-5 phút). Build đầu có thể FAIL vì chưa có biến môi trường — **bình thường**, làm tiếp bước 4.
  4. Tab **Variables** → thêm lần lượt (New Variable):

| Biến | Giá trị lấy từ đâu |
|---|---|
| `SECRET_KEY` | lệnh `python -c "import secrets; print(secrets.token_hex(32))"` trên máy |
| `ENCRYPTION_KEY` | lệnh `python -c "import base64, os; print(base64.b64encode(os.urandom(32)).decode())"` |
| `SUPABASE_URL` | A2 bước 6 |
| `SUPABASE_KEY` | A2 bước 6 (service_role — NHỚ: không phải anon key) |
| `FRONTEND_URL` | để tạm `http://localhost:3001`, SỬA lại sau khi có domain Vercel (A4) |
| `SMTP_HOST` = `smtp-relay.brevo.com`, `SMTP_PORT` = `587`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM` | A4 Brevo xong mới điền được |

  5. Tab **Settings → Networking → Generate Domain** → Railway cấp domain dạng `xxx.up.railway.app` → đây là `API_URL`.
  6. Mở `<API_URL>/` trên trình duyệt → phải thấy JSON `"status": "healthy"`.
- **Bằng chứng:** ảnh JSON healthy + domain API ghi vào bảng 0.2 → Drive/A-hatang.
- **Lỗi hay gặp:**
  - Domain báo 502 → Deployment → Logs xem lỗi; nếu log báo port: Dockerfile cố định port 8000 — thử xóa biến `PORT` (nếu có) trong Railway, hoặc nhờ K1 sửa CMD thành `--port ${PORT:-8000}` rồi push lại.
  - Build treo ở bước pip → Logs xem gói nào lỗi; Railway giới hạn RAM build, thử lại Deploy → Restart.

### A4. Brevo — email + Vercel — frontend (K2)

**Phần Brevo (15 phút):**
1. Vào brevo.com → Sign up (Gmail) → bảng điều hành → **SMTP & API** → tab SMTP → **Create new SMTP key** → đặt tên `steg-shield` → copy key.
2. Ghi lại: SMTP login = email đăng ký Brevo; SMTP key vừa copy; sender mặc định = email Brevo.
3. Cần thêm người nhận test để kiểm chứng (dùng chính Gmail nhóm).

**Phần Vercel (15 phút):**
1. Vào vercel.com → **Continue with GitHub** → cho phép truy cập repo.
2. Add New → Project → Import `steg-shield` → ở mục Root Directory bấm **Edit** → chọn `frontend`.
3. Environment Variables thêm:
   - `NEXT_PUBLIC_API_URL` = `API_URL` từ A3 (không có dấu `/` cuối)
   - `NEXT_PUBLIC_PILOT_SLUG` = `dvt-pilot`
4. Deploy → đợi ~2 phút → mở domain Vercel (dạng `steg-shield-xxx.vercel.app`) → thấy trang trường THPT Dương Văn Thì.
5. **Quay lại Railway** → sửa biến `FRONTEND_URL` = domain Vercel (đúng https, không `/` cuối) → Railway tự build lại. Bước này BẮT BUỘC nếu không CORS sẽ chặn mọi request.
- **Bằng chứng:** 2 ảnh — email test gửi được bằng Brevo; trang chủ trên domain Vercel → Drive/A-hatang.
- **Lỗi hay gặp:** Portal báo "Không kết nối được máy chủ" → 90% là sai `NEXT_PUBLIC_API_URL` (thiếu/thừa `/`, http nhầm https) → sửa env → **Deploy lại** (Vercel phải deploy lại sau khi đổi env).

### A5. Seed trường pilot (K1)

- **Chuẩn bị:** máy K1 cài Python 3.11+; file `backend/.env` tạo mới với 2 dòng `SUPABASE_URL=...` và `SUPABASE_KEY=...` (giá trị A2).
- **Thực hiện:**
  ```bash
  cd backend
  pip install -r requirements.txt
  python scripts/seed_pilot.py --slug dvt-pilot --secret-code "DVT-2026"
  ```
  (Tên mã bảo mật nhóm tự thống nhất — khó đoán, dễ đọc, không trùng ngày sinh.)
  1. Script in ra: thông tin trường + **4 tài khoản với mật khẩu ngẫu nhiên — CHỈ IN 1 LẦN**.
  2. Copy ngay toàn bộ khối in ra vào Bitwarden (mục "STEG-SHIELD seed").
  3. Mở `<domain>/dashboard` → đăng nhập `principal@pilot.stegshield.vn` + mật khẩu in ra → vào được hàng đợi (trống).
- **Bằng chứng:** ảnh màn hình đăng nhập được dashboard → Drive/A-hatang (CHE MẬT KHẨU trước khi chụp).
- **Lỗi hay gặp:** "SUPABASE_URL chưa cấu hình" → file `.env` sai thư mục (phải nằm trong `backend/`); "Trường đã tồn tại" → chạy seed 2 lần → dùng slug mới hoặc xóa dòng trong Table Editor.

### A6. Ghi nhận hoàn tất mốc A (K1)

Tối 8/10: cập nhật bảng 0.2 đầy đủ + chốt với nhóm "Mốc A hoàn tất" trước khi sang C.

---

## MỐC B — DỮ LIỆU & MODEL (6/10 → 15/10, chạy song song A) · D1

### B1. Viết data giọng Zalo (64 → 150+ dòng)

- **Chuẩn bị:** mở file `data/manual_examples.csv` (đang có 64 dòng mẫu đúng khuôn dạng); đọc `data/README.md` phần nhãn.
- **Thực hiện:**
  1. Thêm dòng theo đúng khuôn dạng: `"nội dung",<số nhãn>` — có dấu phẩy/dấu ngoặc trong câu thì BẮT BUỘC bọc trong ngoặc kép.
  2. Phân bổ mục tiêu: mỗi nhãn 0/1/2/3/4 đạt **≥ 25 dòng** (tổng ≥ 150).
  3. Quy tắc viết cho đúng giọng: viết thường, viết tắt ("ko", "m", "t", "bn", "lm"), dấu cảm xúc (!, ?, ...), dài 5–30 từ. Xem 64 dòng cũ để bắt chước độ dài và giọng.
  4. Gợi ý viết cho từng nhãn: 0 = chat thường ngày về bài vở/cantin/bóng đá; 1 = cãi nhau nhỏ, bực tức rồi làm hòa; 2 = xa lánh, lập group chặn, nói xấu sau lưng; 3 = dọa tống tiền/quay phim/bêu rếu, nhục mạ trước lớp; 4 = đánh đập có thương tích (chảy máu, bầm, dao, gậy).
  5. **TUYỆT ĐỐI không dùng sự việc/tên thật của học sinh nào** — chỉ viết theo trí tưởng tượng dựa trên kiểu câu phổ biến.
  6. Kiểm tra sau khi viết:
     ```bash
     cd backend && python -c "import pandas as pd; df=pd.read_csv('../data/manual_examples.csv'); print(len(df)); print(df['label'].value_counts().sort_index())"
     ```
     Phải in tổng ≥ 150 và đủ nhãn 0–4, không lỗi đọc CSV.
- **Bằng chứng:** file CSV + kết quả phân bố nhãn → Drive/B-du-lieu.
- **Lỗi hay gặp:** Excel lưu đè mất dấu tiếng Việt → nhớ chọn **CSV UTF-8**; dùng Notepad thì giữ nguyên utf-8.

### B2. Tải UIT-ViHSD

- **Thực hiện:**
  1. Vào github.com/tarudesu/ViHSD (repo chính thức của bộ dataset UIT-ViHSD, LREC 2022) → mục tải dataset (thư mục data hoặc link Google Drive trong README).
  2. Tải file `train.csv` (~31.000 dòng).
  3. Đặt đúng vị trí: `steg-shield/data/external/vihsd/train.csv` (tự tạo thư mục `external/vihsd`).
  4. Chạy kiểm chứng: `cd backend && python scripts/prepare_dataset.py` — đầu ra phải có dòng `+ uit-vihsd: ... dòng` và tổng tăng lên vài nghìn.
- **Bằng chứng:** ảnh output chạy prepare_dataset → Drive/B-du-lieu.
- **Lỗi hay gặp:** không tìm thấy file trong Drive của repo → trong README có link Drive/HuggingFace, tải bản train.csv gốc; file tải về tên khác (vihsd_train.csv) → đổi tên thành `train.csv`.

### B3. Gộp dataset + upload lên Drive

1. Chạy lại `python scripts/prepare_dataset.py` sau khi B1+B2 xong.
2. Yêu cầu đạt: mỗi lớp ≥ 800 dòng (xem bảng "Phân bố lớp" cuối output). File xuất ở `data/training/combined_dataset.csv`.
3. Drive cá nhân D1 → tạo thư mục `MyDrive/steg-shield/` → upload `combined_dataset.csv` vào đó.
- **Bằng chứng:** ảnh phân bố lớp + ảnh file trên Drive → Drive/B-du-lieu.

### B4. Chạy Colab fine-tune PhoBERT

- **Chuẩn bị:** B3 xong; Gmail D1; file `backend/notebooks/finetune_phobert_colab.ipynb`.
- **Thực hiện:**
  1. Vào colab.research.google.com → File → **Upload notebook** → chọn file ipynb ở trên.
  2. **Runtime → Change runtime type → T4 GPU → Save.** (Bước này bắt buộc, nếu không sẽ chậm gấp 10 lần.)
  3. Runtime → **Run all**. Cell 2 hiện popup xin quyền Drive → Allow. Nếu cell 2 không thấy file dataset → nó sẽ hiện nút upload → chọn `combined_dataset.csv`.
  4. Đợi chạy hết: tổng ~30–60 phút (4 epoch, mỗi epoch ~10–15 phút). Giữ tab mở, không khóa máy (kích hoạt "keep awake" nếu Colab hỏi).
  5. Nếu giữa chừng bị ngắt kết nối: mở lại notebook → Runtime T4 → chạy Cell 1→4 rồi Cell 5 — Trainer **tự tiếp tục từ checkpoint** đã lưu Drive, không mất công train lại từ đầu.
  6. Cell 6 hiện bảng số liệu + confusion matrix; Cell 7 lưu model vào Drive `MyDrive/steg-shield/phobert-stegshield/final` + in `metrics.json`.
  7. (Tùy chọn, sau khi mọi thứ ổn) Cell 8: push model lên HuggingFace Hub **private** — cần tạo tài khoản HF + token write; model này nối vào backend qua biến `HF_MODEL_ID`/`HF_TOKEN` trên Railway.
- **Bằng chứng:** file `metrics.json` + `confusion_matrix.png` tải về → Drive/B-du-lieu.
- **Lỗi hay gặp:** "CUDA out of memory" → Runtime → Restart runtime rồi chạy lại (giữ T4); hết quota GPU trong ngày → đổi tài khoản Gmail nhóm khác, hoặc để mai chạy (dataset nhỏ nên nhanh); cell 2 báo không mount được Drive → đăng nhập đúng Gmail chứa file dataset.

### B5. Điền MODEL_CARD + quyết định đạt/không đạt

1. Mở `docs/MODEL_CARD.md`, điền mọi chỗ `[ĐIỀN]`: macro-F1, accuracy, tổng dataset, phân bố lớp, dán bảng per-class từ Cell 6.
2. **Mốc đạt: macro-F1 ≥ 0.85.**
   - Đạt → báo nhóm + chuyển model vào prod (bước tùy chọn ở B4.7, rồi K1 thêm biến `HF_MODEL_ID` + `HF_TOKEN` vào Railway).
   - Chưa đạt → vòng 2: D1 viết thêm ~100 dòng manual (quy trình B1), chạy lại B3→B4. Hạn vòng 2: **17/10**.
3. Ghi SỐ THẬT vào hồ sơ — nếu sau vòng 2 vẫn dưới 0.85 thì ghi đúng số + giải thích phương hướng cải thiện. Trung thực được đánh giá cao hơn con số đẹp.
- **Bằng chứng:** MODEL_CARD đã điền đầy đủ → Drive/B-du-lieu.

---

## MỐC C — KIỂM CHỨNG TRÊN PROD (9/10 → 18/10) · Q1 (+K2 hỗ trợ)

### C1. Chạy 10 bước kiểm chứng

- **Chuẩn bị:** Mốc A xong; 2 thiết bị (máy tính + điện thoại); hộp thư test (Gmail Q1).
- **Thực hiện:** lần lượt 10 bước cuối file `DEPLOYMENT.md` — với mỗi bước:
  1. Làm đúng như mô tả.
  2. Chụp màn hình KẾT QUẢ (đạt hoặc lỗi) → đặt tên `C1-buoc<so>-<dat|loi>.png` → Drive/C-kiem-chung.
  3. Ghi vào bảng kết quả (khuôn mẫu):

| Bước | Tên | Kết quả (Đạt/Lỗi) | Ảnh | Ghi chú |
|---|---|---|---|---|

  4. Gặp lỗi → tạo tin nhắn "LỖI C1-buoc<N>" trong nhóm kèm ảnh + mô tả đủ để người khác tái hiện được (bấm gì, thấy gì) → K1 sửa → Q1 kiểm tra lại.
- **Bằng chứng:** bảng kết quả 10/10 Đạt + thư mục ảnh → Drive/C-kiem-chung.

### C2. Đo kịch bản vàng: L4 → email BGH < 60 giây

1. Chuẩn bị: máy 1 mở portal; máy 2 (điện thoại) mở Gmail BGH (email principal seed) và mở đồng hồ bấm giây.
2. Bấm giờ NGAY khi bấm "Gửi an toàn" trên portal → dừng khi thư hiện trong hộp inbox (kiểm cả thư mục spam — nếu nằm spam phải chỉ ra trong báo cáo).
3. Lặp 3 lần với nội dung khác nhau. Ghi cả 3 con số.
4. Đạt: cả 3 lần < 60 giây. Không đạt → nghi ngờ email chậm: kiểm tra Brevo dashboard (số mail gửi/thất bại), Railway logs.
- **Bằng chứng:** bảng 3 số đo + 1 video ngắn màn hình 1 lần đo → Drive/C-kiem-chung.

### C3. Giám sát hằng ngày (từ 9/10 đến 30/10)

Mỗi ngày 1 tin nhắn vào nhóm theo khuôn mẫu (xem Phần 3.2) + 1 báo cáo test nhỏ: mở `/` xem healthy, submit 1 báo cáo thử, kiểm tra email đến. Lý do: Supabase free tier cần hoạt động thường xuyên, đồng thời phát hiện sớm sự cố prod.
- **Bằng chứng:** lịch sử tin nhắn hằng ngày trong Zalo nhóm.

---

## MỐC D — HỒ SƠ + VIDEO (15/10 → 23/10) · H1 + V1

### D1. Hỏi BTC điều khoản "chưa từng đạt giải" — LÀM NGAY TUẦN NÀY

1. Tìm kênh liên hệ chính thức của Data for Life (dataforlife.vn → mục liên hệ/fanpage).
2. Gửi tin nhắn/email theo mẫu:
   > "Em là thành viên đội tham gia Data for Life 2026. Đề nghị Ban tổ chức làm rõ: điều khoản 'dự án chưa từng đạt giải' được hiểu như thế nào đối với dự án đã đạt giải 'Sáng kiến phòng chống bạo lực học đường' do [tổ chức] trao tặng năm 2026? Dự án có được phép tham dự không ạ? Em cảm ơn."
3. Lưu tin nhắn gửi + câu trả lời (ảnh chụp) → Drive/D-ho-so-video. **Nếu câu trả lời là không được phép → báo nhóm NGAY để có phương án.**
- **Bằng chứng:** ảnh chụp hỏi–đáp BTC.

### D2. Hoàn thiện hồ sơ 11 mục

- **Chuẩn bị:** số liệu từ các mốc trước: macro-F1 + accuracy (B5), 3 số đo 60s (C2), ảnh prod đẹp (C1), link video (D3), tên + lớp + vai trò toàn đội.
- **Thực hiện:**
  1. Mở `HO_SO_DFL2026_THUYET_MINH_DU_AN.md` (thư mục gốc BLHĐ).
  2. Điền **Mục 9**: danh sách thành viên đủ 3–10 người theo thể lệ.
  3. Điền **Phụ lục D** + mọi chỗ ghi "số liệu minh họa": thay bằng số thật từ trên.
  4. Chèn ảnh prod vào chỗ mô tả giao diện (portal, dashboard, thống kê, panic mode).
  5. Rà soát lần cuối: không còn chữ "TODO", "điền", "minh họa"; số liệu khớp MODEL_CARD; chính tả tên trường/người chuẩn.
- **Bằng chứng:** file hồ sơ bản đầy đủ (PDF nếu thể lệ yêu cầu) → Drive/D-ho-so-video.
- **Lỗi hay gặp:** hồ sơ đổi mẫu so với năm trước → đối chiếu trang dataforlife.vn mục hồ sơ Vòng 2, cập nhật theo đúng mẫu mới nhất.

### D3. Quay video demo < 5 phút

- **Chuẩn bị:** prod ổn định; OBS Studio (quay màn hình, miễn phí) hoặc tính năng quay màn hình Windows (Win+G); micro ổn; kịch bản dưới in ra.
- **Shotlist chi tiết (tổng ~4 phút):**

| Cảnh | Thời gian | Nội dung | Lời thoại gợi ý |
|---|---|---|---|
| 1 | 0:00–0:25 | Slide mở đầu: vấn đề bạo lực học đường + logo STEG-SHIELD | "Mỗi ngày có hàng nghìn học sinh im lặng chịu bạo lực vì sợ không an toàn khi lên tiếng…" |
| 2 | 0:25–1:05 | Trực tiếp: mở link portal → nhập mã bảo mật → điền nội dung L4 ("bị đánh, chảy máu") + đính 1 ảnh → submit | "Học sinh nộp báo cáo ẩn danh — nội dung được MÃ HÓA ngay trên điện thoại của bạn" |
| 3 | 1:05–1:30 | Cắt sang màn hình email BGH nhận thư (hiện đồng hồ nếu được) | "Trong vòng 60 giây, Ban giám hiệu nhận được cảnh báo" |
| 4 | 1:30–2:30 | Dashboard: đăng nhập → mở báo cáo → nhập mã → thấy bằng chứng giải mã → bấm Phân tích AI → xác nhận L4 | "Giáo viên giải mã bằng chứng ngay trên máy mình — máy chủ không bao giờ thấy nội dung" |
| 5 | 2:30–3:10 | Kịch bản 2: báo cáo pre-triage Cấp 1 → Phân tích AI nâng lên Cấp 3 → băng đỏ "AI đã NÂNG CẤP" | "AI tinh chỉnh mức độ — nếu phát hiện nghiêm trọng hơn, BGH được thông báo lại tự động" |
| 6 | 3:10–3:40 | Trang thống kê + bấm Ctrl+Shift+X (panic mode) → giao diện học tập | "Một phím tắt ẩn toàn bộ dấu vết khi học sinh bị ép xem" |
| 7 | 3:40–4:20 | Slide kiến trúc zero-knowledge (3 ô: học sinh mã hóa / server mù nội dung / giáo viên giải mã) + số liệu F1 + lời kết | "Toàn bộ chạy trên hạ tầng miễn phí — sẵn sàng nhân rộng cho mọi trường" |

  1. Quay thử 1 cảnh trước để chỉnh cỡ chữ trình duyệt (Ctrl+ +) cho nét khi xem điện thoại.
  2. Quay từng cảnh riêng, dựng nối bằng CapCut (miễn phí). Thêm phụ đề chữ cho lời thoại.
  3. Xuất MP4 1080p, đặt tên `steg-shield-demo.mp4`, kiểm tra xem lại trọn vẹn 1 lần.
- **Bằng chứng:** file mp4 (dưới 200MB nếu thể lệ giới hạn) → Drive/D-ho-so-video.
- **Lỗi hay gặp:** quay mà lộ mã bảo mật/ mật khẩu thật → dùng mã demo riêng, che vùng nhập khi dựng; chữ trên video nhỏ quá → tăng zoom trình duyệt 110–125%.

### D4. Poster QR

1. Link QR = `<domain-vercel>/secure-portal?school=dvt-pilot` (kiểm tra link mở được trên điện thoại TRƯỚC khi in).
2. Tạo QR: dùng python `pip install qrcode` → `python -c "import qrcode; qrcode.make('LINK').save('qr.png')"` hoặc công cụ web miễn phí bất kỳ.
3. Nội dung poster: tiêu đề "Kênh lắng nghe ẩn danh — THPT Dương Văn Dì"; QR to (≥ 5×5 cm); 3 dòng: "Quét mã → nhập mã bảo mật trường → kể chuyện bạn đang gặp. Nội dung mã hóa, không ai biết bạn là ai."; dòng phụ "Khẩn cấp: gọi 113 hoặc báo phụ huynh ngay".
4. Xuất A4 PDF 300dpi → Drive/D-ho-so-video.
- **Lỗi hay gặp:** QR quét không vào → kiểm tra link có https và đúng slug; in ảnh mờ → in từ file PDF gốc không chụp lại màn hình.

### D5. Rà + NỘP hồ sơ (hard deadline nội bộ 23/10)

1. Checklist trước khi bấm nộp: [ ] đủ thành viên Mục 9 · [ ] số liệu thật · [ ] video link mở được · [ ] tên trường/người đúng chính tả · [ ] file đúng định dạng thể lệ yêu cầu · [ ] đã tải bản lưu về máy.
2. Bấm nộp → chụp màn hình xác nhận nộp thành công → Drive/D-ho-so-video → báo nhóm.

---

## MỐC E — HOÀN THIỆN + BÀN GIAO TRƯỜNG (26/10 → 30/10) · cả nhóm

### E1. Backup tổng (K2)

| Thứ | Cách | Nơi lưu |
|---|---|---|
| Code | `git push` + tạo tag: `git tag v0.2-mvp && git push origin v0.2-mvp` | GitHub |
| Database | Supabase → Table Editor → từng bảng → Export CSV | Drive/E-hoan-thien/db |
| Storage ảnh | Tải thủ công các file evidence (hoặc ghi nhận có thể bỏ qua — ảnh stego có thể tạo lại) | Drive/E-hoan-thien |
| Model PhoBERT | Drive D1 → tải `phobert-stegshield/final` về máy K2 (zip) | máy K2 + Drive |
| Biến env | Xuất danh sách biến Railway/Vercel (KHÔNG giá trị) ra file text | Drive/E-hoan-thien |

### E2. Kiểm tra bảo mật cuối (K1)

1. Đối chiếu mục 7 `docs/SECURITY_MODEL.md` từng dòng.
2. Quét repo: `git grep -iE "(password|secret|token)\s*=\s*['\"][^'\"]{8,}"` — không được có giá trị thật.
3. Kiểm tra 401/403: mở `<domain>/dashboard` chưa đăng nhập → bị đá về login; gọi API `/api/v1/reports` không token → 401.
4. Đổi mật khẩu các tài khoản seed nếu đã từng nhập trên máy dùng chung.
- **Bằng chứng:** checklist gạch đầu dòng có kết quả → Drive/E-hoan-thien.

### E3. Video chốt + slide (V1)

Chỉnh video theo số liệu đo thật (C2), thêm cảnh trang thống kê nếu còn thiếu; dựng bộ slide 5–7 trang cho buổi demo trường (dùng lại 7 cảnh shotlist).

### E4. Chuẩn bị họp BGH (H1)

1. In `docs/ONBOARDING_BGH.md` (1 trang) — mỗi BGH thành viên 1 bản.
2. In poster QR (D4) 3–5 bản.
3. Lên lịch gặp cô GVHD trước → nhờ giới thiệu với BGH; thời điểm đề xuất: sau 25/10 khi hồ sơ đã nộp.
4. Chuẩn bị demo trực tiếp 5 phút: chạy sẵn portal trên điện thoại + dashboard trên máy tính (không demo live phần gõ mật khẩu — đã đăng nhập sẵn từ trước).

### E5. Demo nội bộ + ghi nhận góp ý (cả nhóm)

Chạy demo cho cô GVHD + vài bạn ngoài nhóm (người chưa từng dùng — để xem có tự hiểu không). Ghi MỌI góp ý vào 1 file `GOPY-DEMO.md` (mục nào khó hiểu, lỗi gì) — sửa cái nhanh được trước 30/10, cái còn lại ghi vào lộ trình sau thi.

---

# PHẦN 3 — QUY TRÌNH PHỐI HỢP

## 3.1 Họp 10 phút — 20h00 mỗi tối (Zalo gọi)

Mỗi người trả lời đúng 3 câu, không lan man:
1. Hôm qua xong việc gì (kèm bằng chứng)?
2. Hôm nay làm gì (việc số nào trong kế hoạch)?
3. Có chặn gì không?

K1 ghi lại 3 dòng tóm tắt cuối buổi: ai làm gì / chặn gì / quyết định gì.

## 3.2 Khuôn tin nhắn báo cáo hằng ngày (Q1 + tất cả khi xong việc)

```
[06/10] [K2] — Báo cáo mốc A1
Xong: push GitHub xong, repo private, đã mời 5 thành viên
Bằng chứng: github.com/... (link)
Chặn: không
```

## 3.3 Định nghĩa "XONG"

Việc chỉ tính xong khi: (1) tiêu chí đạt trong bảng thỏa, (2) bằng chứng nằm trong
thư mục Drive đúng mốc, (3) tin nhắn bàn giao theo khuôn 3.2 đã gửi.
"Chạy được trên máy mình" CHƯA phải xong.

## 3.4 Quy tắc an toàn

- Mật khẩu/mã bảo mật/SMTP key: CHỈ trong Bitwarden. Zalo nhắn theo dạng "đã lưu Bitwarden mục X, bạn tự mở".
- K1 là người duy nhất thao tác trên production. Người khác muốn thử → báo K1 mở quyền hoặc xem chung màn hình.
- Không đổi gì trong Supabase Table Editor bằng tay (trừ khi K1 chỉ định) — dữ liệu sai một ô là hỏng luồng giải mã.

## 3.5 Khi bị chặn

Kẹt quá 4 giờ → gửi tin nhắn "CHẶN" + ảnh lỗi + đã thử những gì → K1 quyết định trong buổi tối cùng ngày: sửa / đổi người / đổi cách / cắt việc. Không ai tự ôm việc chặn quá 1 ngày.

---

# PHẦN 4 — RỦI RO & PHƯƠNG ÁN

| Rủi ro | Dấu hiệu | Phương án |
|---|---|---|
| Không đăng ký được Railway/Vercel (yêu cầu xác minh thẻ/SĐT) | 6/10 kẹt | Nhờ cô GVHD dùng tài khoản trường; hoặc chuyển Render/Fly.io (backend cùng Dockerfile) |
| Brevo chặn domain gửi | mail vào spam/từ chối | Đổi sang Gmail app-password (SMTP_HOST=smtp.gmail.com); kênh dự phòng: in-app notification vẫn hoạt động không cần email |
| F1 < 0.85 sau vòng 2 (17/10) | metrics.json | Ghi số thật + trình bày phương hướng; điểm cộng kỹ thuật nằm ở zero-knowledge + hệ thống hoàn chỉnh, không chỉ ở model |
| Colab hết quota GPU | thông báo GPU unavailable | Đổi Gmail thành viên khác; hoặc train với 2 epoch (đủ chạy demo, ghi chú trong MODEL_CARD) |
| Ảnh stego lỗi trên prod (máy thật khác máy test) | decode thất bại | Chạy ngay `/dev/stego-test` trên prod để khoanh vùng client/server; phương án cuối: nộp kèm script Python stego như hồ sơ đã mô tả |
| Thành viên bận học đột xuất | trống vai | Người dự phòng trong Phần 1 vào thay ngay (phải biết mật khẩu mục tương ứng TRƯỚC, lưu sẵn Bitwarden) |
| Sát giờ nộp hồ sơ | > 22/10 chưa xong D2 | Ưu tiên tuyệt đối D2+D5; cắt E3 (dùng video D3 đóng hồ sơ) |

# PHẦN 5 — VIỆC ĐÃ XONG, NHÓM ĐỪNG LÀM LẠI

Code backend + frontend + tests (zero-knowledge portal, dashboard, thống kê, feedback,
rate limit, offline queue, panic mode, notebook Colab, 4 file tài liệu) — đã commit
đủ trên Git. Nhóm chỉ **thực hiện theo mốc A→E**. Mọi ý tưởng tính năng mới ghi vào
file `LOTRINH-SAUTHI.md`, KHÔNG làm trước 25/10.
