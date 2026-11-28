# 00 — KẾ HOẠCH GIANH GIẢI: TOP 30 → TRIỂN LÃM TECHFEST → TOP 10 → VTV

> **Thực trạng (thông báo BTC):** TOP 30 tham gia **Triển lãm tại Phố đi bộ Hồ Gươm (TECHFEST,
> Bộ KH&CN chủ trì), đầu tháng 12/2026**. BGK đi TỪNG GIAN HÀNG, nghe giới thiệu + trải nghiệm +
> chấm trực tiếp → chọn **TOP 10** → Vòng Chung kết ghi hình tại VTV.
> **Đối thủ:** doanh nghiệp, startup có doanh thu, đơn vị công an chuyên nghiệp — ta là 3 học sinh,
> ngân sách hầu như bằng 0.
> **Mục tiêu người dùng (chốt 29/11):** CÓ GIẢI — ưu tiên bảo đảm 1 giải phụ; Ba (50 triệu) là
> kỳ tích; Nhất không phải mục tiêu thực dụng.

---

## 1. CHẨN ĐOÁN: TA ĐÁNH GÌ, HỌ ĐÁNH GÌ?

| | Đối thủ (doanh nghiệp/startup) | STEG-SHIELD |
|---|---|---|
| Tiền | Có nguồn thu chi, nhân sự | ~0đ — nhưng chi phí vận hành 0đ/năm lại là ĐIỂM |
| Số liệu | Sạch, bài bản | Đã kiểm định chéo, trung thực 100% (F1 0.7453, 3 run, khai báo điểm yếu lớp 2) |
| Điểm khác biệt | Phần lớn là dashboard/AI thu thập dữ liệu | **Kiến trúc ZK ngụy trang "trust by computation"** — hầu như không đội nào có |
| Án pháp | Khách hàng thật | Thí điểm tại chính trường mình — án pháp thật, khảo sát thật |
| Câu chuyện | Doanh nghiệp kể chuyện thị trường | 3 HS lớp 12 kể chuyện chính mình — giành giải này còn là quỹ học bổng cho HS khó khăn |

**Kết luận chiến lược:** KHÔNG đấu với họ bằng quy mô. Đấu bằng:
1. **Điểm khác biệt công nghệ** (giấu tin ZK client-side — "Trust by Computation, not by Storage",
   đúng khẩu điệu mà đội vô giải năm ngoái AMMEKYC dùng để ăn điểm).
2. **Dữ liệu thật + trung thực** (Data for Life là cuộc thi về DỮ LIỆU → data story ≥ 1/3 thời lượng).
3. **Án pháp trường thật + khảo sát số** (điều doanh nghiệp mới thành lập thường không có).
4. **Chi phí 0đ/năm** (khả thi nhân rộng 10.000 trường — tin mà Sở GD&ĐT thích nghe).

## 2. BỐN CỬA GIẢI PHỤ = BỐN CÁNH CỬA VÀO GIẢI (chiến lược thực dụng)

Cơ cấu giải có **4 giải phụ** — mỗi giải phụ là một cánh cửa thực tế hơn nhiều so với đua Nhất/Nhì:

| Giải phụ | Điều BGK muốn thấy | Minh chứng TA CÓ SẴN / phải làm | Trạng thái |
|---|---|---|---|
| **Sáng tạo nhất** | Ý tưởng không đội nào có | Giấu tin LSB + cổng ngụy trang trong cổng học tập + panic 3 ngón + thang độ lộ 0–3 — dựng demo A/B 90s làm khoảnh khắc chốt | ✅ có sẵn |
| **Công nghệ ấn tượng** | Số đo cứng, không quảng cáo | PBKDF2 150k, AES-256-GCM, payload KB, ms — bảng số đo `tools/bench_zk.py`; 59/59 + 40/40 + 2 chuỗi kiểm định ZK 10/10, 11/11 | ⏳ chạy bench |
| **Tác động xã hội** | Tác động thật, không ý tưởng | Pilot toàn trường + khảo sát ≥300 phiếu + câu chuyện học bổng + UNICEF 75% không biết hotline | ⏳ chèn số khảo sát |
| **Cộng đồng bình chọn** | Số phiếu + sức hút gian hàng | QR trải nghiệm tại gian hàng (khách tự mở cổng ẩn, tự gửi, tự giải mã) + kêu gọi bình chọn qua cộng đồng trường (GVCN, phụ huynh, CLB STEM) | ⏳ dựng booth flow |

→ Mọi công việc dưới đây phải gắn với ít nhất 1 cửa. Việc không phục vụ cửa nào → BỎ.

## 3. NGÂN SÁCH — quyết định "local hay cloud": HYBRID 0Đ

**Chốt 29/11:** KHÔNG mua gì thêm ngoài in ấn. Lý do chi tiết:

| Thành phần | Phương án | Chi phí |
|---|---|---|
| Demo chính tại gian hàng | **Offline kit trên laptop**: backend + frontend chạy local (SQLite đã seed sẵn ~120 tài khoản), laptop phát hotspot riêng cho 2 điện thoại demo — không phụ thuộc wifi TECHFEST | 0đ |
| Kể chuyện cloud + QR cho khách | Free tier hiện có (Railway/Vercel/Supabase/Brevo) — QR trỏ về cổng demo; nếu cloud chết thì QR trỏ về laptop cùng hotspot | 0đ |
| SMS cảnh báo <60s | **eSMS `SMS_SANDBOX=1`** (đã code sẵn, không tốn phí) + video quay sẵn 1 lần SMS thật làm bằng chứng | 0đ (tùy chọn nạp 100–300k nếu muốn ting thật tại gian hàng — quyết định sau lần tổng duyệt đầu) |
| Email Brevo | Free 300 email/ngày — đủ demo | 0đ |
| Poster A0 in màu + tờ rơi A4 | In tại cửa hàng in địa phương (mang file HTML/PDF in sẵn trong `poster/`) | ~250–400k (cả nhóm chia) |
| Domain | KHÔNG mua — `vercel.app`/`railway.app` đủ dùng cho thi; domain chỉ mua khi có trường thật ký duyệt | 0đ |

## 4. DANH SÁCH VIỆC P0/P1/P2 (cập nhật 29/11)

### P0 — không có thì mất điểm / demo vỡ (người phụ trách: Phúc K1, trừ ghi chú)
1. [ ] Chạy `tools/bench_zk.py` → điền số vào `02_SO_CHUAN_DUY_NHAT.md` (payload KB, PBKDF2 ms, AES ms, LSB ms).
2. [ ] HF_MODEL_ID + HF_TOKEN cắm vào backend local (điều kiện: demo phân loại chạy thật, không phải rule-based) — hoặc chấp nhận rule-based cho demo offline + video Colab làm bằng chứng AI.
3. [ ] Tổng duyệt demo offline kit: laptop + hotspot + 2 điện thoại + form Google mẫu + tài khoản demo (`steg-shield/TAI_KHOAN_DEMO.md`). Đếm giây từng bước.
4. [ ] In poster A0 + tờ rơi A4 (file `poster/`).
5. [ ] **KHẢO SÁT NGÀY 29/11** — 2 bộ câu hỏi điền sẵn: `khao-sat/BO_CAU_HOI_HS_GOOGLE_FORM.md` (10 câu, lõi Delta A/B) + `khao-sat/BO_CAU_HOI_GV_GOOGLE_FORM.md` (10 câu nghiệp vụ GV). Xuất CSV → `python khao-sat/tong_hop_khao_sat.py file.csv` → chèn số Delta + n vào 01 + poster + pitch. (TD2 SUS để sau khi có nhóm thử nghiệm.)
6. [ ] Kappa 200 câu (K1+K2, ~2h) — số ≥0.7 lên poster trang AI.
7. [ ] Video demo 2,5 phút quay xong (kịch bản `video/`) — dùng làm dự phòng nếu demo live lỗi + làm vòng lặp tại gian hàng.

### P1 — tăng điểm đáng kể
8. [ ] Dọn không gian demo: bỏ hint demo, chuẩn bị dữ liệu demo đẹp (báo cáo mẫu đủ 5 cấp độ).
9. [ ] Bộ slide dự phòng 8 trang (nếu BGK muốn xem tiếp sau pitch 5 phút).
10. [ ] Bản tóm tắt 1 trang tiếng Anh (khách quốc tế tại TECHFEST) — từ `CHUAN_DAU_RA` phần Executive Summary.
11. [ ] Ghi hình "quy trình tổng duyệt" + đánh giá SLA pilot làm clip tác động xã hội.

### P2 — chỉ làm nếu xong sớm
12. [ ] Push model lên HF private + Railway (mở rộng câu chuyện "đã sẵn sàng production").
13. [ ] OTP 2FA, Shamir 2-trong-3 (chỉ nhắc trong Q&A khi bị hỏi lộ trình — KHÔNG demo).

## 5. TIMELINE (điều chỉnh theo ngày triển lãm chính thức của BTC — theo dõi email + Discord)

| Ngày | Việc | Cửa giải phục vụ |
|---|---|---|
| 29/11 (hôm nay) | Repo DFL_TOP30 + bộ tài liệu này + bench + sửa số sai | tất cả |
| 30/11 | Khoá khảo sát toàn trường; quay clip demo; bench + kappa | XH + Công nghệ |
| 01/12 | Tổng hợp khảo sát → chèn số; sửa poster + pitch lần cuối; in poster + tờ rơi | tất cả |
| 02/12 | Tổng duyệt demo offline kit ×2 (có 1 người đóng vai BGK khó tính, hỏi theo ngân hàng Q&A) | tất cả |
| 03/12 | Đóng gói hành trang: laptop sạc đầy, 2 điện thoại, cáp sạc, pin dự phòng, poster, tờ rơi, 30 bản in tài liệu, đồng hồ bấm giây | — |
| Ngày triển lãm | Bố trí gian hàng theo playbook `slide/KICHBAN_BOOTH_VA_QA.md` mục 4 | — |

## 6. PHÂN CÔNG 3 NGƯỜI (giữ nguyên triết lý: AI hướng dẫn, nhóm tự làm)

| Người | Mảng | Việc đến triển lãm |
|---|---|---|
| **Phúc (K1)** | Code + demo | P0.2, P0.3, P0.7, P1.8; đứng gian hàng chính làm demo |
| **Bạn 2 (D1)** | AI + data | P0.6 kappa, hỗ trợ trả lời câu hỏi AI/data (bảng F1, ma trận nhầm, 3 run) |
| **Bạn 3 (K2)** | Data + khảo sát | P0.5 khảo sát toàn trường + tổng hợp số; trả lời câu hỏi data story |

## 7. RỦI RO + PHƯƠNG ÁN B

| Rủi ro | Phương án B |
|---|---|
| Wifi TECHFEST chết/chậm | Offline kit + hotspot laptop (không cần internet nào) |
| PhoBERT API lỗi lúc demo | Dual-engine: rule-based từ khóa chạy tức thì (đã có sẵn khi `HF_MODEL_ID` rỗng) + video Colab làm bằng chứng |
| Điện thoại chết máy | Dự phòng demo trên chính laptop (cổng HS + dashboard) — tập luôn kịch bản này |
| BGK hỏi số không có | Quy tắc 3 câu trong `02_SO_CHUAN_DUY_NHAT.md` mục 3 |
| BGK ghép nhầm thành hệ thống giám sát | Mở đầu pitch bằng THỎA THUẬN MÔ HÌNH: "KHÔNG giám sát — TIẾP NHẬN tự nguyện" (bài học buổi mentoring 23/10) |
| Mất/thất lạc đồ | Danh sách đóng gói mục 5; bản sao hồ sơ trên GitHub + Google Drive |
