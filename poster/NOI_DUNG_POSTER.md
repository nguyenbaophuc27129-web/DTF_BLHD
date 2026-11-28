# POSTER KHOA HỌC A0 — NỘI DUNG CHUẨN (cho BGK đọc ở khoảng cách 1–2m)

> Cấu trúc theo chuẩn bài báo khoa học như poster AMMEKYC (đội vô giải DFL năm ngoái):
> Đặt vấn đề → Phương pháp → Sơ đồ hệ thống → Kết quả thực nghiệm → Kết luận.
> Nhận diện: **navy #0B4F8A / xanh #0369E3 / cam nhấn #F97316 / trắng** — đồng nhất tuyệt đối
> với tờ rơi và gian hàng. Mã dự án ở góc phải trên. File in: `poster_A0.html` (mở bằng Chrome,
> in khổ A0, hoặc in A3 nếu ngân sách không đủ A0).

---

## [HEADER] (chiếm 10% chiều cao)

- Trái: Logo STEG-SHIELD (khiên + chữ) + **Đội STEG-SHIELD TEAM — THPT Dương Văn Thì, TP. Thủ Đức, TP.HCM**
- Giữa: **TIÊU ĐỀ CHÍNH (to nhất poster):**
  # STEG-SHIELD — KÊNH KÊU CỨU VÔ HÌNH CHO HỌC SINH
  ## Mã hóa trên thiết bị · Giấu tin vào ảnh bài tập · AI phân cấp cảnh báo sớm bạo lực học đường
- Phải: Mã dự án DFL-2026-[số đăng ký] + logo Data for Life + logo TECHFEST + QR "Mở gian hàng số"

## [1] ĐẶT VẤN ĐỀ — NỖI ĐAU CÓ SỐ (mỗi số có nguồn, ghi nhỏ dưới biểu tượng)

- **1/3 học sinh (32%)** bị bắt nạt ở trường ít nhất 1 lần/tháng — UNESCO 2019
- **75%** nạn nhân bắt nạt trực tuyến Việt Nam **KHÔNG biết đường dây trợ giúp** — UNICEF U-Report VN 2019
- **19,9%** học sinh Việt Nam bị bắt nạt vài lần mỗi tháng — PISA 2018
- Hộp đen của bài toán: **nạn nhân và người chứng kiến KHÔNG DÁM GỬI** vì 3 nỗi sợ:
  ① bị bắt quả tang khi đang gõ ② admin/school IT đọc được nội dung ③ bị trả thù sau khi nhà trường can thiệp.
- Câu hỏi dẫn (chữ cam, đậm): *Google Form ẩn danh đã có sẵn — vậy vì sao học sinh vẫn im lặng?*

## [2] VÌ SAO FORM ẨN DANH THÔNG THƯỜNG THẤT BẠI (bảng 4 dòng, tối giản)

| | Form ẩn danh thông thường | STEG-SHIELD |
|---|---|---|
| Niềm tin khi mở | URL form + tiêu đề đỏ lộ liễu trong lịch sử/log mạng | Cổng ẩn trong cổng học tập — màn hình chỉ là bài tập |
| Bị giật máy tại chỗ | Lộ tức thì | Panic 3 ngón → bài Toán, < 0,1s |
| Ai đọc được | Mọi người có quyền trên form | Chưa ai đọc được — plaintext không rời máy HS |
| Sau khi nhận | Text thô, tự phán cấp độ | AI phân cấp NĐ 80 + SLA + can thiệp không lộ người báo |

Dòng kết (đậm): **"Ẩn danh phải là bằng chứng toán học, không phải lời hứa chính sách."**
*(Trust by Computation, not by Storage)*

## [3] PHƯƠNG PHÁP — KIẾN TRÚC 4 TẦNG "TRUST BY COMPUTATION" (sơ đồ chiếm 25% poster)

Vẽ flow ngang 4 khối (dùng hinh_6_so_do_kien_truc_ai.png hoặc SVG tự vẽ trong poster_A0.html):

1. **TẦNG NGỤY TRANG** — embed 3KB vào website trường; giữ logo 3s = cổng ẩn; panic 3 ngón/Ctrl+Shift+X.
2. **TẦNG KHÓA TRÊN MÁY HS** — PBKDF2 150.000 vòng → AES-256-GCM → giấu cipher vào LSB ảnh bài tập → SHA-256.
   Chú thích nhỏ: *server nhận được đúng 1 tấm PNG "bài tập về nhà" — zero-knowledge.*
3. **TẦNG SERVER MÙ + AI** — PhoBERT-base fine-tuned phân cấp 0–4 theo NĐ 80/2017; Trust-Score chống spam; heatmap gom tín hiệu mầm mống từ bystanders.
4. **TẦNG CAN THIỆP KHÔNG LỘ** — email/SMS BGH < 60 giây (L3/L4); SLA đếm ngược; giải mã client-side 2 lớp khóa; thang độ lộ 0–3.

## [4] KẾT QUẢ THỰC NGHIỆM (chiếm 30% poster — Data for Life là cuộc thi về DỮ LIỆU)

**4a. Bộ dữ liệu tự xây dựng:** 1.658 câu tiếng Việt Gen Z học đường, 5 nhãn theo NĐ 80/2017 —
nguồn minh bạch: tự viết + ViHSD quy đổi (73 dòng soát tay, audit trail) + slang học sinh.
Tách phân tầng seed 2026: train 1.326 / val 166 / test 166.

**4b. Hành trình 3 vòng huấn luyện (biểu đồ cột — dùng hinh_1_tien_trinh_3run.png):**
run1 **0.3999** (409 câu, lỗi tách tập) → run2 **0.5601** (1.360 câu, lớp 1 sập recall = 0)
→ run3 **0.7453** (1.658 câu + class-weighted loss) — *kể bằng chứng số thật, kể cả sai lầm.*

**4c. Bảng chỉ số run3 (test 166 — chấm 1 lần):**

| Chỉ số | Giá trị |
|---|---|
| Macro F1 | **0.7453** |
| Recall L4 bạo lực vật lý | **87,5%** — ưu tiên an toàn tính mạng |
| Recall L3 đe dọa/tống tiền | **81,25%** |
| Recall L1 mâu thuẫn nhỏ | **93,33%** — cứu lớp bị sập từ 0% |
| Recall L2 tẩy chay | 64% — *khai báo trung thực: đánh đổi recall-first* |

**4d. Ma trận nhầm lẫn + phân bố dữ liệu (2 hình cạnh nhau — hinh_3, hinh_4).**
**4e. Kiểm định phần mềm:** 59/59 pytest · 40/40 vitest · chuỗi ZK đầu-cuối 10/10 PASS ·
giải mã teacher 11/11 PASS · macro-F1 tính ngược từ ma trận = 0.7454 khớp metrics.json.

## [5] THÍ ĐIỂM THẬT & VẬN HÀNH (chiếm 15%)

- Thí điểm tại **THPT Dương Văn Thì** (cùng trường đội thi) — toàn trường khối 10–12.
- Quy trình an toàn nạn nhân: nút "Chỉ ghi nhận" + thang độ lộ 0–3 (vô hình → phủ sương →
  tiếp cận 1 chiều → trực diện có kiểm soát) + theo dõi trả đũa 3/7/30 ngày.
- SLA: L4 24h · L3 48h · L2 72h · L1 24h — mỗi báo cáo có đồng hồ đếm ngược trên dashboard.
- Pháp lý: NĐ 13/2023 (mã hóa tại nguồn, tự hủy 90 ngày) · Luật Trẻ em 2016 Điều 43 · NĐ 80/2017.
- **Chi phí vận hành ~0đ/năm** → nhân rộng 10.000 trường không cần ngân sách.

## [6] KẾT LUẬN + TẦM NHÌN (footer)

- Đóng góp: (1) kênh kêu cứu vô hình có bằng chứng toán học; (2) pipeline dữ liệu 5 nhãn
  tiếng Việt tự xây + model kiểm định trung thực; (3) quy trình nghiệp vụ theo NĐ 80
  bảo vệ nạn nhân khỏi trả thù.
- Tầm nhìn: nhúng 3KB vào mọi cổng học tập hiện có (K12Online/vnEdu) — 0đ, 5 phút/trường.
- QR: **Gian hàng số** (demo live) · **GitHub DTF_BLHD** (toàn bộ code + bằng chứng) ·
  **Video demo** (dự phòng).
- Footer nhỏ: Đội STEG-SHIELD TEAM · GVHD: cô Lê Thị Nguyệt Châu · Data for Life 2026 — TOP 30.

---

## CHECKLIST THIẾT KẾ (ai dựng HTML/in ấn phải tuân thủ)

1. Mật độ chữ: BGK đứng đọc được mỗi khối trong 20 giây — mỗi khối ≤ 60 từ phần chính.
2. Số to nổi bật (72pt+): 1/3 · 75% · F1 0.7453 · 87,5% · < 60 giây · 0đ/năm.
3. Mọi số có ghi nguồn nhỏ bên dưới (UNESCO 2019, UNICEF 2019, PISA 2018, metrics.json).
4. Cấm dùng số không có trong `../02_SO_CHUAN_DUY_NHAT.md`.
5. Logo + màu + font đồng nhất với tờ rơi; mã dự án góc phải trên như AMMEKYC.
