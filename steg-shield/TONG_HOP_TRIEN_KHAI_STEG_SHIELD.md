# STEG-SHIELD 2.0 — TỔNG HỢP KẾ HOẠCH TRIỂN KHAI (1 file duy nhất)

> **File này tự chứa đầy đủ mọi thứ**: chuẩn bị — phân công — thực hiện từng bước —
> bằng chứng — phối hợp — rủi ro. Nhóm chỉ cần đọc file này.
> (Các file `DEPLOYMENT.md`, `docs/*` giữ làm tài liệu tham chiếu kỹ thuật sâu.)
>
> **Bối cảnh:** phần lập trình ĐÃ XONG toàn bộ (33 pytest + 27 vitest xanh):
> zero-knowledge portal, dashboard, AI, rate limit, offline queue, feedback,
> notebook Colab, tài liệu. Việc còn lại = hạ tầng + dữ liệu/model + hồ sơ + video.
> **Deadline cứng: 25/10 nộp hồ sơ Vòng 2 — nội bộ chốt 23/10.** Hoàn thiện 30/10.

Mỗi việc có đủ 4 phần: **Chuẩn bị → Thực hiện (từng bước) → Bằng chứng → Lỗi hay gặp**.

---

# MỤC LỤC

- PHẦN 0 — Chuẩn bị chung
- PHẦN 1 — Phân vai
- PHẦN 2 — Mốc A: Hạ tầng lên mạng (6–8/10)
- PHẦN 3 — Mốc B: Dữ liệu & model (6–15/10)
- PHẦN 4 — Mốc C: Kiểm chứng prod (9–18/10)
- PHẦN 5 — Mốc D: Hồ sơ + video (15–23/10)
- PHẦN 6 — Mốc E: Hoàn thiện + bàn giao trường (26–30/10)
- PHẦN 7 — Quy trình phối hợp
- PHẦN 8 — Rủi ro & phương án
- PHỤ LỤC A — Kiến trúc hệ thống (3 phút hiểu)
- PHỤ LỤC B — Lệnh sẵn dùng (copy-paste)
- PHỤ LỤC C — Việc đã xong (đừng làm lại)

---

# PHẦN 0 — CHUẨN BỊ CHUNG (6/10, trước mọi việc)

## 0.1 Mỗi thành viên cần có

| Cần | Chi tiết |
|---|---|
| Gmail riêng | Đăng ký Supabase/Brevo/Colab/Drive |
| Tài khoản GitHub | github.com — cần để deploy Railway/Vercel |
| Máy tính + Chrome | Toàn bộ hệ thống chạy trên trình duyệt |
| Bitwarden (hoặc KeePass) | Lưu mật khẩu — KHÔNG BAO GIỜ gửi mật khẩu qua Zalo |
| Đọc trước | PHỤ LỤC A của file này (3 phút) + `docs/ONBOARDING_BGH.md` |

## 0.2 Bảng thông tin dùng chung — điền 1 lần

| Thông tin | Giá trị | Ai điền |
|---|---|---|
| Domain frontend (prod) | `https://__________.vercel.app` | K1 sau A5 |
| API backend (prod) | `https://__________.up.railway.app` | K1 sau A3 |
| Slug trường pilot | `dvt-pilot` (cố định) | — |
| Mã bảo mật trường | nhóm tự đặt (VD `DVT-2026`) | K1 giữ |
| Link portal học sinh | `<domain>/secure-portal?school=dvt-pilot` | H1 (poster QR) |
| Repo GitHub private | `github.com/____/steg-shield` | K2 tạo (A1) |

## 0.3 Thư mục Drive chung "STEG-SHIELD — Bằng chứng"

5 thư mục con: `A-hatang`, `B-du-lieu`, `C-kiem-chung`, `D-ho-so-video`, `E-hoan-thien`.
**"Xong" = có bằng chứng trong thư mục này.**

---

# PHẦN 1 — PHÂN VAI

| Vai | Người | Dự phòng | Trách nhiệm |
|---|---|---|---|
| **K1 Kỹ thuật chính** | Phúc | K2 | Người DUY NHẤT deploy production, giữ mật khẩu gốc, quyết chặn/cắt |
| **K2 Kỹ thuật phụ** | ___ | K1 | Deploy phụ, backup, hỗ trợ kiểm chứng |
| **D1 Dữ liệu & AI** | ___ | K1 | Data viết tay, ViHSD, Colab, MODEL_CARD |
| **H1 Hồ sơ & đối ngoại** | ___ | K1 | Hồ sơ 11 mục, hỏi BTC, liên hệ GVHD/BGH |
| **V1 Video & hình ảnh** | ___ | H1 | Video demo, ảnh prod, poster QR |
| **Q1 Kiểm thử chất lượng** | ___ | K2 | 10 bước kiểm chứng, đo 60s, báo cáo hằng ngày |

Đội 3 người: K1 + D1(kiếm H1) + Q1(kiếm V1/K2).

---

# PHẦN 2 — MỐC A: HẠ TẦNG LÊN MẠNG (6–8/10) · K1 + K2

## A1. Đưa code lên GitHub (K2) — LÀM ĐẦU TIÊN

- **Chuẩn bị:** máy K2 cài Git; repo local đã có lịch sử commit.
- **Thực hiện:**
  1. github.com → New repository → tên `steg-shield` → **Private** → Create (không tick README).
  2. Copy URL repo.
  3. Trong thư mục `steg-shield` chạy:
     ```bash
     git remote add origin <URL-REPO>
     git branch -M main
     git push -u origin main
     ```
  4. Settings → Collaborators → mời GitHub của cả nhóm.
- **Bằng chứng:** link repo vào nhóm; thành viên khác clone được.
- **Lỗi hay gặp:** push bị từ chối → chưa được mời collaborator.

## A2. Supabase — database (K1)

- **Chuẩn bị:** Gmail; file `backend/supabase_schema.sql`.
- **Thực hiện:**
  1. supabase.com → Sign in with Google.
  2. New project: Name `steg-shield`; DB password bấm Generate + LƯU Bitwarden; Region **Singapore**; Create (~2 phút).
  3. **SQL Editor** → New query → dán toàn bộ `supabase_schema.sql` → Run → `Success`.
  4. **Table Editor**: kiểm tra đủ 7 bảng `schools, users, reports, dispatches, notifications, audit_logs, feedback`.
  5. **Storage**: bucket `evidence-images` phải là **Private**.
  6. **Settings → API**: copy `Project URL` (→`SUPABASE_URL`) + key `service_role` (→`SUPABASE_KEY`) vào Bitwarden.
- **Bằng chứng:** ảnh 7 bảng + ảnh bucket private → Drive/A-hatang.
- **Lỗi hay gặp:** SQL báo bảng tồn tại → chạy lại OK (schema có `if not exists`).

## A3. Railway — backend (K1)

- **Chuẩn bị:** A1 xong; giá trị Supabase.
- **Thực hiện:**
  1. railway.app → Login with GitHub → hoàn tất xác minh tài khoản (có thể yêu cầu SĐT — làm ngay).
  2. New Project → **Deploy from GitHub repo** → chọn `steg-shield`.
  3. Service → Settings → **Root Directory** = `backend` → Save.
  4. Build đầu có thể FAIL vì thiếu biến — bình thường.
  5. Tab **Variables** thêm:

| Biến | Giá trị |
|---|---|
| `SECRET_KEY` | `python -c "import secrets; print(secrets.token_hex(32))"` |
| `ENCRYPTION_KEY` | `python -c "import base64, os; print(base64.b64encode(os.urandom(32)).decode())"` |
| `SUPABASE_URL` | A2 bước 6 |
| `SUPABASE_KEY` | A2 bước 6 (service_role) |
| `FRONTEND_URL` | tạm localhost, SỬA sau A5 |
| `SMTP_HOST/PORT/USER/PASSWORD/FROM` | điền sau A4 Brevo |

  6. Settings → Networking → **Generate Domain** → đây là `API_URL`.
  7. Mở `<API_URL>/` → JSON `"status": "healthy"`.
- **Bằng chứng:** ảnh JSON healthy + domain ghi bảng 0.2 → Drive/A-hatang.
- **Lỗi hay gặp:** domain 502 → xem Deployment → Logs; nếu log báo port: Dockerfile cố định 8000 — xóa biến `PORT` nếu có, hoặc nhờ K1 sửa CMD thành `--port ${PORT:-8000}` rồi push; build treo ở pip → Deploy → Restart.

## A4. Brevo (email) + Vercel (frontend) (K2)

**Brevo (15 phút):**
1. brevo.com → Sign up (Gmail) → **SMTP & API** → Create new SMTP key tên `steg-shield` → copy key.
2. Ghi: SMTP login = email Brevo; sender = email Brevo. Giới hạn miễn phí 300 thư/ngày.

**Vercel (15 phút):**
1. vercel.com → Continue with GitHub.
2. Add New → Project → Import `steg-shield` → Root Directory = `frontend`.
3. Environment Variables: `NEXT_PUBLIC_API_URL` = `API_URL` (không `/` cuối); `NEXT_PUBLIC_PILOT_SLUG` = `dvt-pilot`.
4. Deploy → mở domain → thấy trang trường THPT Dương Văn Thì.
5. **Quay lại Railway** sửa `FRONTEND_URL` = domain Vercel (https, không `/` cuối) → tự build lại. BẮT BUỘC nếu không CORS chặn mọi request.
- **Bằng chứng:** ảnh email test Brevo + ảnh trang chủ prod → Drive/A-hatang.
- **Lỗi hay gặp:** Portal "Không kết nối được máy chủ" → 90% sai `NEXT_PUBLIC_API_URL` → sửa env → **Deploy lại**.

## A5. Seed trường pilot (K1)

- **Chuẩn bị:** máy K1 Python 3.11+; tạo `backend/.env` 2 dòng `SUPABASE_URL=`, `SUPABASE_KEY=` (giá trị A2).
- **Thực hiện:**
  ```bash
  cd backend
  pip install -r requirements.txt
  python scripts/seed_pilot.py --slug dvt-pilot --secret-code "DVT-2026"
  ```
  (Mã bảo mật nhóm tự đặt: khó đoán, dễ đọc.)
  1. Script in 4 tài khoản + mật khẩu ngẫu nhiên — **CHỈ IN 1 LẦN** → copy ngay vào Bitwarden.
  2. Mở `<domain>/dashboard` → đăng nhập `principal@pilot.stegshield.vn` → vào được hàng đợi.
- **Bằng chứng:** ảnh dashboard đăng nhập thành công (CHE mật khẩu) → Drive/A-hatang.
- **Lỗi hay gặp:** "SUPABASE_URL chưa cấu hình" → `.env` sai chỗ (phải trong `backend/`); "Trường đã tồn tại" → chạy 2 lần → đổi slug hoặc xóa dòng trong Table Editor.

## A6. Chốt mốc (K1) — tối 8/10

Bảng 0.2 đầy đủ + tuyên bố "Mốc A hoàn tất".

---

# PHẦN 3 — MỐC B: DỮ LIỆU & MODEL (6–15/10, song song A) · D1

## B1. Viết data giọng Zalo (64 → 150+ dòng)

- **Chuẩn bị:** mở `data/manual_examples.csv` (64 dòng mẫu); đọc `data/README.md`.
- **Thực hiện:**
  1. Thêm dòng `"nội dung",<nhãn>` — có dấu phẩy trong câu thì bọc ngoặc kép.
  2. Mục tiêu: mỗi nhãn 0–4 **≥ 25 dòng** (tổng ≥ 150).
  3. Giọng viết: thường, viết tắt (ko/m/t/bn/lm), dấu !?, 5–30 từ — bắt chước 64 dòng cũ.
  4. Gợi ý theo nhãn: 0 = bài vở/cantin/bóng đá; 1 = cãi nhau nhỏ rồi làm hòa; 2 = xa lánh, group chặn, nói xấu sau lưng; 3 = dọa tống tiền/quay phim/bêu rếu, nhục mạ trước lớp; 4 = đánh đập có thương tích (chảy máu, bầm, dao, gậy).
  5. **Không dùng sự việc/tên học sinh thật** — chỉ tưởng tượng theo kiểu câu phổ biến.
  6. Kiểm tra:
     ```bash
     cd backend && python -c "import pandas as pd; df=pd.read_csv('../data/manual_examples.csv'); print(len(df)); print(df['label'].value_counts().sort_index())"
     ```
- **Bằng chứng:** CSV + phân bố nhãn → Drive/B-du-lieu.
- **Lỗi hay gặp:** Excel mất tiếng Việt → Save As **CSV UTF-8**.

## B2. Tải UIT-ViHSD

1. github.com/tarudesu/ViHSD (dataset UIT-ViHSD, LREC 2022) → tải `train.csv` (~31k dòng; nếu repo chỉ có link Drive/HF thì vào link đó tải).
2. Đặt tại `steg-shield/data/external/vihsd/train.csv`.
3. Kiểm chứng: `cd backend && python scripts/prepare_dataset.py` → phải có dòng `+ uit-vihsd: ...`.
- **Bằng chứng:** ảnh output → Drive/B-du-lieu.

## B3. Gộp dataset + upload Drive

1. `python scripts/prepare_dataset.py` (sau B1+B2).
2. Đạt: mỗi lớp ≥ 800 dòng. File: `data/training/combined_dataset.csv`.
3. Drive D1 → `MyDrive/steg-shield/` → upload file đó.
- **Bằng chứng:** ảnh phân bố lớp + file trên Drive.

## B4. Chạy Colab fine-tune PhoBERT

- **Chuẩn bị:** B3 xong; file `backend/notebooks/finetune_phobert_colab.ipynb`.
- **Thực hiện:**
  1. colab.research.google.com → File → **Upload notebook** → chọn file.
  2. **Runtime → Change runtime type → T4 GPU → Save** (bắt buộc).
  3. **Run all** → popup Drive → Allow; nếu chưa có dataset trên Drive, cell 2 hỏi upload.
  4. Đợi 30–60 phút; giữ tab mở. Bị ngắt → mở lại → T4 → chạy Cell 1→4→5, Trainer **tự tiếp tục checkpoint** từ Drive.
  5. Cell 6: bảng số liệu + confusion matrix; Cell 7: model lưu Drive `.../phobert-stegshield/final` + `metrics.json`.
  6. (Tùy chọn sau khi ổn) Cell 8: push model lên HuggingFace Hub **private** → K1 thêm biến `HF_MODEL_ID` + `HF_TOKEN` vào Railway để AI dùng model thật (lỗi → tự fallback rule-based, không sợ sập).
- **Bằng chứng:** `metrics.json` + `confusion_matrix.png` → Drive/B-du-lieu.
- **Lỗi hay gặp:** CUDA OOM → Restart runtime chạy lại; hết quota GPU → đổi Gmail nhóm / để mai (nhỏ, nhanh).

## B5. Điền MODEL_CARD + quyết định

1. `docs/MODEL_CARD.md` điền mọi `[ĐIỀN]`: macro-F1, accuracy, dataset, per-class.
2. **Đạt = macro-F1 ≥ 0.85.** Chưa đạt → vòng 2: viết thêm ~100 dòng manual → B3→B4 lại. Hạn vòng 2: **17/10**.
3. Ghi SỐ THẬT vào hồ sơ — trung thực hơn con số đẹp.
- **Bằng chứng:** MODEL_CARD đầy đủ → Drive/B-du-lieu.

---

# PHẦN 4 — MỐC C: KIỂM CHỨNG TRÊN PROD (9–18/10) · Q1 (+K2)

## C1. 10 bước kiểm chứng (mỗi bước: làm → chụp → ghi bảng)

| # | Bước | Cách làm | Đạt khi |
|---|---|---|---|
| 1 | Health | Mở `<API_URL>/` | JSON `healthy` |
| 2 | Login | `<domain>/dashboard` đăng nhập user seed | Vào được hàng đợi |
| 3 | Demo L4 | Portal → mã → nội dung "bị đánh, chảy máu" + ảnh → submit → đo giờ email BGH → dashboard decode → Phân tích AI = L4 | Email <60s, decode đúng, L4 |
| 4 | Zero-knowledge | Supabase → Table Editor `reports` + mở file bucket | Không cột plaintext; ảnh nhìn như bài tập |
| 5 | Phân quyền | Chưa login → dashboard | Bị đá về login (401); trường khác 403 |
| 6 | Nâng cấp AI | Nộp nội dung hiền (Cấp 1) → Phân tích AI với câu L3 | Băng đỏ "AI đã NÂNG CẤP" + BGH nhận thông báo |
| 7 | Panic | `Ctrl+Shift+X` / `F1` bất kỳ trang → lần nữa để thoát | Giao diện học tập; không tự tắt; xóa vết portal |
| 8 | Offline | Máy bay khi submit → bật lại mạng | "Đã lưu — chờ có mạng" → tự gửi |
| 9 | Chống spam | Submit 11 lần/phút | Lần 11 nhận 429 |
| 10 | Ảnh rác | Submit PNG thường qua API → decode | Báo "KHÔNG chứa dấu hiệu giấu tin SGSH", không crash |

- **Bằng chứng:** bảng kết quả + ảnh `C1-buoc<N>-<dat|loi>.png` → Drive/C-kiem-chung.
- Lỗi → tin nhắn "LỖI C1-buoc<N>" + ảnh + mô tả tái hiện được → K1 sửa → Q1 chạy lại.

## C2. Đo kịch bản vàng <60s ×3

1. Máy 1 portal, máy 2 (điện thoại) Gmail BGH + đồng hồ bấm giây.
2. Bấm giờ lúc bấm "Gửi an toàn" → dừng khi thư hiện (kiểm cả spam — nếu spam phải ghi chú).
3. Lặp 3 lần, nội dung khác nhau. Đạt: cả 3 <60s.
- **Bằng chứng:** bảng 3 số + 1 video ngắn 1 lần đo.

## C3. Giám sát hằng ngày (9/10 → 30/10)

Mỗi ngày: tin nhắn theo khuôn Phần 7.2 + test nhỏ: `/` healthy, submit thử, mail đến. (Supabase free cần hoạt động thường xuyên + phát hiện sự cố sớm.)

---

# PHẦN 5 — MỐC D: HỒ SƠ + VIDEO (15–23/10) · H1 + V1

## D1. Hỏi BTC điều khoản "chưa từng đạt giải" — LÀM NGAY

1. Kênh liên hệ chính thức: dataforlife.vn → liên hệ/fanpage.
2. Gửi mẫu:
   > "Em là thành viên đội tham gia Data for Life 2026. Đề nghị BTC làm rõ điều khoản 'dự án chưa từng đạt giải': dự án đã đạt giải 'Sáng kiến phòng chống bạo lực học đường' 2026 có được tham dự không ạ?"
3. Lưu ảnh hỏi–đáp → Drive. **Trả lời là "không" → báo nhóm NGAY.**

## D2. Hoàn thiện hồ sơ 11 mục

- **Chuẩn bị:** F1 + accuracy (B5); 3 số đo 60s (C2); ảnh prod đẹp (C1); link video (D3); tên-lớp-vai toàn đội.
- **Thực hiện:** mở `HO_SO_DFL2026_THUYET_MINH_DU_AN.md` (gốc BLHĐ):
  1. Mục 9: đủ thành viên theo thể lệ (3–10).
  2. Phụ lục D + mọi "số liệu minh họa" → số thật.
  3. Chèn ảnh prod (portal, dashboard, thống kê, panic).
  4. Rà: hết TODO/"điền"; số khớp MODEL_CARD; chính tả chuẩn.
- **Bằng chứng:** hồ sơ bản đầy đủ (PDF nếu yêu cầu) → Drive/D-ho-so-video.

## D3. Video demo <5 phút (shotlist 7 cảnh)

| Cảnh | Giờ | Nội dung | Thoại gợi ý |
|---|---|---|---|
| 1 | 0:00–0:25 | Slide vấn đề + logo | "Hàng nghìn học sinh im lặng chịu bạo lực vì sợ khi lên tiếng…" |
| 2 | 0:25–1:05 | Portal: nhập mã → điền L4 + ảnh → submit | "Nội dung MÃ HÓA ngay trên điện thoại học sinh" |
| 3 | 1:05–1:30 | Email BGH nhận (kèm đồng hồ) | "Trong 60 giây, BGH nhận cảnh báo" |
| 4 | 1:30–2:30 | Dashboard: login → decode → xem bằng chứng → Phân tích AI = L4 | "Giáo viên giải mã trên máy mình — server không bao giờ thấy" |
| 5 | 2:30–3:10 | Kịch bản AI nâng cấp Cấp1→3 | "AI phát hiện nghiêm trọng hơn → BGH được thông báo lại" |
| 6 | 3:10–3:40 | Thống kê + panic Ctrl+Shift+X | "Một phím tắt ẩn mọi dấu vết" |
| 7 | 3:40–4:20 | Slide kiến trúc ZK + F1 + kết | "Hạ tầng miễn phí — sẵn sàng nhân rộng" |

- **Thực hiện:** OBS Studio hoặc Win+G; zoom trình duyệt 110–125% cho nét; quay từng cảnh → dựng CapCut + phụ đề; xuất MP4 1080p; xem lại trọn 1 lần.
- **CẢNH BÁO:** không để lộ mã bảo mật/mật khẩu thật khi quay.
- **Bằng chứng:** mp4 → Drive/D-ho-so-video.

## D4. Poster QR

1. Link QR: `<domain>/secure-portal?school=dvt-pilot` — test bằng điện thoại TRƯỚC khi in.
2. Tạo QR: `pip install qrcode` → `python -c "import qrcode; qrcode.make('LINK').save('qr.png')"`.
3. Nội dung: "Kênh lắng nghe ẩn danh — THPT Dương Văn Dì" + QR ≥5cm + "Quét mã → nhập mã bảo mật trường → kể chuyện bạn gặp. Mã hóa, không ai biết bạn là ai." + "Khẩn cấp: gọi 113/báo phụ huynh ngay."
4. Xuất A4 PDF 300dpi.
- **Lỗi hay gặp:** QR không quét → kiểm https + slug; in mờ → in từ PDF gốc.

## D5. NỘP HỒ SƠ — deadline nội bộ 23/10

Checklist bấm nộp: [ ] đủ thành viên · [ ] số liệu thật · [ ] video mở được · [ ] chính tả chuẩn · [ ] đúng định dạng thể lệ · [ ] đã lưu bản về máy → nộp → chụp xác nhận → báo nhóm.

---

# PHẦN 6 — MỐC E: HOÀN THIỆN (26–30/10) · cả nhóm

## E1. Backup tổng (K2)

| Thứ | Cách | Nơi |
|---|---|---|
| Code | `git push` + `git tag v0.2-mvp && git push origin v0.2-mvp` | GitHub |
| Database | Table Editor → từng bảng → Export CSV | Drive/E/db |
| Model PhoBERT | Drive D1 → tải `.../final` zip về máy K2 | máy K2 + Drive |
| Biến env | Xuất TÊN biến (không giá trị) | Drive/E |

## E2. Kiểm tra bảo mật cuối (K1)

1. Đối chiếu mục 7 `docs/SECURITY_MODEL.md`.
2. `git grep -iE "(password|secret|token)\s*=\s*['\"][^'\"]{8,}"` — không có giá trị thật.
3. Dashboard chưa login → về login; API `/api/v1/reports` không token → 401.
4. Đổi mật khẩu seed nếu từng nhập máy dùng chung.
- **Bằng chứng:** checklist kết quả → Drive/E.

## E3. Video chốt + slide demo (V1)

Chỉnh số liệu đo thật (C2) vào video; slide 5–7 trang dùng lại shotlist.

## E4. Chuẩn bị họp BGH (H1)

1. In `docs/ONBOARDING_BGH.md` — 1 bản/người BGH.
2. In poster QR 3–5 bản.
3. Qua cô GVHD để được giới thiệu với BGH (sau 25/10).
4. Demo 5 phút: portal trên điện thoại + dashboard máy tính (đăng nhập sẵn, không gõ mật khẩu live).

## E5. Demo nội bộ + ghi góp ý (cả nhóm)

Cho người ngoài nhóm dùng thử → ghi mọi góp ý vào `GOPY-DEMO.md` → sửa cái nhanh trước 30/10, còn lại ghi lộ trình sau thi.

---

# PHẦN 7 — QUY TRÌNH PHỐI HỢP

## 7.1 Họp 10 phút — 20h00 mỗi tối (Zalo gọi)
Mỗi người đúng 3 câu: hôm qua xong gì (bằng chứng?) / hôm nay làm gì / chặn gì?
K1 ghi 3 dòng tóm tắt: ai làm gì / chặn gì / quyết định gì.

## 7.2 Khuôn tin nhắn báo cáo

```
[06/10] [K2] — A1
Xong: push GitHub, repo private, mời 5 người
Bằng chứng: github.com/... (link)
Chặn: không
```

## 7.3 Định nghĩa "XONG"
Tiêu chí đạt + bằng chứng trong Drive đúng mốc + tin nhắn bàn giao. "Chạy trên máy mình" CHƯA là xong.

## 7.4 Quy tắc an toàn
- Mật khẩu/mã/key: CHỈ Bitwarden. Zalo chỉ nhắn "đã lưu Bitwarden mục X".
- K1 là người duy nhất đụng production.
- Không sửa tay dữ liệu trong Supabase Table Editor trừ khi K1 chỉ định (sai 1 ô = hỏng luồng giải mã).

## 7.5 Khi bị chặn
Kẹt >4 giờ → tin nhắn "CHẶN" + ảnh lỗi + đã thử gì → K1 quyết trong buổi tối: sửa/đổi người/đổi cách/cắt. Không ôm chặn quá 1 ngày.

---

# PHẦN 8 — RỦI RO & PHƯƠNG ÁN

| Rủi ro | Dấu hiệu | Phương án |
|---|---|---|
| Kẹt đăng ký Railway/Vercel (xác minh thẻ/SĐT) | 6/10 kẹt | Nhờ GVHD dùng tài khoản trường; hoặc Render/Fly.io (cùng Dockerfile) |
| Brevo gửi vào spam / bị chặn | mail không đến | Đổi Gmail app-password (`SMTP_HOST=smtp.gmail.com`); in-app notification vẫn hoạt động không cần email |
| F1 < 0.85 sau vòng 2 (17/10) | metrics.json | Ghi số thật + phương hướng cải thiện; điểm mạnh của bài là zero-knowledge + hệ thống hoàn chỉnh |
| Colab hết quota GPU | "GPU unavailable" | Đổi Gmail thành viên; hoặc 2 epoch (đủ demo, ghi chú MODEL_CARD) |
| Stego lỗi trên prod | decode thất bại | Chạy `/dev/stego-test` trên prod để khoanh vùng; phương án cuối: kèm script Python stego như hồ sơ |
| Thành viên bận đột xuất | trống vai | Người dự phòng Phần 1 vào ngay (đã lưu sẵn mật khẩu mục đó trong Bitwarden từ trước) |
| Sát giờ hồ sơ | >22/10 chưa xong D2 | Tuyệt đối ưu tiên D2+D5; cắt E3 (dùng video D3) |

---

# PHỤ LỤC A — KIẾN TRÚC (3 phút hiểu)

```
[HỌC SINH]                      [SERVER]                     [GIÁO VIÊN]
portal → nhập mã bảo mật        chỉ nhận:                    dashboard → đăng nhập JWT
→ AES-256-GCM mã hóa TRÊN MÁY   • ảnh PNG stego (như bài tập)→ tải ảnh (signed URL 10 phút)
→ giấu vào ảnh LSB              • SHA-256 ảnh                 → GIẢI MÃ ngay trên máy (mã trường)
→ submit ẩn danh                • metadata (cấp sơ bộ)       → Phân tích AI tinh chỉnh cấp
                                KHÔNG CÓ PLAINTEXT NÀO       → cấp 3/4: email BGH <60s
```

- 4 cấp độ: 1 xanh (GVCN) → 2 vàng (tổ tư vấn) → 3 cam (GVCN+BGH, email) → 4 đỏ (BGH+admin, email, khẩn).
- AI 2 tầng: pre-triage trên máy học sinh (điều phối nhanh) + PhoBERT trên dashboard (chỉ NÂNG cấp, không hạ).
- An toàn: mã bảo mật → PBKDF2 150k vòng → khóa AES; server chỉ giữ bcrypt của SHA-256(key) — không ai đọc lại được mã.
- Panic mode: Ctrl+Shift+X/F1 mọi trang — ẩn tức thì, xóa vết, không tự tắt.

# PHỤ LỤC B — LỆNH SẴN DÙNG

```bash
# Sinh khóa
python -c "import secrets; print(secrets.token_hex(32))"                       # SECRET_KEY
python -c "import base64, os; print(base64.b64encode(os.urandom(32)).decode())" # ENCRYPTION_KEY

# Seed trường (máy K1, sau khi tạo backend/.env)
cd backend && pip install -r requirements.txt
python scripts/seed_pilot.py --slug dvt-pilot --secret-code "DVT-2026"

# Dataset
cd backend
python generate_training_data.py          # synthetic
python scripts/prepare_dataset.py         # gộp + split → data/training/

# Kiểm tra data viết tay
python -c "import pandas as pd; df=pd.read_csv('../data/manual_examples.csv'); print(len(df)); print(df['label'].value_counts().sort_index())"

# Test toàn bộ
cd backend && python -m pytest -q          # 33 test
cd frontend && npx vitest run              # 27 test

# QR poster
pip install qrcode
python -c "import qrcode; qrcode.make('https://<domain>/secure-portal?school=dvt-pilot').save('qr.png')"

# Quét secret trong repo
git grep -iE "(password|secret|token)\s*=\s*['\"][^'\"]{8,}"
```

# PHỤ LỤC C — VIỆC ĐÃ XONG (đừng làm lại)

Backend: ZK submit (PNG magic + SHA-256 + challenge bcrypt), JWT auth 24h, 7 bảng
Supabase + bucket riêng tư + signed URL, dispatcher 4 cấp + email BackgroundTask,
stats, feedback, rate limit, HF Inference API fallback rule-based, audit log mọi
hành động. Frontend: portal (SecretGate → mã hóa → LSB → submit, offline queue),
dashboard (login, hàng đợi, decode client-side + integrity, Phân tích AI, chấm AI,
workflow, thông báo, thống kê), panic mode toàn cục, embed.js, noindex toàn site.
Dataset/notebook: prepare_dataset.py, Colab 8 cell checkpoint Drive, MODEL_CARD.
Tài liệu: DEPLOYMENT, ONBOARDING_BGH, SECURITY_MODEL. Tests: 33 pytest + 27 vitest.

Ý tưởng tính năng mới → ghi `LOTRINH-SAUTHI.md`, KHÔNG làm trước 25/10.
