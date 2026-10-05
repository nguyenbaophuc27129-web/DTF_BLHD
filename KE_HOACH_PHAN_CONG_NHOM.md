# STEG-SHIELD — Kế hoạch phân công nhóm hoàn thiện MVP (6/10 → 30/10/2026)

> Trạng thái code: **đã xong toàn bộ phần lập trình** (zero-knowledge, dashboard, AI,
> rate limit, offline queue, feedback, tài liệu, 33 pytest + 27 vitest xanh).
> Phần còn lại là: **triển khai hạ tầng, dữ liệu + train model, hồ sơ thi, video, kiểm chứng**.
> Deadline cứng: **25/10 nộp hồ sơ Vòng 2** (đóng băng MVP) · 30/10 hoàn thiện.

---

## 1. Phân vai (điền tên vào chỗ trống)

| Vai | Người | Trách nhiệm chính |
|---|---|---|
| **K1 — Kỹ thuật chính** | Phúc | Deploy, review mọi thay đổi, xử lý lỗi chặn, quyết định cắt/bỏ việc |
| **K2 — Kỹ thuật phụ** | ______ | Hỗ trợ deploy, chạy kiểm chứng, backup |
| **D1 — Dữ liệu & AI** | ______ | Viết data viết tay, tải ViHSD, chạy Colab, điền MODEL_CARD |
| **H1 — Hồ sơ & đối ngoại** | ______ | Hồ sơ thuyết minh 11 mục, liên hệ GVHD/BGH, hỏi BTC |
| **V1 — Video & hình ảnh** | ______ | Quay + dựng video demo, chụp ảnh prod, poster QR |
| **Q1 — Kiểm thử chất lượng** | ______ | Chạy 10 bước kiểm chứng trên prod, báo cáo test hằng ngày |

Đội ít người thì 1 người kiêm 2 vai (ưu tiên giữ riêng K1 và H1).

---

## 2. Bảng công việc theo mốc

### Mốc A — Hạ tầng lên mạng (6/10 → 8/10) · K1 + K2

| # | Việc | Người | Tiêu chí đạt |
|---|---|---|---|
| A1 | Đăng ký Supabase (region Singapore) + chạy `backend/supabase_schema.sql` | K1 | Thấy 7 bảng + bucket `evidence-images` |
| A2 | Đăng ký Railway + deploy backend + env theo `DEPLOYMENT.md` bước 2 | K1 | `GET /` trả `healthy` |
| A3 | Đăng ký Brevo + cấu hình SMTP | K2 | Gửi được 1 mail test |
| A4 | Đăng ký Vercel + deploy frontend | K2 | Portal + dashboard mở được trên domain prod |
| A5 | `python scripts/seed_pilot.py --slug dvt-pilot --secret-code "..."` | K1 | Đăng nhập được dashboard bằng user seed |
| A6 | **Push code lên GitHub + tạo repo backup cho toàn nhóm** | K2 | Repo private, cả nhóm được mời |

Chặn: A5 dùng `SECRET_KEY`/mật khẩu in ra 1 lần — lưu trình quản lý mật khẩu, KHÔNG gửi Zalo nguyên văn.

### Mốc B — Dữ liệu & model (6/10 → 15/10, song song mốc A) · D1

| # | Việc | Hạn | Tiêu chí đạt |
|---|---|---|---|
| B1 | Viết thêm `data/manual_examples.csv` từ 64 → **150+ dòng** giọng Zalo học đường (mỗi lớp ≥25) | 10/10 | Đủ số lượng, đọc lên nghe "như học sinh thật" |
| B2 | Tải UIT-ViHSD `train.csv` về `data/external/vihsd/` (link trong `docs/MODEL_CARD.md`) | 10/10 | `prepare_dataset.py` nhận nguồn ViHSD |
| B3 | Chạy `prepare_dataset.py` → upload `combined_dataset.csv` lên Drive | 12/10 | Mỗi lớp ≥800 dòng |
| B4 | Chạy `backend/notebooks/finetune_phobert_colab.ipynb` trên Colab T4 | 15/10 | Model lưu Drive + `metrics.json` |
| B5 | Điền số liệu thật vào `docs/MODEL_CARD.md` (macro-F1, confusion matrix) | 15/10 | **Macro-F1 ≥ 0.85**; dưới mốc → báo K1 xem lại data |

Dự phòng B5: nếu F1 thấp → tăng manual examples lên 250 dòng, chạy lại (vòng 2 hết 17/10).

### Mốc C — Kiểm chứng prod (9/10 → 18/10) · Q1 + K2

| # | Việc | Hạn | Tiêu chí đạt |
|---|---|---|---|
| C1 | Chạy **10 bước kiểm chứng** cuối file `DEPLOYMENT.md` | 12/10 (lần 1) | Bảng kết quả 10/10 đạt, ghi lại ảnh chụp |
| C2 | Danh sách lỗi phát hiện → chuyển K1 sửa | liên tục | Mỗi lỗi 1 issue ghi trong Zalo nhóm |
| C3 | Đo thời gian **submit → email BGH** (kịch bản L4) ×3 lần | 15/10 | < 60 giây cả 3 lần, ghi số liệu thật |
| C4 | Báo cáo test ngắn hằng ngày (Supabase free tier cần hoạt động) | từ 9/10 | 1 tin nhắn mẫu mỗi ngày vào nhóm |

### Mốc D — Hồ sơ + video (15/10 → 23/10) · H1 + V1

| # | Việc | Hạn | Tiêu chí đạt |
|---|---|---|---|
| D1 | Hỏi BTC điều khoản "chưa từng đạt giải" — **làm ngay tuần này** | 10/10 | Có câu trả lời bằng văn bản/tin nhắn |
| D2 | Cập nhật hồ sơ 11 mục: điền tên thành viên (Mục 9), số liệu thật (Phụ lục D): F1, thời gian dispatch, ảnh prod | 18/10 | Hỗ sơ đọc mượt, không còn chỗ trống |
| D3 | Quay video demo < 5 phút theo kịch bản: portal → mã → nộp L4 → email <60s → dashboard decode → AI nâng cấp → panic mode | 20/10 | File mp4, có phụ đề chữ trong video |
| D4 | Poster QR: QR → link `/secure-portal?school=dvt-pilot` + 3 dòng hướng dẫn | 20/10 | Scan bằng điện thoại vào thẳng cổng mã |
| D5 | Rà hồ sơ lần cuối + **NỘP trước 25/10** (đừng để nước tới chân) | 23/10 | Đã nộp, chụp màn hình xác nhận |

### Mốc E — Hoàn thiện + bàn giao trường (26/10 → 30/10) · cả nhóm

| # | Việc | Người | Tiêu chí đạt |
|---|---|---|---|
| E1 | Backup tổng: git push, dump Supabase, checkpoint Colab về máy | K2 | Chạy lại được từ backup |
| E2 | Kiểm tra bảo mật cuối theo mục 7 `docs/SECURITY_MODEL.md` + quét secret trong repo | K1 | Sạch |
| E3 | Video chốt (chỉnh theo số liệu thật) + bộ slide demo 5 phút | V1 | < 5 phút, đủ kịch bản |
| E4 | In poster QR + tài liệu `docs/ONBOARDING_BGH.md` chuẩn bị họp BGH Dương Văn Dì | H1 | BGH đọc 1 trang hiểu ngay |
| E5 | Demo nội bộ cho cô GVHD + góp ý | cả nhóm | Ghi nhận góp ý, sửa nếu nhanh được |

---

## 3. Cách phối hợp

- **Họp 10 phút mỗi tối 20h00** (Zalo gọi): mỗi người trả lời 3 câu — hôm qua xong gì / hôm nay làm gì / có gì chặn.
- **Định nghĩa "xong"**: tiêu chí đạt trong bảng đã thỏa + bằng chứng (ảnh chụp/số liệu) đã gửi nhóm. Không tính "chạy được trên máy mình" là xong.
- **Việc chặn > 4 giờ** phải báo K1 ngay, không tự mò thêm — K1 quyết định đổi việc hoặc cắt.
- **Quy tắc an toàn**: mật khẩu/mã bảo mật KHÔNG BAO GIỜ gửi Zalo — chia sẻ qua trình quản lý mật khẩu hoặc trao trực tiếp.
- K1 là người duy nhất merge/deploy production; người khác đề xuất bằng message + ảnh chụp.

## 4. Rủi ro & phướng án

| Rủi ro | Xử lý |
|---|---|
| A1–A5 kẹt quyền xác minh tài khoản Google | Làm ngay 6/10; kẹt > 1 ngày → nhờ GVHD hỗ trợ xác minh |
| F1 macro < 0.85 | Vòng 2: thêm manual examples (d1 tăng ca); nếu vẫn thấp → ghi đúng số thật vào hồ sơ + nói rõ phương hướng cải thiện (BTC đánh giá trung thực cao hơn con số đẹp) |
| Colab ngắt giữa chừng | Notebook đã checkpoint Drive mỗi epoch — chạy lại là resume |
| Railway/Vercel free tier trừ phí | Giữ phương án Render/Fly (cùng Dockerfile) |
| Thành viên bận học đột xuất | Mỗi vai có người dự phòng biết mật khẩu tương ứng (trừ K1) |
| Nộp hồ sơ sát giờ | Hard deadline nội bộ: **23/10** |

## 5. Việc ĐÃ XONG — nhóm đừng làm lại

Code backend/frontend/tests, panic mode, offline queue, rate limit, thống kê,
feedback loop, notebook Colab, DEPLOYMENT/ONBOARDING/SECURITY docs đã xong và
commit đủ. Nhóm chỉ **chạy theo mốc A→E**, không viết lại tính năng mới trước
25/10 (mọi ý tưởng mới ghi lại làm lộ trình sau thi).
