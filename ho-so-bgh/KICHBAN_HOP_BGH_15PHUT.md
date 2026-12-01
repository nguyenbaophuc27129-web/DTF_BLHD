# KỊCH BẢN HỌP BGH 15 PHÚT (02/12/2026) — trình xin phản biện + 4 quyết định

> Mục tiêu buổi họp: BGH **PHẢN BIỆN thẳng** (thấy mọi rủi ro mình lo) và **KÝ biên bản**
> với 4 quyết định trong tờ trình. Không pitch như thi — nói ngắn, demo thật, hỏi thẳng
> "cô/anh còn điều gì chưa yên tâm?".

## 1. Lịch trình 15 phút

| Phút | Việc | Người |
|---|---|---|
| 0–2 | Tờ trình mục 1–3 (mục đích + bản chất giải pháp + kết quả) | Phúc |
| 2–7 | Demo live 5 phút theo mục 2 dưới | Phúc thao tác + Bạn 2 |
| 7–12 | Hỏi đáp — chủ động MỜI phản biện theo mục 3 | Cả 3 (Bạn 3 ghi biên) |
| 12–15 | 4 quyết định + ký biên bản + chốt việc sau họp | BGH |

## 2. Demo live 5 phút (máy đã bật SẴN trước buổi họp)

1. **(0:00)** Mở trình duyệt: tab 1 = cổng học tập (như HS nhìn thấy), tab 2 = dashboard
   đã đăng nhập sẵn bằng `bgh@duongvanthi.edu.vn`.
2. **(0:30)** Tab 1: vào bài học → giữ logo 3 giây → cổng ẩn hiện. Chỉ tay: "đây là cổng
   học tập bình thường của trường, không có app lạ nào."
3. **(1:00)** Gõ 1 báo cáo mẫu ngắn (mục 4, mẫu A) → **giữ 3 ngón** → màn hình đổi thành
   bài Toán <0,1 giây. Nói: "giả sử kẻ bắt nạt đứng sau lưng — em vừa an toàn."
4. **(2:00)** Tab 2 dashboard: báo cáo mới về dạng "ảnh bài tập" + nhãn điều phối. Chỉ:
   "server chỉ nhận ảnh đã mã hóa — sao chép đúng nội dung 02_SO_CHUAN: PBKDF2 150k vòng,
   103 ms/mã hóa." (không đọc số không có trong hồ sơ).
5. **(3:00)** Giải mã đúng mã bảo mật → nội dung hiện + key_phrases **tô đỏ** (nói đúng:
   "XAI tô đỏ", KHÔNG nói "attention map").
6. **(4:00)** Chỉ dòng thời gian điều phối L4: email + SMS BGH <60 giây; trang `/verify`
   — mã SHA-256 chính là "mã tra cứu" của học sinh. Chốt demo.

**Dự phòng:** nếu máy/mạng trục quay → mở `video/` clip 3' đã quay + ảnh chụp dashboard.

## 3. Q&A riêng của BGH (khác ngân hàng Q&A thi — trả lời 30–40 giây/câu)

**H1. Nhà trường có được phép làm việc này không — quy định nào cho phép?**
→ NĐ 80/2017/NĐ-CP giao nhà trường trách nhiệm phòng chống BVLHĐ; NĐ 13/2023 yêu cầu
bảo vệ dữ liệu cá nhân trẻ em tại nguồn — hệ thống mã hóa từ máy HS chính là đáp ứng;
quyết định triển khai là thẩm quyền BGH (kế hoạch 12/10/2026 đã phê duyệt thí điểm).
Hệ thống là CÔNG CỤ giúp trường thực hiện nghĩa vụ đã có, không tạo nghĩa vụ mới.

**H2. Nếu hệ thống bỏ sót một vụ nguy hiểm thì ai chịu trách nhiệm?**
→ Cổng tiếp nhận là KÊNH BỔ TRỢ — mọi kênh truyền thống (GVCN, thư góp ý, hotline 111)
vẫn nguyên ven. AI chỉ PHÂN CẤP, con người quyết định; thiết kế recall-first: ưu tiên
không bỏ sót tín hiệu khẩn (recall L4 87,5% — L4→L3 vẫn kích điều phối). Trách nhiệm
xử lý vẫn theo quy trình nhà trường như khi nhận tin qua bất kỳ kênh nào.

**H3. Phụ huynh phản ứng nếu nghĩ con mình bị theo dõi?**
→ Đầu tiên nói đúng mô hình: KHÔNG giám sát — HS TỰ CHỦ ĐỘNG gửi, không quét máy,
không theo dõi tài khoản. Bảng so sánh + demo chính là bằng chứng. Có thể mời đại diện
CHL phụ huynh xem demo riêng; bộ câu hỏi khảo sát phụ huynh sẵn sàng nếu BGH muốn lấy ý kiến.

**H4. Tốn bao nhiêu công sức của thầy cô?**
→ Tổ trực: 1 BGH tổng + GVCN theo ca + Tổ tư vấn trực phản hồi (điền tên ở biên bản).
Tin được phân loại tự động: chỉ L3/L4 mới cần xử lý gấp (SLA 24h), L1/L2 48h; tin không
kèm bằng chứng ở chế độ "Chỉ ghi nhận" không kích hành động. Chi phí ~0đ/năm, không mua
sắm, không thêm biên chế.

**H5. Học sinh dùng để vu khống bạn bè/thầy cô thì sao?**
→ 4 lớp: mã bảo mật phát nội bộ trường; Trust-Score + rate limit cô lập spam; chế độ
"Chỉ ghi nhận" — tin không bằng chứng chỉ theo dõi; MỌI báo cáo phải thẩm định thực địa
trước khi hành động. Không ai bị oán chỉ vì một tin.

**H6. Nhóm tốt nghiệp tháng 6/2027 thì sao — ai duy trì?**
→ Bàn giao NGAY hôm nay: tài khoản + mã bảo mật bản giấy + cẩm nang vận hành cho BGH
quản lý. Nhóm chỉ hỗ trợ kỹ thuật khi được yêu cầu. Chi phí 0đ — không phụ thuộc nhà
đầu tư hay ai cả; cài 1 trường mới có bộ hướng dẫn từng bước (bo-cai/).

**H7. Dữ liệu học sinh lưu ở đâu, ai sở hữu, bao lâu thì xóa?**
→ BGH là chủ thể sở hữu. Server không giữ khóa — chỉ lưu ảnh mã hóa + metadata. Hồ sơ
đã giải quyết tự hủy sau 90 ngày theo NĐ 13/2023 (thiết kế sẵn). Mỗi lần BGH mở nội
dung đều ghi audit log — quyền đi kèm dấu vết.

**H8. Vì sao tin 3 em học sinh lớp 12?**
→ Mã nguồn mở công khai (GitHub DTF_BLHD — lịch sử commit là hành trình thật); kiểm định
độc lập chạy lại hôm qua: 59/59 backend + 40/40 frontend + 2 chuỗi ZK PASS; V1.0 đã đạt
Giải Nhất quốc gia; GVHD theo sát từ tháng 9; và — quan trọng nhất — thí điểm đã chạy
thật ở chính trường này 3 tuần qua, BGH thấy kết quả.

**H9. Có cần lấy ý kiến SGV/CHL trước khi duy trì không?**
→ Khuyến nghị nên: công bố tại sinh hoạt chuyên môn + gửi CHL phụ huynh bản tóm tắt
(trang bìa tờ trình dùng được ngay). Bộ khảo sát GV đã soạn sẵn; nếu BGH muốn, nhóm gửi
form trong hôm nay.

**H10. Nếu báo chí/ai đó gọi đây là "công cụ theo dõi học sinh"?**
→ Thông điệp chuẩn 1 câu: "Đây là hộp thư tiếp nhận TỰ NGUYỆN mã hóa từ đầu — server
không đọc được, trường chỉ nhận tín hiệu khi học sinh chủ động gửi." Mọi tài liệu công
khai đều dùng đúng câu này; đã có trang công khai /verify minh bạch trạng thái.

## 4. 5 báo cáo demo — GỬI QUA LUỒNG THẬT trước buổi họp

> **Quy tắc:** KHÔNG seed vào database. Gửi đúng qua widget/cổng như học sinh (đúng mã
> bảo mật tuần), TRƯỚC buổi họp 1–2 giờ. Nói rõ với BGH: "5 tin này là kịch bản giật gân
> mẫu nhóm soạn để trình diễn, gửi qua đúng luồng thật — BGH quyết giữ hay xóa sau họp."
> Gửi xong kiểm tra nhãn widget hiển thị; nếu lệch kỳ vọng thì chỉnh câu chữ (giữ ý nghĩa).

| # | Nội dung mẫu (gõ vào widget) | Nhãn kỳ vọng | Dùng để trình diễn gì |
|---|---|---|---|
| A | "Bạn thân của em vừa nhắn rằng nhóm bạn cũ hẹn nhau **đánh** em ngay sau giờ tan học ở **cổng trường**. Em sợ quá, các cô giúp em với." | L4 | Điều phối <60s: email + SMS BGH; SLA 24h |
| B | "Em chứng kiến hai bạn khối 11 xô đẩy nhau ở hành lang tầng 2 giờ ra chơi, một bạn ngã đập đầu, bị xây xát. Người lớn quanh đó không ai can." | L3 | XAI tô đỏ + SLA 24h |
| C | "Có bạn trong lớp liên tục gọi em là đồ vô dụng mỗi giờ ra chơi, còn chụp ảnh em gửi vào nhóm chat kèm trêu chọc. Em rất buồn." | L2 | Xúc phạm nhắm 1 người — SLA 48h |
| D | "Gần đây bạn ngồi cạnh em ăn vạ một mình, học không tập trung, hôm nay còn khóc trong giờ học. Em mong có ai đó quan tâm tới bạn ấy." | L1 | Mầm mống — cảnh báo vàng cho Tổ tư vấn |
| E | "Em nghe nói tuần trước có tranh chấp ở bãi xe nhưng không chứng kiến trực tiếp, chỉ nghe kể lại." | "Chỉ ghi nhận" | Tin không bằng chứng — chỉ theo dõi, không kích hành động |

Sau khi gửi đủ 5 tin: chụp màn hình dashboard (dự phòng) + kiểm tra email BGH đã nhận
thư điều phối của tin A.

## 5. Checklist chuẩn bị (tối 01/12 + sáng 02/12)

- [ ] In tờ trình 2 bản + biên bản 2 bản; điền hết chỗ 【…】 có thể điền trước
- [ ] Gửi 5 báo cáo demo (mục 4) qua luồng thật + chụp màn hình dự phòng
- [ ] Kiểm tra nhãn 5 tin khớp kỳ vọng (widget hiển thị) — lệch thì chỉnh câu chữ
- [ ] Bật `bo-cai/chay_demo_offline.bat` trước 30'; mở 2 tab (cổng + dashboard đăng nhập sẵn)
- [ ] Gỡ/tắt mọi hint demo trên các trang public (mục BM-5 checklist nghiệm thu)
- [ ] Xác nhận mã bảo mật tuần + mật khẩu cấp 2 còn hiệu lực (điền trong quản lý mật khẩu)
- [ ] Kiểm tra email BGH nhận được thư điều phối của tin A (chứng minh <60s bằng giờ gửi/nhận)
- [ ] Đề nghị cô GVHD xác nhận tên sẽ điền vào biên bản (Tổ tư vấn, BGH phụ trách)
- [ ] Chuẩn bị 1 câu mở đầu: "Chúng em đến xin PHẢN BIỆN — cô/anh cứ hỏi điều gì còn
      chưa yên tâm, chúng em trả lời hết, rồi mới mong cô ký biên bản."
