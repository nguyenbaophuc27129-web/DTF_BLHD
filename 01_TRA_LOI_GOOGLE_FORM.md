# 01 — VÌ SAO KHÔNG DÙNG GOOGLE FORM? (TÀI LIỆU CHỐT ĐÒN SỐ 1)

> Câu hỏi của giám khảo tại vòng TOP 60 (nguyên văn):
> *"Vẫn có thể ẩn danh gửi không biết danh tính, thầy cô nhận được thì tăng cường tuần tra
> chỗ đó cần gì phức tạp hóa tới hệ thống các bạn. Gửi thì admin theo dõi realtime
> cũng sẽ biết danh tính."*
>
> Câu này là **câu hỏi hay nhất** đã từng gặp — vì nó bắt đội thi phải chứng minh hệ thống
> có giá trị THẬT SỰ, không phải "phức tạp hóa cho có". Tài liệu này là bản chuẩn bị trọn vẹn.

---

## 1. GIẢI PHẪU CÂU HỎI — nó chứa 2 giả định sai

Giả định sai 1: **"Google Form ẩn danh = không biết danh tính."**
→ Ẩn danh của Google Form chỉ là *form không thu email*. Khả năng truy vết nằm ở hạ tầng:
log mạng trường, log Google Workspace EDU, vết trong máy tính, khớp giờ gửi với lịch học.

Giả định sai 2: **"Giá trị duy nhất của kênh báo cáo là 'nhận tin'."**
→ Nếu chỉ cần nhận tin thì Google Form thắng. Nhưng đề bài thật của chúng ta là:
*học sinh DÁM gửi* → *dữ liệu hợp pháp* → *xử lý đúng nghiệp vụ* → *không ai bị trả thù*.
Google Form chỉ làm được bước "nhận tin" — 1 trên 4.

---

## 2. CÂU TRẢ LỜI 40 GIÂY (học thuộc — nói khi bị hỏi thẳng)

> *"Thưa giám khảo, Google Form ẩn danh thực chất chỉ là một LỜI HỨA — người ta gọi đó là
> trust by policy. Bất kỳ ai giữ tài khoản Google sở hữu form đều đọc được toàn bộ nội dung,
> và học sinh hiểu điều đó nên sẽ không dám gõ vào. STEG-SHIELD thay lời hứa bằng TOÁN HỌC —
> trust by computation: nội dung được khóa bằng AES-256 ngay trên điện thoại học sinh rồi
> giấu vào một tấm ảnh bài tập, server chỉ lưu tấm ảnh vô nghĩa — kể cả chúng em, kể cả
> admin trường, kể cả hacker chiếm được server cũng không đọc được.*
>
> *Thứ hai, Google Form dừng ở khâu NHẬN. Nghị định 80/2017 yêu cầu phân loại 4 cấp độ và
> xử lý theo cấp — form trả về chữ thô, không phân cấp, không nhắc SLA, không gom được các
> tín hiệu lặp lại — mà hành vi lặp lại chính là điều kiện định nghĩa bạo lực học đường.*
>
> *Thứ ba — và đây là chỗ BGH không thể ký duyệt Google Form: nội dung bạo lực của trẻ vị
> thành niên là dữ liệu cá nhân NHẠY CẢM theo Nghị định 13/2023. Form đẩy nó dạng plaintext
> lên hạ tầng nước ngoài, nhà trường không kiểm soát ai truy cập. Sản phẩm của chúng em mã
> hóa ngay tại nguồn — dữ liệu nhạy cảm chưa bao giờ rời máy học sinh ở dạng đọc được.*
>
> *Và trả lời ý 'admin realtime biết danh tính': hệ thống của chúng em KHÔNG giám sát —
> không có khâu nào gắn danh tính người gửi. Admin nhìn thấy SỰ VIỆC, không nhìn thấy
> NGƯỜI GỬI. Câu hỏi đúng không phải 'form rẻ hơn có làm được không' — mà là 'học sinh
> sẽ KHÔNG GỬI nếu không tin mình an toàn, vậy form rẻ hơn cứu được đứa trẻ nào?'"*

---

## 3. BẢNG ĐỐI CHIẾU 12 TIÊU CHÍ

| # | Tiêu chí | Google Form ẩn danh | STEG-SHIELD |
|---|---|---|---|
| 1 | Niềm tin khi MỞ kênh | URL `docs.google.com` hiện trong lịch sử trình duyệt, log DNS/firewall trường; tiêu đề form đỏ chót thấy từ 2m; người đứng cạnh nhìn được | Cổng ẩn giữ 3s trong cổng học tập học sinh dùng hằng ngày; màn hình chỉ là bài tập Toán |
| 2 | Nếu bị giật máy tại chỗ | Form đang mở = lộ tức thì, không thoát hiểm | Panic mode 3 ngón (giữ 800ms) / Ctrl+Shift+X → bài giải Toán, xóa sạch vết < 0,1s |
| 3 | Ai đọc được nội dung | Mọi người có quyền trên form/Sheet đọc plaintext; admin Google Workspace EDU của trường có audit log | Plaintext KHÔNG BAO GIỜ rời máy học sinh; BGH giải mã client-side cần 2 lớp khóa + audit log |
| 4 | Khả năng truy vết người gửi | Không lưu email ≠ không truy vết được: log mạng trường + giờ gửi khớp lịch học + máy chung phòng máy | Không lưu IP; gói tin là ảnh bài tập; SHA-256 một chiều chỉ để đối chiếu toàn vẹn |
| 5 | Pháp lý dữ liệu trẻ em (NĐ 13/2023) | Plaintext dữ liệu nhạy cảm trẻ em trên hạ tầng nước ngoài, trường không có hợp đồng xử lý dữ liệu → BGH KHÔNG THỂ ký duyệt | Mã hóa tại nguồn; server chỉ chứa ảnh vô nghĩa; tự hủy 90 ngày |
| 6 | NĐ 80/2017 — phân loại 4 cấp độ | Trả text thô, cô phải tự đọc từng cái, tự phán cấp độ | PhoBERT phân cấp tự động 0–4 theo NĐ 80, recall L4 87,5% / L3 81,25% |
| 7 | "Lặp lại" — điều kiện định nghĩa BVLHĐ | Không có cơ chế gom các báo cáo về cùng đối tượng/địa điểm | Heatmap + gom tín hiệu mầm mống từ bystanders theo lớp (cảnh báo sớm thật sự) |
| 8 | Nhắc việc / SLA | Form nằm trong Sheet, ai cũng quên | SLA đếm ngược từng báo cáo (L4 24h, L3 48h, L2 72h) + điều phối email < 60s |
| 9 | Chống spam / vu khống | Ai cũng gửi được vô hạn, không chặn được báo cáo ma hãm hại bạn | Mã bảo mật riêng trường + Trust-Score + rate limit |
| 10 | Bằng chứng pháp lý | Sheet sửa/xóa được, không chứng minh được nguyên trạng | SHA-256 bất biến + trang `/verify` công khai tra cứu toàn vẹn hồ sơ |
| 11 | An toàn nạn nhân SAU khi báo | Không có quy trình — gọi 2 em lên phòng giám thị là lộ tức thì | Thang độ lộ 0–3 (vô hình → phủ sương → tiếp cận 1 chiều → trực diện) + nút Chỉ ghi nhận |
| 12 | Minh bạch với nhà trường | Sheet thô, không thống kê | Dashboard: SLA chip, xu hướng 14 ngày, heatmap — nhà trường thấy TRANH CẢ, không thấy người |

---

## 4. BỐN LỚP LUẬN ĐIỂM (mở rộng khi bị hỏi sâu)

### Lớp 1 — Niềm tin: vì sao học sinh KHÔNG GỬI vào Google Form
- Quyết định "gửi hay im" nằm ở **cảm nhận an toàn của đứa trẻ**, không phải tính năng của form.
  UNICEF U-Report 2019 (Việt Nam): 21% thanh thiếu niên bị bắt nạt trên mạng và **75% không biết
  đường dây trợ giúp** — nghĩa là kênh hỗ trợ có rồi nhưng trẻ không tin/không biết để dùng.
- Google Form của trường = đứa trẻ phải TIN rằng: (1) cô giữ form không chia sẻ cho ai,
  (2) cô không bị ai ép xem, (3) không ai đứng sau lưng thấy mình gõ. Ba lời hứa cùng lúc —
  trust by policy.
- STEG-SHIELD chỉ yêu cầu tin một thứ duy nhất: **toán học**. Khóa sinh trên máy em, server
  chỉ có ciphertext. Ngay cả khi BGH bị ép, admin bị hack, server bị chiếm — vẫn là tấm ảnh
  bài tập. Trust by computation.
- **Bằng chứng quyết định (phải có trước ngày thi):** khảo sát toàn trường của chúng ta —
  "% học sinh dám báo qua Google Form" vs "% dám báo qua kênh giấu trong cổng học tập".
  → Chèn số vào đây khi tổng hợp xong (`khao-sat/THANG_DO_CHUAN.md`, TD1).
  Đây là số mà giám khảo TOP 60 đòi: *chứng minh hiệu quả*.

### Lớp 2 — Vết tích số trong môi trường trường học (digital forensics)
Nói cẩn thận, đúng sự thật, không phóng đại:
- Form ẩn danh của Google không thu email — ĐÚNG. Nhưng môi trường trường học có 4 vết
  độc lập mà Google không kiểm soát: (1) log DNS/firewall của mạng trường ghi mọi truy cập
  docs.google.com kèm giờ; (2) máy chung phòng máy + trình duyệt đồng bộ tài khoản Google
  → lịch sử chứa URL form; (3) audit log Google Workspace EDU nếu trường dùng Workspace;
  (4) khớp thời điểm gửi với lịch học/lịch máy tính → suy ra người gửi. Chỉ cần 1 trong 4 vết.
- Định vị lại luận điểm cho chuẩn: **không phải Google phản bội ẩn danh — mà là ẩn danh
  chỉ tồn tại ở tầng ứng dụng, trong khi vết nằm ở hạ tầng mà nhà trường và người xấu
  cùng truy cập được.** Steganography của chúng em giấu cả tầng ứng dụng lẫn nội dung:
  không ai biết em vừa "nộp bài tập" hay vừa "gửi báo cáo".

### Lớp 3 — Pháp lý: Google Form khiến BGH KHÔNG THỂ ký duyệt
- Nghị định 13/2023/NĐ-CP: nội dung bạo lực + hình ảnh thương tích + tên nạn nhân trong lời kể
  = **dữ liệu cá nhân nhạy cảm của trẻ vị thành niên**. Nguyên tắc giới hạn thu thập (Điều 9),
  trách nhiệm kiểm soát an toàn dữ liệu.
- Google Form: dữ liệu nằm dạng plaintext ở hạ tầng nước ngoài; nhà trường (người chuyển dữ liệu)
  không kiểm soát được ai truy cập, không có hợp đồng xử lý dữ liệu với Google; đồng nghĩa
  BGH gánh rủi ro pháp lý trực tiếp → **BGH sẽ không bao giờ ra mắt chính thức** → sản phẩm
  không bao giờ chạy được ở trường thật → vô dụng.
- STEG-SHIELD: dữ liệu nhạy cảm mã hóa tại nguồn, server chỉ chứa ảnh vô nghĩa, tự hủy 90 ngày,
  quyền trẻ em giữ bí mật khi tố cáo (Luật Trẻ em 2016, Điều 43) — đây là hồ sơ pháp lý mà
  BGH ký được.
- Câu chốt: *"Google Form rẻ vì nó đẩy chi phí pháp lý sang cho nhà trường. Chi phí đó
  mới là thứ đắt nhất."*

### Lớp 4 — Sau khi nhận: Google Form là HỘP THƯ, STEG-SHIELD là QUY TRÌNH
- "Thầy cô nhận được thì tăng cường tuần tra chỗ đó" — giám khảo nói đúng cho 1 vụ có địa điểm rõ.
  Nhưng: (1) tuần tra kiểu gì mà không lộ là có người báo? → ta có thang độ lộ 0–3 (tăng tuần tra
  = độ lộ 0, che bằng kiểm tra nề nếp = độ lộ 1); (2) bạo lực học đường là hành vi LẶP LẠI —
  form không gom được chuỗi tín hiệu, hệ thống gom được (heatmap + bystanders): 5 báo cáo ẩn danh
  từ 5 thiết bị về cùng một em trong 1 tuần = cảnh báo vàng cho tổ tư vấn — **đó mới là
  cảnh báo sớm, đúng đề bài Data for Life: dữ liệu thầm lặng được gom lại cứu một sinh mạng**.
- Cả khâu chống lạm dụng (Trust-Score, mã trường), khâu bằng chứng (SHA-256, /verify),
  khâu SLA — form không có gì.

---

## 5. DEMO A/B 90 GIÂY (khoảnh khắc đắt nhất ở gian hàng)

| Giây | Máy A (Google Form) | Máy B (STEG-SHIELD) |
|---|---|---|
| 0–20 | Mở form trường: URL + tiêu đề "BÁO CÁO BẠO LỰC HỌC ĐƯỜNG" — lùi lại 2m, đọc được từ xa | Vào cổng học tập trường: màn hình bài Toán, ai nhìn cũng thấy là học bài |
| 20–40 | Lịch sử trình duyệt: URL form nằm nguyên đó. Giả lập kẻ giật máy → không thoát hiểm | Giữ 3 ngón → bài Toán thay tức thì; lịch sử không có vết gì lạ |
| 40–70 | Mở Sheet trả lời: nội dung plaintext hiện ngay, ai có quyền link đều xem được | Gửi "ảnh bài tập"; mở cho BGK xem server: chỉ có PNG; `/verify` cho xem SHA-256 |
| 70–90 | Cô phải tự đọc + tự phán cấp độ + tự nhớ theo dõi | Giải mã bằng 2 lớp khóa; PhoBERT tô đỏ từ khóa; gõ sai mã → từ chối (chứng minh mã thật); email BGH đã đến trong < 60s |

Chuẩn bị: 2 điện thoại + form Google mẫu tạo sẵn + SIM dữ liệu riêng cho máy A (không dùng wifi trường),
laptop chiếu dashboard. Đo trước toàn bộ thời gian, tập ≥ 5 lần.

---

## 6. BA CÂU CHỐT KHI BỊ HỎI GẮT

1. *"Chỉ là làm form cho đẹp thôi đúng không?"* → "Không thưa giám khảo. Form là khâu NHẬN —
   chúng em xây trọn vòng đời: nhận ẩn → phân cấp bằng AI → điều phối < 60s → can thiệp không lộ
   người báo. Google Form chỉ là phong bì; hệ thống của chúng em là cả quy trình xét xử kín."
2. *"Có số nào chứng minh học sinh thích hệ thống hơn form không?"* → → chỉ vào khảo sát toàn trường
   (TD1) + khảo sát án pháp pilot. **Chưa có số thì nói trung thực: "chúng em đang đo bằng thang đo
   TD1 trên toàn trường, kết quả X%" — đừng trả lời suông.**
3. *"Admin trường mà muốn đọc thì sao?"* → "Admin mở ra chỉ thấy ảnh bài tập. Muốn đọc phải 2 lớp
   khóa: mã bảo mật trường + mật khẩu cấp 2, và MỌI lần mở đều ghi audit log — kể cả người có quyền
   cũng bị ràng buộc quy trình. Đó là thiết kế 'quyền đi kèm dấu vết'."
