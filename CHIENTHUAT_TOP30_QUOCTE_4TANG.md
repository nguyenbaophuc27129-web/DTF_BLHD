# STEG-SHIELD 2.0 — CHIẾN THUẬT TOP 30 QUỐC TẾ & KIẾN TRÚC 4 TẦNG HOÀN THIỆN 100%

> **Căn cứ tối cao:**
> 1. Bộ khung phản biện "Gậy ông đập lưng ông" bẻ gãy tư duy bảo thủ của Mentor (23/10).
> 2. Định nghĩa lại "Cảnh báo sớm" bằng bài toán Dữ liệu (Data for Life) — gom nhặt bạo lực trắng từ Bystanders.
> 3. Cam kết 3 KHÔNG bảo vệ tính khả thi (Feasibility) tuyệt đối cho học sinh.
> 4. Toàn bộ mã nguồn đã triển khai thực tế trên cả 4 tầng + 59 backend test + 40 frontend test xanh 100%.

---

## PHẦN 1: BẺ GÃY CÁC NHẬN XÉT "BẢO THỦ" CỦA MENTOR (Kỹ thuật Aikido — Mượn lực đánh lực)

### 1. Mentor nói: "Website trường học sinh không lên chat, không tương tác, lấy đâu ra đầu vào? Dấu form trên website làm gì?"
* **Lỗ hổng của Mentor:** Coi website trường chỉ là trang tin tức (News portal) đọc báo một chiều của người lớn.
* **Cách phản biện không thể cãi:**
  > *"Thưa Ban Giám Khảo, website trường học hiện đại không phải là trang báo tin tức, mà nó tích hợp Cổng học liệu điện tử, Sổ liên lạc điện tử (vnEdu, K12Online, Cổng nộp bài trực tuyến) — nơi học sinh chúng em BẮT BUỘC phải truy cập hàng ngày để xem điểm, nộp bài tập và làm khảo sát.*
  >
  > *Việc giấu form báo cáo phía sau 'Nộp bài tập / Khảo sát' chính là vỏ bọc hoàn hảo nhất. Học sinh truy cập mỗi ngày mà không ai nghi ngờ; kẻ bắt nạt dù đứng nhìn sát màn hình cũng chỉ thấy chúng em đang nộp bài. Người lớn nghĩ học sinh lên mạng xã hội để chat, nhưng khi một đứa trẻ đang bị bạo lực, chính mạng xã hội là nơi chúng bị bao vây và đe dọa. Cổng học tập là nơi an toàn duy nhất mà kẻ xấu không ngờ tới. Lấy đầu vào từ chính luồng công việc học tập hàng ngày là cách ngụy trang tự nhiên nhất."*

### 2. Mentor nói: "Tại sao phải giấu? Làm form ẩn danh là xong. Giấu thì làm sao khai báo được? Có giấu thì lúc xử lý cũng lộ."
* **Lỗ hổng của Mentor:** Không hiểu nỗi sợ bị cưỡng đoạt thiết bị ngay tại hiện trường và hiệu ứng người ngoài cuộc (Bystander effect).
* **Cách phản biện không thể cãi:**
  > *"Thưa BGK, một cái Google Form ẩn danh thông thường KHÔNG THỂ CỨU một học sinh khi kẻ bắt nạt giật điện thoại ngay trên tay lúc đang gõ. Giải pháp của chúng em tích hợp Panic Mode (< 0.1 giây): Dù bằng phím tắt Ctrl+Shift+X hay chạm giữ 3 ngón tay trên điện thoại, màn hình lập tức phủ trang giải Toán, toàn bộ bộ nhớ tạm (Cache/RAM/DOM) bị xóa sạch không còn một dấu vết.*
  >
  > *Thứ hai, form ẩn danh gửi thẳng lên server thì Quản trị viên (IT) của trường vẫn đọc được plaintext. Ở độ tuổi học sinh chúng em, rò rỉ bí mật đồng nghĩa với sụp đổ tâm lý và bị trả thù tàn khốc. Kiến trúc giấu tin Zero-Knowledge đảm bảo ngay cả IT của trường hay Hacker chiếm được server cũng chỉ thấy một kho ảnh phong cảnh/bài tập vô nghĩa. Giấu tin không phải để làm khó nạn nhân, mà để trao cho họ CẢM GIÁC AN TOÀN TUYỆT ĐỐI. Chỉ khi an toàn tuyệt đối, học sinh mới dám mở miệng."*

### 3. Mentor nói: "Mã hóa AES-256 tốn tài nguyên xử lý, thông tin gửi lên tại sao phải bảo mật mức độ cao thế?"
* **Lỗ hổng của Mentor:** Tư duy công nghệ cũ, nghĩ mã hóa là việc nặng nhọc của máy chủ.
* **Cách phản biện không thể cãi:**
  > *"Thưa BGK, công nghệ WebCrypto API hiện đại cho phép mã hóa AES-256-GCM tăng tốc phần cứng ngay trên RAM trình duyệt chỉ trong vài mili-giây (đo bằng chứng 29/11: 2,0 ms — tools/so_lieu_bench.md), tiêu tốn 0 đồng CPU máy chủ và 0 hao pin điện thoại.*
  >
  > *Hơn nữa, thông tin bạo lực học đường (ảnh thương tích, clip nhạy cảm, tin nhắn tống tiền) là Dữ liệu Cá nhân Nhạy cảm được bảo vệ nghiêm ngặt bởi Nghị định 13/2023/NĐ-CP của Chính phủ. Nếu chúng em không mã hóa cấp độ cao mà để rò rỉ, nhà trường sẽ vi phạm pháp luật. Tính năng này chứng minh tính khả thi vững chắc về cả Công nghệ lẫn Pháp lý quốc gia."*

---

## PHẦN 2: ĐỊNH NGHĨA LẠI "CẢNH BÁO SỚM" BẰNG DATA FOR LIFE (Đẳng cấp Quốc tế)

Khi Mentor phản biện: *"Đã nộp bằng chứng thì là sự việc xảy ra rồi, gọi gì là cảnh báo sớm?"*

* **Cách trả lời làm chủ hoàn toàn tiêu chí Data for Life:**
  > *"BGK nói rất đúng, nếu đợi nạn nhân bị đánh chảy máu rồi mới gửi video lên thì đó là 'Giải quyết Hậu quả'. Nhưng STEG-SHIELD 2.0 định nghĩa CẢNH BÁO SỚM theo 2 góc độ đột phá mà các hệ thống khác không có:*
  >
  > *1. **Gom nhặt dữ liệu mầm mống (Data for Life từ Bystanders):** Bạo lực không tự nhiên bùng nổ. Nó bắt đầu bằng những mẩu 'bạo lực trắng': một ánh mắt tẩy chay, một lời nói xấu, một nhóm lập group chat chửi rủa (Cấp độ 1, 2). Nhờ hệ thống ẩn danh tuyệt đối, những 'Người đứng xem' (Bystander) — tức bạn bè cùng lớp — sẽ dám báo cáo những mầm mống này. PhoBERT AI của chúng em sẽ gom các báo cáo nhỏ lẻ này lại.*
  >
  > *2. **Dự báo điểm nóng (School Heatmap):** Khi AI nhận thấy trong 1 tuần qua, có 5 báo cáo ẩn danh từ 5 thiết bị khác nhau cùng nhắc đến từ khóa 'cô lập', 'mỉa mai' nhắm vào bạn A ở lớp 10A1. Hệ thống ngay lập tức bật CẢNH BÁO VÀNG cho giáo viên tâm lý: 'Có dấu hiệu bạo lực tâm lý đám đông đang hình thành tại 10A1'.*
  >
  > *Giáo viên can thiệp, tư vấn ngay từ lúc các bạn mới 'ghét' nhau, ngăn chặn hoàn toàn việc nó leo thang thành vụ đánh nhau vào tuần sau. Đó chính là Cảnh báo sớm! Dùng Dữ liệu của những lời thì thầm để Cứu một sinh mạng."*

---

## PHẦN 3: BẢO VỆ TÍNH KHẢ THI (FEASIBILITY) BẰNG 3 CAM KẾT "KHÔNG"

1. **KHÔNG CẦN CÀI ĐẶT APP:**
   > *"Học sinh sẽ không bao giờ cài 'App chống bạo lực' trên điện thoại vì sợ bạn bè cầm máy thấy sẽ bị trêu chọc và cô lập. Giải pháp là Web-based chạy thẳng trên trình duyệt, nhúng (embed script 3KB) vào website trường trong 5 phút mà không tốn 1 đồng chi phí."*
2. **KHÔNG LƯU TRỮ TRUNG TÂM:**
   > *"Ngân sách trường học hạn hẹp, không thể thuê server bảo mật cao. Bằng cách đẩy việc mã hóa về máy học sinh (Edge Computing) và giấu tin vào ảnh, Server của trường chỉ đóng vai trò 'bưu điện' lưu trữ ảnh bài tập/phong cảnh. Chi phí Cloud siêu rẻ, khả thi nhân rộng ra 10.000 trường học toàn quốc."*
3. **KHÔNG AI BỊ OAN (Chống spam / vu khống):**
   > *"Tích hợp Device Fingerprint ẩn danh (SHA-256 IP + User-Agent + Muối, không lưu IP thô). Thiết bị nào spam báo cáo giả, điểm Trust-Score tự động giảm, AI ném báo cáo vào 'Shadow-ban' (cô lập tàng hình) mà không làm phiền hệ thống nhà trường."*

---

## PHẦN 4: BẢN ĐỒ KIẾN TRÚC 4 TẦNG (ĐÃ CODE XONG 100%)

| Tầng | Tên tầng | Nhiệm vụ cốt lõi | Hiện trạng mã nguồn |
|---|---|---|---|
| **TẦNG 1** | **GIAO DIỆN NGỤY TRANG (Client-Side)** | Nhúng `embed.js` 3KB; Cổng ẩn giữ 3s; Vỏ bọc bài tập Toán/Văn; **Panic Mode <0.1s (Ctrl+Shift+X & Chạm giữ 3 ngón)** | `frontend/components/panic/PanicProvider.tsx`<br>`frontend/components/HiddenPortal.tsx`<br>`frontend/public/embed.js` |
| **TẦNG 2** | **ĐÓNG GÓI & BẢO MẬT (Security Pipeline)** | WebCrypto AES-256-GCM trên RAM; Giấu tin LSB vào ảnh cover; SHA-256 đóng gói bằng chứng pháp lý (NĐ 13/2023); **Ghi âm bằng chứng 20s (16kbps mono)**; **Ô liên hệ tự nguyện** | `frontend/components/EvidenceUploader.tsx`<br>`frontend/lib/crypto.ts`<br>`frontend/lib/stego.ts` |
| **TẦNG 3** | **MÁY CHỦ "MÙ" & AI (Backend & AI Engine)** | Server Zero-Knowledge; PhoBERT fine-tuned F1 0.7453; **School Heatmap & AI Early Warning Radar (gom nhặt tín hiệu bạo lực trắng C1-2)**; **Device Fingerprint + Trust-Score Shadow-ban** | `backend/app/services/trust.py`<br>`backend/app/main.py`<br>`frontend/app/dashboard/stats/page.tsx`<br>`frontend/app/dashboard/page.tsx` |
| **TẦNG 4** | **ĐIỀU PHỐI & CAN THIỆP (School Dashboard)** | Phân quyền RBAC; Giải mã client-side; **XAI tô đỏ từ khóa rủi ro**; **Kịch bản Can thiệp Trắng (AI Intervention Scripts độ lộ 0–1)**; **Onboarding trường mới + QR động 30 phút** | `frontend/app/dashboard/reports/[id]/page.tsx`<br>`frontend/app/onboarding/page.tsx`<br>`frontend/lib/highlight.ts` |

---

## PHẦN 5: CÂU CHỐT HẠ KẾT THÚC BÀI THUYẾT TRÌNH (TẠO CẢM XÚC MẠNH)

> *"Thưa Ban giám khảo, những phần mềm truyền thống được tạo ra bởi người lớn, dưới góc nhìn quản lý của người lớn. Nhưng chúng em là học sinh, chúng em đang sống trong thế giới đó mỗi ngày.*
>
> *Chúng em biết rằng, một đứa trẻ đang bị bạo lực sẽ không bao giờ đứng ra điền tên mình vào một cái form bình thường để rồi ngày mai bị chặn đánh ở cổng trường.*
>
> *STEG-SHIELD 2.0 có thể phức tạp về mặt công nghệ với Zero-Knowledge hay LSB, nhưng mục đích cuối cùng của nó vô cùng đơn giản: **Trao cho một học sinh đang tuyệt vọng một 'Quyền năng tàng hình' để kêu cứu mà không bao giờ bị phát hiện.** Đó là giá trị của Dữ liệu vì Cuộc sống (Data for Life), và chúng em tin tính khả thi của nó bắt đầu từ chính sự thấu hiểu này!"*
