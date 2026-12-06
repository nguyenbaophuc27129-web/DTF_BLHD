# STEG-SHIELD — Tuân thủ pháp lý quốc tế (GDPR · COPPA) + pháp luật Việt Nam

> Tài liệu bổ trợ `SECURITY_MODEL.md` — dùng khi giám khảo quốc tế / đối tác hỏi
> "hệ thống này tuân thủ chuẩn nào?". Mọi trích dẫn điều luật đi kèm **cơ chế kỹ
> thuật thực tế đang chạy**, không phải cam kết trên giấy.

---

## 1. GDPR (EU 2016/679) — ánh xạ điều luật ↔ cơ chế

| Điều GDPR | Yêu cầu | Cơ chế STEG-SHIELD (đang chạy) |
|---|---|---|
| **Art. 5(1)(c)** — data minimization | chỉ thu thập dữ liệu tối thiểu | Không tài khoản, không email, không SĐT, không IP thô (chỉ `ip_hash` SHA-256 có salt, dùng chống spam). Nội dung báo cáo = 1 ảnh stego duy nhất; server giữ **metadata tối thiểu**: cấp độ sơ bộ, số mục bằng chứng, thời gian. |
| **Art. 5(1)(f)** — integrity & confidentiality | bảo mật dữ liệu | AES-256-GCM mã hóa **trên thiết bị học sinh**; server không bao giờ thấy bản rõ (Zero-Knowledge, xem `SECURITY_MODEL.md` §1–2). |
| **Art. 17** — right to erasure | xóa dữ liệu khi yêu cầu | Vòng đời dữ liệu: hồ sơ Resolved → **tự hủy 90 ngày** (thiết kế sẵn theo NĐ 13/2023). Khóa AES per-trường: mã bảo mật bị thu hồi/đổi = toàn bộ dữ liệu cũ **vô nghĩa vĩnh viễn** ngay cả khi file ảnh còn sót — xóa "mềm" bằng mật mã học, không phụ thuộc thao tác xóa file. |
| **Art. 25** — data protection by design & by default | bảo vệ từ khâu thiết kế | Toàn bộ kiến trúc sinh từ nguyên tắc ZK: server không có cột plaintext trong DB (`reports` chỉ có `storage_path`, `image_sha256`, cấp độ, trạng thái) — không phải "giấu dữ liệu tốt", mà là **không có dữ liệu để lộ**. |
| **Art. 32** — security of processing | mã hóa phù hợp | AES-256-GCM (chuẩn NIST) + PBKDF2-HMAC-SHA256 **150.000 vòng** (103 ms/khóa) + private bucket, signed URL 10 phút, mỗi lần cấp URL ghi audit log. |
| **Art. 6/8** — cơ sở pháp lý, trẻ em < 16 | consent | Mô hình **không thu thập**: học sinh tự chủ động gửi; mọi thông tin định danh (tùy chọn liên hệ) là **tự nguyện do học sinh nhập và mã hóa client-side trước khi rời máy** — server không thể đọc, tương đương "phong bì niêm phong". |

**Câu trả lời 30 giây khi bị hỏi:** "GDPR yêu cầu minimize, protect-by-design,
right-to-erasure. STEG-SHIELD đáp ứng bằng cách **không thu thập dữ liệu cá
nhân nào ở server** — dữ liệu nhạy cảm chỉ tồn tại trong ảnh đã mã hóa mà chính
server không có khóa để mở; xóa bằng cách thu hồi mã (dữ liệu chết tức thì) và
tự hủy 90 ngày."

## 2. COPPA (US 15 U.S.C. §6501) — lộ trình "không thu thập"

COPPA ràng buộc nhà điều hành dịch vụ **trực tuyến hướng đến trẻ em < 13** khi
*thu thập* thông tin cá nhân của trẻ. STEG-SHIELD đặt mình vào lộ trình an toàn
nhất — **không thu thập**:

- **Không account/token học sinh** — không tên, email, ngày sinh, số điện thoại.
- **Không IP thô** — chỉ hash SHA-256 salt theo ngày, không thể theo dõi xuyên ngày.
- Nội dung tin nhắn/ảnh/ghi âm: mã hóa **trên thiết bị** trước khi rời máy; nhà
  điều hành (server) **không có khả năng truy cập** nội dung — COPPA chỉ áp
  dụng cho thông tin mà nhà điều hành có thể đọc.
- Điều duy nhất server "biết": ảnh stego + metadata điều phối — tương đương một
  lá thư niêm phong mà bưu cục chỉ cân, đếm và chuyển đúng địa chỉ trường.

> Trung thực: nếu trường bật tính năng "liên hệ tự nguyện", nội dung ô liên hệ
> do học sinh tự nhập — vẫn mã hóa client-side, chỉ BGH giải mã. COPPA xem xét
> ở cấp nhà điều hành: hệ thống không thiết kế để thu thập.

## 3. Khung chuẩn khác

| Chuẩn | Áp dụng |
|---|---|
| **UNCRC General Comment No. 25 (2021)** | Quyền riêng tư + bảo vệ trẻ em trong môi trường số: hệ thống cho trẻ gửi tín hiệu **mà không phải trả giá bằng dữ liệu cá nhân** — đúng tinh thần "sự hỗ trợ không được đi kèm rủi ro giám sát". |
| **ISO/IEC 27001 (tham chiếu)** | Audit log toàn thao tác nhạy cảm (login/view/analyze/update_status/submit), xoay khóa có checklist (`SECURITY_MODEL.md` §7). |

## 4. Pháp luật Việt Nam

| Văn bản | Điều liên quan | STEG-SHIELD đáp ứng |
|---|---|---|
| **NĐ 13/2023/NĐ-CP** (bảo vệ dữ liệu cá nhân) | nguyên tắc tối thiểu hóa, bảo vệ tại nguồn, hủy dữ liệu | Mã hóa tại máy học sinh = bảo vệ **tại nguồn**; tự hủy 90 ngày sau Resolved; không chuyển dữ liệu ra nước ngoài. |
| **Luật Trẻ em 2016** (Đ. 50, 54) | bảo vệ trẻ trên không gian mạng | Kênh tiếp nhận tín hiệu nguy cơ cho trẻ, không tạo thêm dữ liệu trẻ. |
| **NĐ 80/2017/NĐ-CP** | môi trường giáo dục trực tuyến an toàn, lành mạnh | Cổng ngụy trang trong cổng học tập sẵn có của trường — không thêm app, không theo dõi thiết bị. |
| **Luật GDTĐ 2023** (hiệu lực 01/07/2025) | phòng chống bạo lực học đường, kênh tiếp nhận | Cổng chính là **kênh tiếp nhận tin báo BVLHĐ** — công cụ giúp trường thực hiện nghĩa vụ đã có, không tạo nghĩa vụ mới. |

## 5. Sơ đồ luồng Cấp 4 — kịch bản "bị giật máy"

Tình huống thi: học sinh vừa gửi báo cáo Cấp 4 (bạo lực vật lý sắp xảy ra),
điện thoại bị giật tại chỗ. Kẻ giật máy thấy gì? Hệ thống làm gì?

```mermaid
sequenceDiagram
    participant HS as Học sinh (điện thoại)
    participant SRV as Server (không có khóa)
    participant BGH as Ban giám hiệu
    participant SO as Sở GDĐT
    participant CA as Công an

    Note over HS: T+0s — Widget mã hóa AES-256-GCM<br/>TRÊN MÁY, giấu LSB vào ảnh bài tập
    HS->>SRV: POST ảnh stego + challenge + SHA-256
    SRV->>SRV: xác minh (không giải mã) — dưới 1s
    SRV->>BGH: T+dưới 15s dispatch L4 đa điểm<br/>(email + SMS, thực tế dưới 5s)
    Note over SRV: DB chỉ có ảnh + metadata.<br/>KHÔNG có cột plaintext.

    Note over HS: T+Xs — KẺ GIẬT MÁY<br/>màn hình đã panic-mode = bài tập Toán<br/>session + key AES đã xóa sạch khỏi RAM
    Note over SRV,CA: Kẻ tìm trong máy: chỉ thấy ảnh bài tập<br/>vô nghĩa khi không có mã bảo mật trường.<br/>Không có tài khoản HS để truy vết ngược.

    BGH->>BGH: SLA 2h — xác nhận hành động đầu tiên
    alt quá hạn SLA
        SRV->>SO: Time-Lock Escrow TỰ báo<br/>(chống ém nhẹm, không cần ai bấm)
    end
    BGH->>BGH: giải mã bằng mã bảo mật trường<br/>→ nội dung + XAI tô đỏ từ khóa
    BGH->>CA: nguy hiểm tính mạng → bàn giao:<br/>ảnh stego nguyên vẹn (SHA-256 khớp biên nhận)<br/>+ metadata thời gian — chuỗi chứng cứ
    CA->>CA: xác minh hash = ảnh không bị sửa<br/>từ giây gửi đến giây bàn giao
    Note over BGH,SO: Hồ sơ Resolved + 90 ngày → tự hủy (NĐ 13/2023)
```

**3 điểm chốt khi trình bày sơ đồ:**

1. **Giật máy = vô nghĩa:** kẻ giật máy giữ được thiết bị cũng chỉ giữ được một
   "hộp khóa mà chìa khóa nằm ở trường". Panic mode đã xóa key AES khỏi RAM
   trước khi mã hóa; report đã rời máy ngay tại T+0.
2. **Không ai truy vết được học sinh từ server:** không tài khoản, không IP thô,
   không định danh — trừ khi học sinh **tự nguyện** để lại liên hệ (được mã hóa).
3. **Chuỗi chứng cứ đạt chuẩn:** SHA-256 biên nhận cho học sinh = chính hash
   BGH/Công an dùng xác minh ảnh nguyên vẹn — một con số, hai vai trò.

## 6. Giới hạn trung thực (khớp `SECURITY_MODEL.md` §6)

- GDPR/COPPA được **ánh xạ thiết kế**, chưa có chứng nhận độc lập — kế hoạch:
  mời đơn vị kiểm định sau pilot (ghi trong lộ trình).
- Metadata cấp độ/tần suất vẫn lộ pattern ở mức BGH/Sở — đã giảm thiểu bằng
  việc Sở chỉ xem bảng tổng hợp, không xem phiếu từng trường.
- "Không thu thập" của COPPA phụ thuộc kỷ luật vận hành: KHÔNG thêm form hỏi
  tên/định danh học sinh trong tương lai mà không rà soát lại tài liệu này.
