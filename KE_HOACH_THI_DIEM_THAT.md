# STEG-SHIELD — KẾ HOẠCH TRIỂN KHAI & THÍ ĐIỂM THẬT TẠI TRƯỜNG

> **File này trả lời 1 câu hỏi:** từ 30/11/2026 đến giữa tháng 1/2027, làm thế nào
> để STEG-SHIELD chạy THẬT tại THPT Dương Văn Thì — học sinh nộp báo cáo thật,
> giáo viên xử lý thật, có số liệu đánh giá để quyết định mở rộng hay dừng.
>
> Phần kỹ thuật deploy lên internet (6–30/10) đã chi tiết trong
> `TONG_HOP_TRIEN_KHAI_STEG_SHIELD.md` — file này KHÔNG lặp lại, chỉ trích dẫn.
> Tài liệu kèm theo khi họp trường: `docs/ONBOARDING_BGH.md`, `docs/SECURITY_MODEL.md`.
>
> **Vì sao tháng 11 không thí điểm:** tháng 11/2026 trọn cho cuộc thi (nộp hồ
> sơ Vòng 2 trước 25/10 → kết quả → Vòng 3 triển lãm giữa 11/2026). Thí điểm
> thật bắt đầu khi các mốc thi đã xong; dữ liệu pilot 12/2026–1/2027 là bằng
> chứng mạnh nhất cho Chung kết VTV và cho báo cáo với nhà trường.

---

## MỤC LỤC

- Tóm tắt 1 trang (in ra đưa BGH)
- GĐ0 — Kết quả bàn giao từ mốc kỹ thuật + tháng 11 làm gì (trước 30/11)
- GĐ1 — Phê duyệt của trường (30/11 – 4/12)
- GĐ2 — Chuẩn bị vận hành: user thật + tập huấn (7 – 11/12)
- GĐ3 — Ra mắt với học sinh khối 10 (thứ Hai 14/12)
- GĐ4 — Vận hành thí điểm (14/12 → 8/1/2027)
- GĐ5 — Đánh giá + quyết định mở rộng (11 – 15/1/2027)
- Cơ sở pháp lý & giới hạn đạo đức
- Bảng rủi ro thí điểm thật + kế hoạch rút lui an toàn
- Phụ lục A — Kế hoạch trình BGH (1 trang)
- Phụ lục B — Agenda tập huấn GVCN + Tổ tư vấn (45 phút)
- Phụ lục C — Kịch bản 5 phút sinh hoạt lớp ra mắt
- Phụ lục D — Mẫu thông báo gửi phụ huynh
- Phụ lục E — Bộ câu hỏi khảo sát cuối pilot
- Phụ lục F — Checklist vận hành hằng ngày / hằng tuần

---

# TÓM TẮT 1 TRANG (in ra, đưa BGH khi họp 2–3/12)

| Hạng mục | Nội dung |
|---|---|
| **Phạm vi** | Khối 10 THPT Dương Văn Thì (~400–500 học sinh, báo cáo ẩn danh, tự nguyện) |
| **Thời gian** | Ra mắt thứ Hai 14/12/2026 → thứ Sáu 8/1/2027 (4 tuần dương lịch — giữa đó trùng ôn thi cuối học kỳ I nên kỳ vọng thực tế ~3 tuần hiệu quả); đánh giá 11–15/1/2027 |
| **Đầu vào** | Hệ thống đã chạy trên internet (Railway + Vercel + Supabase) từ 30/10, đã test 10 bước và chạy ổn định suốt tháng 11 |
| **Nhà trường cần cấp** | Phê duyệt; danh sách GVCN khối 10; 1 buổi sinh hoạt lớp 5 phút/lớp; 2 giờ họp TTV hàng tuần. Không cần phòng máy hay cài đặt gì |
| **Nhóm dự án cần cấp** | Hạ tầng (miễn phí), tài liệu in, hỗ trợ kỹ thuật trực, khảo sát + báo cáo |
| **Bảo mật** | Nội dung báo cáo mã hóa ngay trên máy học sinh; server không đọc được; chỉ người nắm **Mã bảo mật trường** giải mã được (chi tiết: `docs/SECURITY_MODEL.md`) |
| **Khẩn cấp** | Cấp 4 (bạo lực vật lý) → BGH nhận email ngay → quy trình NĐ 80/2017; nguy cơ tính mạng → gọi 113 / Tổng đài bảo vệ trẻ em 111 |
| **Chi phí** | 0 đồng trong thí điểm (Supabase/Railway/Vercel/Brevo free tier) |
| **Kết quả mong đợi** | ≥ 15 báo cáo hợp lệ; ≥ 90% xử lý đúng SLA; 0 sự cố rò rỉ; báo cáo đánh giá 15/1/2027 quyết định mở rộng khối 11–12 từ 20/1/2027 |

**Nguyên tắc số 1 của toàn bộ thí điểm:** hệ thống là **kênh tiếp nhận thông
tin**, không thay thế quy trình xử lý bạo lực học đường hiện có của trường —
nó giúp trường **biết sớm hơn** để xử lý theo đúng Nghị định 80/2017/NĐ-CP.

---

# GĐ0 — KẾT QUẢ BÀN GIAO TỪ MỐC KỸ THUẬT + THÁNG 11 LÀM GÌ (trước 30/11)

## 0.A Điều kiện tiên quyết — đủ cả 6 mục mới bắt đầu GĐ1

Chưa đủ thì dời ngày ra mắt (14/12), KHÔNG ra mắt với học sinh trên hệ thống
chưa test.

| # | Điều kiện | Kiểm chứng | Nguồn |
|---|---|---|---|
| 0.1 | Backend chạy Railway, `/health` → 200 | bấm URL | TONG_HOP mốc C |
| 0.2 | Frontend chạy Vercel, portal + dashboard hoạt động | submit thử 1 báo cáo test | TONG_HOP mốc C |
| 0.3 | Đã seed trường pilot + 4 user: `python scripts/seed_pilot.py --slug dvt-pilot --secret-code "<MÃ THẬT>"` | login từng vai OK | TONG_HOP mục 2.6 |
| 0.4 | Email L3/L4 tới hộp thư thật của BGH < 60 giây | gửi báo cáo test Cấp 4 | TONG_HOP C2 |
| 0.5 | Đã chạy 10 bước kiểm chứng trên prod | bảng dấu ✓ đủ 10/10 | TONG_HOP C1 |
| 0.6 | Backup tổng xong (code tag, DB CSV, model, danh sách biến env) | thư mục Drive/E đầy đủ | TONG_HOP E1 |

> Báo cáo test dùng **trường test riêng** (slug `test`) hoặc xoá hàng trong
> Supabase sau khi test — không để báo cáo rác lẫn vào pilot.

## 0.B Tháng 11/2026 — cuộc thi + duy trì hệ thống (cả nhóm)

1. **Cuộc thi là ưu tiên:** nộp hồ sơ Vòng 2 (trước 25/10); nếu qua Vòng 3 —
   chuẩn bị triển lãm giữa 11/2026 bằng chính demo prod (portal + dashboard).
2. **Sửa góp ý demo:** xử lý các mục nhanh trong `GOPY-DEMO.md`; còn lại ghi
   lộ trình sau thi.
3. **Duy trì hệ thống sống (QUAN TRỌNG):** Supabase free tier tự pause nếu
   7 ngày không hoạt động → mỗi tuần gửi **2 báo cáo test** từ slug `test`
   (Thứ Ba + Thứ Năm) + kiểm tra 1 lượt login dashboard. K2 phụ trách, ghi 1
   dòng/năm vào Sheet "Nhật ký duy trì".
4. **Xin lịch họp BGH:** từ tuần 23/11, H1 qua cô GVHD đặt lịch họp đầu
   tháng 12 (đưa trước Phụ lục A để thư ký BGH lên chương trình).
5. **In ấn trước 30/11:** poster QR A3 ×3 + A4 ×10, tài liệu ONBOARDING,
   SECURITY_MODEL, Phụ lục A — in xong để không bị kẹt giờ in tháng 12.

## 0.C Kết quả GĐ0 phải có

- [ ] 6 điều kiện 0.1–0.6 đủ ✓ (chụp từng bằng chứng vào Drive/E).
- [ ] Nhật ký duy trì tháng 11: hệ thống sống, không bị pause.
- [ ] Có lịch họp BGH cụ thể (ngày giờ) trước 28/11.
- [ ] Tài liệu + poster đã in xong.

---

# GĐ1 — PHÊ DUYỆT CỦA TRƯỜNG (30/11 – 4/12)

## 1.1 Chuẩn bị trước họp (30/11 – 1/12) — phụ trách H1, hỗ trợ GVHD cô Lê Thị Nguyệt Châu

1. **Đường vào:** qua cô GVHD xin thư/điện thoại giới thiệu với Ban Giám hiệu.
   Nếu cô GVHD là giáo viên trường Dương Văn Thì thì càng tốt — mời cô ngồi
   cùng trong buổi họp.
2. **In tài liệu mang theo (đã in từ GĐ0, chỉ kiểm lại):**
   - Phụ lục A (kế hoạch 1 trang) — 1 bản/người BGH;
   - `docs/ONBOARDING_BGH.md` — 1 bản/người;
   - `docs/SECURITY_MODEL.md` — 2 bản (cho BGH + tổ tư vấn tâm lý);
   - Poster QR màu A3 × 3 bản (để BGH xem trực quan);
   - 1 điện thoại + 1 laptop: demo trực tiếp (đăng nhập sẵn từ nhà, không gõ
     mật khẩu live trước BGH).
3. **Chốt trước với nhóm 3 con số** nói được khi bị hỏi:
   - dung lượng ảnh 1 báo cáo (~405 KB, ảnh nhìn như bài tập);
   - thời gian email tới BGH kể từ lúc học sinh bấm Gửi (< 60 giây đã đo);
   - ai giữ mã bảo mật (chỉ người trường được ủy quyền — trao trực tiếp).
4. **Lợi thế khi trình tháng 12:** hệ thống đã chạy ổn định 1 tháng trên
   internet + (nếu có) phản hồi từ Vòng 3 — nói được "hệ thống đã sống X tuần,
   không sự cố".

## 1.2 Họp BGH (hẹn 2–3/12, 30 phút) — H1 dẫn, K1 phụ kỹ thuật

**Bài trình bày 15 phút (đúng thứ tự sau):**

1. Vấn đề (2'): học sinh muốn nói nhưng sợ — sợ bị gọi là "bốp chát", sợ tiết
   lộ danh tính, không biết nói với ai.
2. Giải pháp (4'): demo sống — mở portal trên điện thoại → nhập mã (nhanh,
   cắt đoạn gõ) → gõ tình huống mẫu → bấm Gửi → laptop bật dashboard: email
   BGH đã đến, mở báo cáo, giải mã, "Phân tích AI". Nhấn: toàn bộ diễn ra
   trong trình duyệt, trường không cần cài đặt gì.
3. Bảo mật & ẩn danh (4'): dùng hình trong `docs/SECURITY_MODEL.md` mục 1 —
   server chỉ giữ ảnh; chỉ người có mã mới đọc được; học sinh không đăng ký,
   không tài khoản, không gắn danh tính.
4. Kế hoạch 4 tuần (3'): chiếu Phụ lục A — phạm vi khối 10, SLA, người làm gì,
   chi phí 0 đồng, đánh giá giữa 1/2027.
5. Đề xuất quyết định (2'): xin BGH **3 thứ** (bảng dưới).

**Ba thứ xin BGH phê duyệt trong buổi họp:**

| # | Đề xuất | Lý do |
|---|---|---|
| 1 | Chọn **1 giáo viên làm Quản trị hệ thống** (tài khoản admin) + **1–2 tổ tư vấn tâm lý** (psychologist) + **GVCN khối 10** (gvcn) | đúng phân quyền có sẵn của dashboard |
| 2 | Cho phép **5 phút sinh hoạt lớp** khối 10 sáng thứ Hai 14/12 + dán poster QR | ra mắt đồng loạt, ai cũng nghe đúng một thông điệp |
| 3 | Gửi **thông báo phụ huynh khối 10** (Phụ lục D) | minh bạch với phụ huynh, tránh hiểu lầm "trường theo dõi con tôi" |

## 1.3 Trao Mã bảo mật trường (ngay cuối buổi họp)

- Sinh mã **trước buổi họp** tại nhà (K1 làm): ví dụ `DVT-2026-<8 ký tự ngẫu
  nhiên>` — lệnh sinh trong TONG_HOP Phụ lục B. Mang mã **in trên giấy**, bỏ
  phong bì dán keo.
- Trao **trực tiếp** cho: Hiệu phó phụ san (hoặc người BGH chỉ định) + Tổ trưởng
  tư vấn tâm lý. **Không** gửi qua Zalo/email/bản sao bất kỳ.
- Người nhận ký danh sách bàn giao (họ tên, chức vụ, ngày) — H1 lưu ảnh chụp.
- Nhắc đúng 1 câu trong `ONBOARDING_BGH.md`: *đổi mã = mất báo cáo cũ; muốn đổi
  phải liên hệ nhóm kỹ thuật làm đúng quy trình xoay khóa.*

## 1.4 Kết quả GĐ1 phải có

- [ ] Biên bản/ít nhất tin nhắn xác nhận của BGH đồng ý thí điểm (chụp màn hình).
- [ ] Danh sách tên + email thật: 1 admin, 1–2 TTV, GVCN khối 10.
- [ ] Mã bảo mật đã trao tay + có ký nhận.
- [ ] Ngày 14/12 được BGH chốt vào kế hoạch sinh hoạt lớp.

---

# GĐ2 — CHUẨN BỊ VẬN HÀNH: USER THẬT + TẬP HUẤN (7 – 11/12)

## 2.1 Tạo tài khoản thật (thứ Hai 7/12) — K1

Chạy lại `seed_pilot.py` cho từng người thật (xem cú pháp trong
`backend/scripts/seed_pilot.py --help`), hoặc tạo qua script SQL nếu script hỗ
trợ thêm user. Nguyên tắc:

| Vai hệ thống | Người thật | Nhận cấp nào | Quyền dashboard |
|---|---|---|---|
| admin | Quản trị hệ thống (BGH chỉ định) | tất cả + Cấp 4 | toàn bộ + thống kê |
| principal | Hiệu phó phụ san | Cấp 3, Cấp 4 | xem + xử lý + thống kê |
| psychologist | Tổ tư vấn tâm lý (1–2 người) | Cấp 2 | xem + xử lý |
| gvcn | GVCN khối 10 | Cấp 1, Cấp 3 | xem + xử lý |

- Mật khẩu **tạo ngẫu nhiên**, trao từng người **trực tiếp** khi tập huấn
  (mục 2.2), bắt đổi ngay lần đăng nhập đầu nếu hệ thống có; không thì nhắc
  tự đổi + viết vào sổ cá nhân, không dán màn hình.
- Email mỗi người điền email trường/cá nhân thật — để nhận cảnh báo Cấp 3/4.
- Test nhanh sau khi tạo: login từng vai trên máy K1 → đúng quyền (user gvcn
  không thấy nút/thống kê của principal).

## 2.2 Buổi tập huấn GVCN + TTV (thứ Tư hoặc Năm 9–10/12, 45 phút) — H1 + K1

Chạy đúng agenda Phụ lục B. Nguyên tắc quan trọng:

1. **Mỗi người thực hành trên điện thoại/máy của chính mình** — không chỉ xem
   màn hình chiếu. Chấm điểm buổi học bằng tiêu chí: *100% người tham gia tự
   mở được 1 báo cáo mẫu và giải mã thành công.*
2. Báo cáo mẫu để luyện: K1 nộp trước 5 báo cáo test từ "trường tập huấn"
   (slug riêng, ví dụ `dvt-training`), mỗi cấp 1 báo cáo + 1 báo cáo ảnh rác
   (không chứa stego) để tập xử lý lỗi.
3. Phát `docs/ONBOARDING_BGH.md` in sẵn — đây là "soạn bài" của họ.
4. Chốt **SLA phản hồi** (ghi biên bản, BGH duyệt):

| Cấp | Nghĩa | Ai xử lý | Hạn phản hồi | Hành động tối thiểu |
|---|---|---|---|---|
| 4 (đỏ) | Bạo lực vật lý / nguy hiểm | BGH + admin | **2 giờ** trong giờ hành chính | liên hệ ngay GVCN lớp, xác minh; nguy cơ tính mạng → gọi 113 / 111 |
| 3 (cam) | Nghiêm trọng | GVCN + BGH | **24 giờ** | xác minh, trao tổ tư vấn |
| 2 (vàng) | Căng thẳng tâm lý | Tổ tư vấn | **48 giờ** | mời trò chuyện riêng |
| 1 (xanh) | Xích mích thường | GVCN | **72 giờ** | quan sát, nhắc nhở |

  Ngày nghỉ học/nghỉ lễ không tính vào hạn SLA (ghi rõ vào biên bản).
5. Quy ước chung khi xử lý (đọc thành văn, ghi biên bản):
   - Báo cáo là **thông tin để xác minh**, không phải kết luận — mọi xử lý tuân
     theo quy trình dân sự hiện hành, không "xử" học sinh chỉ dựa trên 1 báo
     cáo ẩn danh.
   - **Không** cố suy luận danh tính người báo cáo từ nội dung; không chuyển
     nội dung nguyên văn cho nghi phạm.
   - Xong việc → bấm "Đánh dấu đã giải quyết" + chấm "AI đúng chưa?" ngay trong
     dashboard (dữ liệu này dùng đánh giá cuối kỳ).
   - Thấy nội dung nguy hiểm tính mạng (tự hại, bị đe dọa sát hại) → gọi điện
     trước, bấm nút sau.

## 2.3 Dán poster (thứ Sáu 11/12) — V1 + GVCN

- Dán A3 ở bảng tin hành lang khối 10; A4 (mã QR + thông điệp dịu: *"Không
  ổn? Nói với chúng tôi — ẩn danh."*) ở nhà vệ sinh/tủ đồ khối 10 — vị trí
  dán phải được BGH duyệt.
- Quét thử QR bằng 2 điện thoại khác nhau SAU khi dán (kẻo dán che mất QR).

## 2.4 Kết quả GĐ2 phải có

- [ ] Tất cả user thật login được, đúng quyền, có email cảnh báo hoạt động.
- [ ] 100% người tập huấn tự giải mã được báo cáo mẫu (chấm danh sách tên).
- [ ] Biên bản chốt SLA có chữ ký/đồng ý của BGH.
- [ ] Poster dán xong, quét thử OK.
- [ ] Thông báo phụ huynh (Phụ lục D) đã gửi qua GVCN cuối tuần 11–13/12.

---

# GĐ3 — RA MẮT VỚI HỌC SINH KHỐI 10 (thứ Hai 14/12)

## 3.1 Cuối tuần 12–13/12 — V1 kiểm lại, H1 duyệt

- **Poster (A3):** tiêu đề lớn *"Có điều muốn nói nhưng không dám? — Quét mã này."*,
  QR chiếm ½ tờ, 3 dòng ngắn: *Ẩn danh hoàn toàn · Chỉ nhà trường đọc được ·
  Không cần tài khoản*. Ở poster nhà vệ sinh/tủ đồ: KHÔNG dùng từ "báo cáo /
  bạo lực" cỡ chữ lớn — học sinh đứng đọc không muốn người nhìn từ xa biết
  mình đang đọc gì.
- **QR:** dùng lệnh trong TONG_HOP Phụ lục B, trỏ thẳng `https://<domain>/secure-portal`.
  In thử rồi quét bằng 2 điện thoại khác nhau trước khi mang đi dán.

## 3.2 Sáng thứ Hai 14/12 — 5 phút mỗi lớp sinh hoạt khối 10 (kịch bản Phụ lục C)

- Người thực hiện: GVCN đọc theo kịch bản (đã nhận trong buổi tập huấn), nhóm
  dự án hỗ trợ 2–3 lớp đầu.
- 3 thông điệp bắt buộc có trong 5 phút:
  1. **Ẩn danh thế nào:** không đăng ký, không tên, server không biết ai gửi.
  2. **Nói gì được:** mọi chuyện liên quan bạo lực (bị đánh, bị cô lập, bắt nạt
     trên mạng, gặp chuyện tâm lý) — kể càng cụ thể, trường xử lý càng nhanh.
  3. **Khi nào KHÔNG dùng hệ thống:** khẩn cấp tính mạng → gọi 113 hoặc Tổng
     đài 111 ngay, đừng chờ nộp báo cáo; hệ thống không phải công cụ trêu
     chảy bạn — báo cáo giả làm lãng phí thời gian cứu người thật.
- Demo sống 60 giây trên máy chiếu nếu lớp có TV/chiếu: quét QR → form hiện ra
  → dừng lại (không nộp gì).

## 3.3 Kết quả GĐ3 phải có

- [ ] 100% lớp khối 10 đã nghe thông điệp (checklist GVCN ký tên từng lớp).
- [ ] Poster dán đủ vị trí, quét thử OK sau khi dán.
- [ ] Trong 48 giờ đầu có ≥ 1 báo cáo thật (hoặc ít nhất traffic vào portal —
  xem audit log `verify_challenge` để biết có người vào cổng không).

---

# GĐ4 — VẬN HÀNH THÍ ĐIỂM (14/12/2026 → 8/1/2027)

> **Lưu ý riêng của lịch tháng 12:** tuần 14–18/12 và 21–25/12 nhiều trường
> bận ôn + kiểm tra cuối học kỳ I — số báo cáo có thể thấp. KHÔNG vội kết
> luận hệ thống "không ai dùng"; tuần 4–8/1/2027 (học sinh trở lại bình
> thường) mới là tuần đọc số thực. Nếu BGH đồng ý, có thể chạy dài thêm 2
> tuần (đến 22/1) trước khi đánh giá.

## 4.1 Vai trò vận hành trong thí điểm

| Người | Việc | Tần suất |
|---|---|---|
| BGH + GVCN + TTV | xử lý báo cáo theo SLA | theo cấp độ |
| K1 (kỹ thuật chính) | trực hệ thống: lỗi portal/email/dashboard | on-call, xử lý trong 4h giờ hành chính |
| K2 | backup hằng ngày + giám sát free tier | 15 phút/tối |
| Q1 | tổng hợp số liệu từ `/dashboard/stats` + audit log | 15 phút/tối |
| D1 | đọc feedback "AI đúng chưa?", gom lỗi AI | hàng tuần |
| V1 | truyền thông duy trì: thay poster, bài viết bản tin trường | 1 lần/tuần |
| H1 | đầu mối với trường, chủ trì họp 15 phút thứ Sáu với TTV | hàng tuần |

## 4.2 Runbook khẩn cấp — in ra dán cho người trực

| Tình huống | Làm ngay | Sau đó |
|---|---|---|
| Báo cáo Cấp 4 mới | email đã tự gửi BGH — BGH/GVCN gọi xác minh theo SLA 2h | bấm đã xử lý; ghi kết quả vào trường comment |
| Nội dung tự hại/nguy tính mạng | **gọi 111 (Tổng đài quốc gia BVTE) hoặc 113 NGAY** — không chờ phân tích AI | sau khi an toàn: bấm "Đánh dấu đã giải quyết" + ghi chú |
| Học sinh/phụ huynh hỏi "làm sao biết báo cáo của tôi được đọc?" | trả lời: hệ thống ghi log mọi lần xem (audit log), BGH cam kết SLA | nếu nhiều câu hỏi → thêm mục FAQ vào poster |
| Nghi mã bảo mật lộ (báo cáo lạ, người lạ biết nội dung) | gọi K1 ngay → làm mục 7 `SECURITY_MODEL.md`: seed slug mới + mã mới + phổ biến lại | công khai với BGH việc xoay khóa, xử lý báo cáo cũ theo quy trình |
| Portal sập / email không tới | K1 kiểm tra Railway logs + Brevo hạn mức 300 ngày | nếu > 4h không sửa → dán thông báo "tạm bảo trì" lên chỗ poster cũ |
| Báo cáo giả/spam hàng loạt | GVCN đánh dấu "Báo cáo nhầm"; Q1 đếm tần suất | nếu > 5 giả/ngày từ 1 IP → K1 siết rate limit hoặc tạm gỡ poster 48h |
| Free tier tạm dừng giữa chừng | Railway/Supabase email cảnh báo | K2 restore từ backup Drive/E (đã diễn tập từ tuần 2) |
| Nghỉ lễ 1/1, nghỉ cuối tuần | không tính vào SLA (đã ghi biên bản GĐ2) | xử lý vào buổi học kế tiếp |

## 4.3 Nhịp sinh hoạt định kỳ

- **Hằng tối (Q1 + K2, 10 phút):** chép 4 số vào Google Sheet `SỐ LIỆU PILOT`:
  báo cáo mới / theo cấp / đã xử lý đúng SLA / lỗi kỹ thuật trong ngày.
- **Thứ Sáu hằng tuần (15 phút, H1 + TTV + 1 GVCN):** 3 câu — tuần này có gì,
  báo cáo nào khó, cần nhóm kỹ thuật làm gì. Ghi 5 dòng vào Sheet.
  (Tuần 21/12 và 28/12 dịp lễ/cuối kỳ: họp nhanh online hoặc gộp.)
- **Giữa kỳ (tuần 4–8/1/2027):** V1 làm 1 bài ngắn bản tin trường/nhóm Zalo
  phụ huynh (qua BGH duyệt): *"Sau thí điểm hệ thống nhận X báo cáo, đã xử lý
  Y"* — không tiết lộ chi tiết nhận diện được bất kỳ học sinh nào.

## 4.4 Đếm gì để cuối kỳ có số (Q1 giữ Sheet, đối chiếu Supabase)

1. Tổng báo cáo hợp lệ; % phân bổ theo cấp.
2. Thời gian phản hồi trung bình theo cấp (khoảng `created_at` → lần
   `update_status` đầu tiên trong `audit_logs`).
3. Tỷ lệ "AI đúng chưa?" (bảng `feedback`) — dữ liệu cho D1 retrain sau pilot.
4. Tỷ lệ báo cáo bị đánh dấu "nhầm/giả".
5. Sự cố kỹ thuật + thời gian phục hồi.

---

# GĐ5 — ĐÁNH GIÁ + QUYẾT ĐỊNH MỞ RỘNG (11 – 15/1/2027)

## 5.1 Khảo sát (11 – 13/1) — Q1 tạo Google Form, GVCN phát trong sinh hoạt lớp

- **Học sinh khối 10** (ẩn danh, Phụ lục E): 8 câu, 3 phút.
- **Người dùng dashboard** (GVCN/TTV/BGH): 5 câu riêng — khó/dễ gì khi dùng,
  SLA có giữ được không, có muốn tiếp tục không.

## 5.2 Báo cáo đánh giá (14 – 15/1) — Q1 viết, cả nhóm duyệt, 4 trang

Cấu trúc: số liệu thí điểm → khảo sát → sự cố → bài học → **đề xuất 1 trong 3**:

| Phương án | Điều kiện đề xuất |
|---|---|
| **A. Mở rộng khối 11–12 từ 20/1/2027** | ≥ 15 báo cáo hợp lệ, SLA ≥ 90%, 0 sự cố rò rỉ, ≥ 70% người dùng dashboard muốn tiếp tục |
| B. Kéo dài pilot khối 10 thêm 2–4 tuần (đến giữa 2/2027) | có báo cáo nhưng SLA/khảo sát chưa đạt — sửa đúng điểm yếu rồi mới mở rộng |
| C. Dừng + rút an toàn | không tin được vào bảo mật, hoặc trường mất người vận hành — chạy kế hoạch rút ở mục R8 |

## 5.3 Trình BGH (thứ Hai 18/1, 30 phút) — H1

Kèm 2 đề nghị kỹ thuật cho giai đoạn mở rộng (nếu chọn A): đa khóa theo vai
(bỏ giới hạn "một mã cho cả trường"), SMS/điện thoại thật cho Cấp 4. Đây đúng
lộ trình đã ghi trong `SECURITY_MODEL.md` mục 6.

---

# CƠ SỞ PHÁP LÝ & GIỚI HẠN ĐẠO ĐỨC (nói được khi BGH/phụ huynh hỏi)

| Căn cứ | Nội dung liên quan |
|---|---|
| Nghị định 80/2017/NĐ-CP | môi trường giáo dục an toàn, phòng chống bạo lực học đường — hệ thống phục vụ đúng mục tiêu này, xử lý báo cáo theo quy trình hiện hành của trường |
| Luật Trẻ em 2016 (Đ.22) | ngăn ngừa, phản hồi bạo lực trẻ em; Tổng đài quốc gia bảo vệ trẻ em **111** — được đưa vào poster + runbook |
| Nghị định 13/2023/NĐ-CP (bảo vệ dữ liệu cá nhân) | thiết kế ẩn danh + mã hóa đầu-cuối + không lưu plaintext = giảm tối thiểu dữ liệu cá nhân; metadata chỉ trong phạm vi BGH |
| Thông tư 06/2019/TT-BGDĐT | quy tắc ứng xử trong trường học — kênh tiếp nhận góp ý/báo cáo phù hợp tinh thần này |

**4 giới hạn đạo đức cam kết công khai (ghi vào thông báo phụ huynh + poster
FAQ nếu cần):**

1. Hệ thống **không theo dõi, không định vị, không nhận diện** học sinh.
2. Báo cáo ẩn danh là **thông tin xác minh ban đầu** — trường không kỷ luật ai
   chỉ dựa trên 1 báo cáo ẩn danh; quy trình xác minh chuẩn vẫn áp dụng.
3. Nội dung báo cáo **chỉ người được trường ủy quyền** đọc được; nhóm kỹ thuật
   học sinh KHÔNG đọc được nội dung (chứng minh bằng `SECURITY_MODEL.md`).
4. Không dùng dữ liệu thí điểm cho mục đích nào khác ngoài: xử lý báo cáo,
   đánh giá thí điểm, huấn luyện AI với dữ liệu đã được giáo viên đồng ý góp.

---

# BẢNG RỦI RO THÍ ĐIỂM THẬT + KẾ HOẠCH RÚT LUI

| # | Rủi ro | Dấu hiệu | Phản ứng |
|---|---|---|---|
| R1 | Không ai nộp (học sinh không tin) | tuần 1–2: 0 báo cáo, ít lượt vào portal | tăng niềm tin chứ không tăng quảng cáo: GVCN kể 1 case đã xử lý (ẩn danh) trong sinh hoạt lớp tuần 3; giữ poster ở nhà vệ sinh |
| R2 | Số thấp do trùng ôn/thi cuối kỳ I (tuần 14–25/12) | ít báo cáo tuần 2–3 | KHÔNG kết luận vội — tuần 4–8/1 mới là tuần đọc số thực; nếu cần, BGH cho kéo dài đến 22/1 trước khi đánh giá |
| R3 | Tràn báo cáo giả/trêu chảy | > 5 giả/ngày | GVCN đánh dấu nhầm + K1 siết rate limit; nếu kéo dài → tạm gỡ poster 48h và nói thẳng với khối 10 |
| R4 | Quá tải Cấp 3/4 cho TTV/BGH | > 10 báo cáo cần phản hồi < 24h | họp khẩn: mời thêm 1 GV kiêm nhiệm; nhóm kỹ thuật hỗ trợ lọc (AI pre-triage đã có) |
| R5 | Phụ huynh phản đối "theo dõi con" | phản ánh qua GVCN | gửi đúng Phụ lục D + mời 2–3 đại diện CMHS xem demo; nhấn: ẩn danh, không định vị |
| R6 | Mã bảo mật lộ trong pilot | nghi ngờ bất kỳ | xoay khóa theo mục 7 `SECURITY_MODEL.md` ngay — đã có sẵn quy trình |
| R7 | Free tier tạm dừng giữa chừng | Railway/Supabase email cảnh báo | K2 restore từ backup Drive/E (diễn tập 1 lần trong GĐ2) |
| R8 | Trường rút giữa chừng | BGH thông báo | chạy R9 |
| R9 | **Rút lui an toàn (exit plan)** | — | thứ tự: (1) thông báo học sinh qua sinh hoạt lớp "hệ thống tạm dừng, xin liên hệ GVCN trực tiếp"; (2) BGH quyết định xuất/xóa: export CSV bảng cần thiết + xóa bucket + xóa bảng; (3) xoay khóa bỏ (không ai giữ mã nào có giá trị); (4) tắt Railway hoặc để dashboard chỉ đọc cho BGH xem lại; (5) báo cáo tổng kết bất kể chạy được mấy tuần |

> R9 chuẩn bị sẵn từ GĐ2 — may không dùng, nhưng có sẵn thì BGH yên tâm phê duyệt.

---

# PHỤ LỤC A — KẾ HOẠCH TRÌNH BGH (1 TRANG, IN RA)

**Tên:** Thí điểm hệ thống tiếp nhận báo cáo ẩn danh về bạo lực học đường
STEG-SHIELD — Khối 10, ra mắt 14/12/2026, đánh giá giữa 1/2027

**Vấn đề:** Học sinh gặp bạo lực học đường thường không kêu cứu qua kênh
truyền thống vì sợ tiết lộ danh tính.

**Giải pháp:** Học sinh nộp báo cáo ẩn danh qua điện thoại (quét QR). Nội dung
được mã hóa ngay trên máy học sinh; kể cả người quản trị máy chủ cũng không đọc
được. Chỉ người trường nắm Mã bảo mật trường mở được. Hệ thống đã chạy ổn định
trên internet từ 30/10/2026.

**Nhà trường cần:** phê duyệt; chỉ định 1 admin + xác nhận GVCN/TTV tham gia;
5 phút sinh hoạt lớp sáng thứ Hai 14/12; gửi thông báo phụ huynh.

**Nhóm dự án đảm nhiệm:** hạ tầng (miễn phí), tập huấn 45 phút, hỗ trợ kỹ thuật
trực, tổng hợp số liệu + báo cáo đánh giá giữa 1/2027.

**An toàn:** nội dung mã hóa đầu-cuối; mọi lần xem đều ghi log; khẩn cấp
tính mạng → 113/111 ngoài hệ thống; có kế hoạch dừng an toàn bất cứ lúc nào
BGH yêu cầu.

**Kết quả kỳ vọng:** ≥ 15 báo cáo hợp lệ; ≥ 90% xử lý đúng SLA; 0 rò rỉ;
báo cáo đánh giá 15/1/2027 để BGH quyết định mở rộng khối 11–12 từ 20/1/2027.

**Người chịu trách nhiệm chính của dự án:** Nguyễn Bảo Phúc (11A4) — GVHD:
cô Lê Thị Nguyệt Châu. Liên hệ: [SĐT/email].

---

# PHỤ LỤC B — AGENDA TẬP HUẤN GVCN + TTV (45 PHÚT)

| Phút | Nội dung | Người |
|---|---|---|
| 0–5 | Bối cảnh + tại sao học sinh không nói; nguyên tắc "báo cáo = thông tin xác minh" | H1 |
| 5–15 | Đăng nhập dashboard (mỗi người tự làm); đi qua hàng đợi, chip màu, mũi tên cam "AI nâng cấp" | K1 |
| 15–30 | Thực hành giải mã 1 báo cáo mẫu (mỗi người trên máy mình); mở ảnh bằng chứng; "Phân tích AI" | K1 hỗ trợ từng người |
| 30–35 | Xử lý lỗi: ảnh rác "không chứa dấu hiệu giấu tin"; báo cáo nhầm; mất mã thì sao | K1 |
| 35–40 | SLA theo cấp + runbook khẩn cấp (in ra phát); quy tắc không suy luận danh tính | H1 |
| 40–45 | Chốt: ai phụ trách lúc nào; ký biên bản SLA; hẹn họp thứ Sáu đầu tiên | H1 + BGH |

**Vật chuẩn bị:** danh sách user + mật khẩu in từng phong bì; 5 báo cáo mẫu
(slug `dvt-training`); tài liệu ONBOARDING in; biên bản SLA in sẵn.

---

# PHỤ LỤC C — KỊCH BẢN 5 PHÚT SINH HOẠT LỚP (GVCN ĐỌC)

> **(1 phút)** "Các em đều biết trường mình có những chuyện các em muốn nói
> nhưng không dám — bị bạn bắt nạt, bị cô lập, thấy bạn gì đó bị đánh, hay đơn
> giản là trong lòng không ổn. Từ hôm nay có một kênh mới: các em nói, và
> không ai biết là các em nói."
>
> **(1 phút)** "Cách dùng rất đơn giản: quét mã này — (chỉ vào mã QR trên poster) —
> hoặc nhớ link ghi dưới mã. Không cần đăng ký, không cần tên, không cần email.
> Điều các em viết được mã hóa ngay trên điện thoại của các em. Kể cả người
> quản trị hệ thống cũng không đọc được. Chỉ những cô giáo trường mình được Ban
> Giám hiệu trao **mã bảo mật** mới mở được."
>
> **(1 phút)** "Viết gì cũng được: bị đánh, bị đe dọa, bị trêu chảy trên mạng,
> thấy bạn khác gặp chuyện, hay đang buồn không hiểu vì sao. Kể càng cụ thể —
> lớp nào, khoảng mấy giờ, chuyện gì xảy ra — thì trường giúp càng nhanh."
>
> **(1 phút)** "Ba điều cần nhớ. Một: nếu là chuyện khẩn cấp tính mạng — gọi
> 113 hoặc 111 ngay, đừng chờ nộp báo cáo. Hai: kênh này để giúp nhau, ai dùng
> để trêu chảy hay bịa chuyện thì làm mất thời gian cứu một người thật. Ba:
> hệ thống ghi lại mỗi lần cô nào mở báo cáo — nên mọi thứ có kiểm soát, không
> ai xem lén được."
>
> **(1 phút)** "Poster sẽ dán ở … (kể vị trí). Bây giờ ai muốn thử, quét mã và
> chọn 'Tôi chỉ xem thử'. Cảm ơn các em." *(học sinh quét thử — form có nút
> thoát, không bắt nhập gì)*

> ⚠️ Nếu portal chưa có nút "xem thử" thì bỏ câu cuối, chỉ demo trên máy chiếu.

---

# PHỤ LỤC D — MẪU THÔNG BÁO GỬI PHỤ HUYNH KHỐI 10

**Kính gửi: Cha mẹ học sinh Khối 10 — THPT Dương Văn Thì**

Để xây dựng môi trường học đường an toàn theo tinh thần Nghị định
80/2017/NĐ-CP, từ ngày 14/12/2026 nhà trường thí điểm hệ thống tiếp nhận báo
cáo ẩn danh về bạo lực học đường STEG-SHIELD trong 4 tuần (đến 8/1/2027).

**Cách hoạt động:** Học sinh quét mã QR để gửi báo cáo (không cần tài khoản,
không ghi tên). Nội dung được mã hóa ngay trên thiết bị của học sinh — nhà
trường chỉ đọc được sau khi nhập Mã bảo mật do Ban Giám hiệu quản lý. Người
quản trị hệ thống không đọc được nội dung.

**Cam kết của nhà trường:**
1. Báo cáo ẩn danh chỉ dùng để **xác minh và hỗ trợ kịp thời**; việc xử lý vẫn
   theo quy trình chuẩn, không kỷ luật ai chỉ dựa trên một báo cáo ẩn danh.
2. Hệ thống không theo dõi vị trí, không nhận diện học sinh.
3. Mỗi lần truy cập báo cáo đều được ghi log và kiểm soát.
4. Trường hợp nguy hiểm tính mạng, nhà trường phản hồi ngay và liên hệ cơ
   quan chức năng (113 — Tổng đài bảo vệ trẻ em 111).

**Về dữ liệu:** Sau thí điểm, Ban Giám hiệu sẽ quyết định lưu trữ hoặc xóa toàn
bộ dữ liệu và thông báo kết quả.

Mọi câu hỏi xin liên hệ: [tên GV phụ trách] — [email/điện thoại].

*Ban Giám hiệu THPT Dương Văn Thì*

---

# PHỤ LỤC E — BỘ CÂU HỎI KHẢO SÁT CUỐI PILOT (GOOGLE FORM, ẨN DANH)

**Cho học sinh khối 10:**

1. Em có biết hệ thống báo cáo ẩn danh của trường không? (Biết rõ / Nghe qua /
   Không biết)
2. Em có tin rằng nội dung báo cáo chỉ nhà trường đọc được, không ai khác?
   (Tin / Không chắc / Không tin)
3. Em có tin rằng sẽ không ai biết em đã gửi báo cáo? (Tin / Không chắc / Không tin)
4. Nếu (hoặc khi) em gặp bạo lực học đường, em có dùng hệ thống này không?
   (Chắc chắn dùng / Có thể dùng / Sẽ nói với cô/giáo trực tiếp / Không dùng)
5. Em biết hệ thống từ đâu? (Sinh hoạt lớp / Poster / Bạn bè / Khác)
6. Điều gì khiến em NGẠI dùng nhất? (Sợ bị lộ / Sợ không ai xử lý / Không tin
   hệ thống / Không có gì ngại / Khác)
7. Em thấy vị trí poster ở đâu dễ thấy nhất? (câu mở)
8. Muốn hệ thống thêm gì? (câu mở)

**Cho người dùng dashboard (GVCN/TTV/BGH):**

1. Sau thời gian thí điểm, việc xử lý báo cáo qua hệ thống có gánh thêm nhiều
   việc không?
2. SLA (2h/24h/48h/72h) có giữ được không? Cấp nào hay trễ nhất?
3. Phần nào khó dùng / gây hiểu lầm nhất?
4. Tính năng "Phân tích AI" có giúp gì không? (Giúp nhiều / Ít / Không)
5. Tiếp tục hay dừng? Vì sao? (câu mở)

---

# PHỤ LỤC F — CHECKLIST VẬN HÀNH

**Hằng tối (Q1 + K2, 10 phút):**
- [ ] `/dashboard/stats` chép 4 số vào Sheet (mới / theo cấp / đúng SLA / lỗi KT)
- [ ] Kiểm tra email BGH có nhận cảnh báo L3/L4 (hỏi qua nhóm Zalo nếu chưa
  thấy email nào)
- [ ] Backup: Supabase Table Editor export CSV (chỉ bảng thay đổi: reports,
  audit_logs, feedback) → Drive/PILOT/ngày

**Hằng tuần (thứ Sáu, 15 phút):**
- [ ] Họp H1 + TTV: 3 câu — có gì khó / báo cáo nào trễ / cần nhóm KT làm gì
- [ ] D1 đọc bảng feedback → ghi nhận pattern AI sai (cho retrain sau pilot)
- [ ] V1 kiểm tra poster còn nguyên (mưa bóc, ai xé) — thay nếu mất
- [ ] K2 xác nhận Supabase/Railway/Vercel còn hoạt động + hạn mức email

**Cuối pilot (11–15/1/2027):** khảo sát Phụ lục E → báo cáo 4 trang → trình BGH.

---

*File này do nhóm dự án soạn — cập nhật theo từng giai đoạn; sửa gì phải
thông báo cả nhóm trong họp tối 20h.*
