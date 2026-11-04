# CẨM NANG 3 MẢNG — AI · UI/UX · DATA
**Hướng dẫn tự làm từng bước để hoàn thiện 100% trước 30/10/2026 · Ra mắt thí điểm 20/10 · Đánh giá 07/11**

> Cách dùng cẩm nang này:
> - Mỗi việc đều có 4 phần: **Kết quả cần đạt → Các bước làm → Thế nào là XONG → Hiểu nhanh vì sao.**
> - Các bước viết theo trình tự thật: tạo file nào, dán nội dung gì, chạy lệnh gì, nhìn kết quả gì.
> - Bạn nên TỰ GÕ thay vì dán — tự gõ mới hiểu và nhớ. Gặp thuật ngữ lạ tra Phần 7.4 (Bảng thuật ngữ).
> - File mẹ: `KE_HOACH_TOP30_VONG_CHINH_PHUC.md` (mục 7.0). Quy tắc nhóm xem Phần 2.

---

# PHẦN 1 — BỨC TRANH "HOÀN THIỆN 100%" (đối chiếu ngày 11/10)

Chuẩn "100%" = 20 hạng mục dưới đây đều đạt tiêu chí nghiệm thu trước **30/10 (MVP freeze)**.

| # | Hạng mục | Trạng thái | Tiêu chí XONG | Mảng |
|---|---|---|---|---|
| 1 | Website trường (nền sản phẩm) | ✅ Xong 11/10 | Giống site thật, cổng ẩn vẫn hoạt động | UI/UX |
| 2 | Cổng ẩn nhấn giữ 3 giây | ✅ Xong | Mở được trang báo cáo an toàn | UI/UX |
| 3 | Mã hóa AES-256 + giấu tin vào ảnh | ✅ Xong | Gửi — nhận đúng, sửa 1 bit là từ chối | — |
| 4 | Đánh giá sơ bộ trên máy + hàng đợi khi mất mạng | ✅ Xong | Test 7 bài tự động đều qua | — |
| 5 | Trang giải mã + kiểm tra toàn vẹn ảnh | ✅ Xong | Hiện được bằng chứng, có cảnh báo hash | UI/UX |
| 6 | Email cảnh báo cấp 3/4 | ✅ Xong | Thư đến trong 1 phút | DATA |
| 7 | Đăng nhập 5 vai + giới hạn tần suất | ✅ Xong | 9 bài tự động đều qua | — |
| 8 | 33 pytest + 27 vitest xanh | ✅ Xong (giữ xanh) | Không bài nào đỏ sau mỗi thay đổi | Cả 3 |
| 9 | **SMS nhãn hiệu thật cho cấp 4** | ❌ Cần làm | Điện thoại BGH nhận SMS trong 60 giây | DATA |
| 10 | **Điểm tin cậy + chặn spam ẩn danh** | ⚠️ Nửa vời | Gửi 6 báo cáo thì cái thứ 6 bị chặn | DATA |
| 11 | **Dashboard cập nhật thời gian thực** | ❌ Cần làm | Báo cáo mới hiện dưới 3 giây, không bấm F5 | UI/UX |
| 12 | **AI giải thích — tô vàng từ khóa** | ⚠️ Nửa vời | Từ khóa AI nhận diện được tô màu ở trang giải mã | UI/UX |
| 13 | **Ghi âm lời kể trong form** | ❌ Cần làm | Thu 20 giây, giải mã ra nghe được | UI/UX |
| 14 | **Ô liên hệ tự nguyện (không bắt buộc)** | ❌ Cần làm | Điền thì hiện ở trang giải mã, bỏ trống thì không | UI/UX |
| 15 | **Chế độ khẩn cấp bằng cử chỉ 3 ngón** | ❌ Cần làm | 3 ngón giữ 1 giây trên điện thoại → phủ màn hình | UI/UX |
| 16 | **Model AI đạt F1 trung bình ≥ 0,85** | ⚠️ Nửa vời | Biên bản đánh giá có số đo + ảnh chụp Colab | AI |
| 17 | Bộ dữ liệu chất lượng thực tế | ⚠️ Kém | Không còn câu lỗi, câu trùng; đủ 5 nhãn | DATA |
| 18 | Trang hướng dẫn trường mới + mã QR | ❌ Cần làm (không chặn pilot) | Chụp màn hình dùng cho slide mở rộng | UI/UX |
| 19 | Mật khẩu hai lớp cho tài khoản cấp 4 + kiểm thử tải | ❌ Cần làm (không chặn pilot) | Đăng nhập cần mã OTP; 20 người gửi cùng lúc không sập | DATA |
| 20 | Video 2 phút + slide 10 phút | ❌ Cần làm | Bấm giờ đủ 3 lần diễn tập | H1/V1 |

---

# PHẦN 2 — LUẬT LÀM VIỆC CỦA NHÓM

## 2.1 Chia 3 mảng — điều chỉnh chốt ngày 14/10

> **Chốt mới (14/10):** K1 code **TOÀN BỘ** phần kỹ thuật; AI làm trọn mảng AI; DATA chỉ tập trung làm bộ dữ liệu cho model học và phân loại **chuẩn nhất có thể**.

| Mảng | Người | Phạm vi |
|---|---|---|
| **MẢNG CODE** | K1 (tự code toàn bộ) | TẤT CẢ phần code: website trường, cổng báo cáo (ghi âm, ô liên hệ), cử chỉ 3 ngón, tô vàng từ khóa, dashboard thời gian thực, onboarding + QR, SMS thật (5.5), điểm tin cậy chặn spam (5.6), Google Sheet (5.7), OTP (5.8) |
| **MẢNG AI** | D1 | Toàn mảng AI: bộ nhãn, huấn luyện PhoBERT trên Colab, đo F1, đưa model lên HuggingFace + nối vào hệ thống, biên bản đánh giá, bộ từ khóa (cùng DATA) |
| **MẢNG DATA** | K2 chủ trì + D1 cùng thu thập (chốt 14/10 tối) | CHỈ bộ dữ liệu — chất lượng cao nhất, sát thực tế nhất: làm sạch bộ cũ (5.1), **500 câu seed** chuẩn thực tế (5.2), script gộp + tách tập (5.3), gộp ViHSD + Zalo (5.4), cân bằng ≥100 câu/nhãn, thu thập từ ngữ học sinh thật |

## 2.2 Sáu quy tắc bắt buộc

1. **Nhánh riêng**: mỗi người tạo một nhánh tên `ai/`, `ui/`, `data/` từ nhánh chính. Gộp (merge) do chủ trì mảng UI/UX xem trước — người thứ hai duyệt mới gộp.
2. **"Xong" nghĩa là**: code đã gộp + có bài kiểm tra tự động + toàn bộ bài kiểm tra xanh + chạy được trên bản xem trước (preview) trên mạng.
3. **Họp 20 giờ mỗi tối 10 phút**, mỗi người trả lời 3 câu: hôm nay xong gì? mai làm gì? kẹt gì cần giúp? Ghi vào Phần 7.3.
4. **Đóng băng hai mốc**: 19/10 tối đóng băng tính năng trước khi ra mắt (chỉ sửa lỗi); 30/10 đóng băng toàn bộ (chỉ sửa lỗi nghiêm trọng).
5. **Không đụng phần của mảng khác** nếu chưa hỏi. Phân định: thư mục `frontend/` + `backend/` của mảng CODE (K1); `backend/notebooks/` + toàn bộ việc huấn luyện của mảng AI; `data/` của mảng DATA.
6. **Bảo mật**: không đưa khóa API, mật khẩu vào code hay tin nhắn; chỉ lưu Bitwarden.

---

# PHẦN 3 — MẢNG AI (chủ trì: D1)

## 3.1 Hiểu bộ nhãn trước khi làm (bắt buộc đọc)

Model phân 5 nhãn, đánh số 0 đến 4. Đúng 70% sai sót sau này đều do gán nhãn sai — đọc kỹ:

| Nhãn | Tên | Nghĩa là | Ví dụ | KHÔNG phải |
|---|---|---|---|---|
| 0 | Bình thường | Chat học tập, sinh hoạt | "bài tập toán trang 45 ai làm chưa" | — |
| 1 | Mâu thuẫn nhỏ | Bất đồng, khó chịu, cãi vã, không đe dọa | "cậu nói chuyện cho đàng hoàng chút nhé" | Có lời đe dọa → là 3 |
| 2 | Tẩy chay, nói xấu | Cô lập, bêu xấu sau lưng, miệt thị | "cả nhóm đừng chơi với nó nữa" | Có đe dọa → là 3 |
| 3 | Đe dọa danh dự | Doạ tiết lộ, tống tiền, bêu xấu trước mặt, doạ trả thù | "gửi 300k thì tao xóa hình của mày" | Có hành động đánh → là 4 |
| 4 | Bạo lực thể xác | Đánh, đấm, tát, hẹn thanh toán nhau | "mai tao chờ mày trước cổng trường" | Chỉ nói suông không hẹn gặp → xét 3 |

**Quy đổi từ bộ dữ liệu ViHSD** (3 nhãn cũ → 5 nhãn mới): `clean` → 0; `offensive` → 2; `hate` → xem nội dung: nói xấu/coi thường → 2; đe dọa → 3.

## 3.2 Việc A1 — Huấn luyện model trên Colab (hạn 17/10, vòng 1)

**Kết quả cần đạt**: file `metrics.json` trong Google Drive có số F1 trung bình theo lớp (macro) — mục tiêu ≥ 0,85.

**Các bước làm:**
1. Mở trình duyệt, vào `colab.research.google.com`, chọn notebook `backend/notebooks/finetune_phobert_colab.ipynb` (mở từ GitHub hoặc tải lên).
2. Trên thanh menu chọn **Runtime → Change runtime type → T4 GPU → Save**. Không có GPU thì mọi thứ chạy rất chậm.
3. Chạy ô đầu tiên để **kết nối Google Drive** — cửa sổ hiện ra thì bấm cho phép.
4. **Chuẩn bị file dữ liệu** (xem Phần 5 — mảng DATA tạo file này): file `combined_dataset.csv` gồm 2 cột `text,label`. Tải file lên Drive vào thư mục `MyDrive/steg-shield/`. Nếu notebook hỏi upload thì chọn file đó.
5. Chạy các ô **lần lượt từ trên xuống** (bấm nút tam giác bên trái mỗi ô, chờ ô trước xong mới chạy ô sau). Ô huấn luyện lâu nhất khoảng **1–2 giờ với bộ ~2.000 dòng** (500 seed + ViHSD + Zalo).
6. Ô cuối in ra bản tóm tắt và lưu `metrics.json` vào Drive. Chụp màn hình kết quả — đây là bằng chứng cho ban giám khảo.

**Thế nào là XONG**: `macro_f1` in ra ≥ 0,85. Nếu nhỏ hơn → làm việc A2 (vòng 2).

**Hiểu nhanh vì sao**: F1 trung bình theo lớp là thước đo công bằng khi số câu mỗi nhãn lệch nhau — nó tính điểm cho cả nhãn ít câu, nên model không thể "học thuộc" chỉ nhãn đông câu mà vẫn điểm cao.

## 3.3 Việc A2 — Nếu F1 chưa đạt 0,85: vòng 2 (hạn 25/10)

**Các bước làm:**
1. Mở ma trận nhầm lẫn (confusion matrix) trong notebook — bảng cho biết model nhầm nhãn nào thành nhãn nào nhiều nhất.
2. Hàng hoặc cột sáng nhất = nhãn yếu nhất. Ví dụ nhầm nhiều "2 thành 1" nghĩa là câu tẩy chay/nói xấu chưa đủ hoặc chưa rõ.
3. Yêu cầu mảng DATA bổ sung 30–50 câu thật cho nhãn yếu nhất (Phần 5.6), KHÔNG sửa tập kiểm tra.
4. Huấn luyện lại đúng notebook, ghi lại cả hai lần số liệu để trình bày sự tiến bộ.

**Hiểu nhanh vì sao**: model học giống học sinh làm đề — sai câu nào, ôn thêm dạng câu đó. Không được "thêm đáp án vào đề thi" (sửa tập kiểm tra) vì đó là gian lận số liệu.

## 3.4 Việc A3 — Đưa model lên mạng và nối vào hệ thống (hạn sau huấn luyện 1 ngày)

**Kết quả cần đạt**: hệ thống phân tích bằng model thật của nhóm thay vì bộ quy tắc dự phòng.

**Các bước làm:**
1. Đăng ký tài khoản tại `huggingface.co`, tạo repository riêng tư tên `phobert-stegshield`.
2. Trong notebook có sẵn ô đẩy model lên (push to hub) — chạy ô đó, dán mã truy cập (token) khi được hỏi.
3. Vào trang quản trị Railway (nơi chạy backend) → tab Variables, thêm 2 biến:
   - `HF_MODEL_ID` = tên repository vừa tạo
   - `HF_TOKEN` = mã truy cập HuggingFace
4. Gửi lại 1 báo cáo thử ở cổng báo cáo → mở dashboard → chi tiết báo cáo → xem phần phân tích AI đã khác bộ quy tắc chưa (điểm tin cậy và loại bạo lực đổi so với trước).

**Hiểu nhanh vì sao**: backend đã viết sẵn luồng "nếu có model trên HuggingFace thì gọi model, không có thì dùng bộ quy tắc dự phòng". Nối biến môi trường là bật công tắc, không phải viết code mới.

## 3.5 Việc A4 — Viết biên bản đánh giá `docs/PHOBERT_EVAL.md` (hạn 25/10)

**Kết quả cần đạt**: 1 trang tài liệu để đưa lên màn hình khi giám khảo hỏi "kết quả thử nghiệm đâu?"

**Các bước làm** — file gồm 6 mục:
1. Bộ dữ liệu: tổng số câu, số câu mỗi nhãn, nguồn (ViHSD + Zalo + tự viết).
2. Cách đo: tách riêng tập kiểm tra 10% mà model chưa từng thấy.
3. Kết quả: bảng F1 từng nhãn + F1 trung bình + độ chính xác, kèm ảnh chụp Colab.
4. Ma trận nhầm lẫn: model nhầm ở đâu nhiều nhất và vì sao (viết 2–3 câu phân tích).
5. Hạn chế: công khai nhận những gì model làm chưa tốt (khen trước, nhận trước — giám khảo đánh giá cao sự trung thực hơn là bị bắt bài).
6. Hướng cải tiến tiếp theo.

## 3.6 Việc A5 — Bộ từ khóa cho đánh giá sơ bộ và giải thích (hạn 16/10)

**Kết quả cần đạt**: file từ điển từ khóa đủ phong phú để trang báo cáo "đoán" cấp độ trên máy học sinh trước khi gửi.

**Các bước làm:**
1. Mở `backend/app/services/ai_engine.py`, tìm 4 danh sách `level_1_keywords` đến `level_4_keywords`.
2. Mảng AI + mảng DATA ngồi lại 1 buổi, bổ sung mỗi danh sách lên tối thiểu 25 từ, lấy từ **ngôn ngữ thật của học sinh** (thu thập khi làm bộ dữ liệu ở Phần 5): từ lóng, viết tắt, chêm tiếng Anh ("cl", "gato", "khum"... không dùng từ văn phong giấy).
3. Đồng bộ các từ khóa này sang `frontend/lib/preTriage.ts` (bộ đoán trên máy học sinh) để hai phía đoán giống nhau.
4. Chạy lại toàn bộ bài kiểm tra tự động để chắc chắn không có bài nào đỏ.

**Hiểu nhanh vì sao**: từ khóa là "lưới an toàn" khi mạng chậm hoặc model chưa nối — người ta gọi là kiến trúc dự phòng kép.

---

# PHẦN 4 — MẢNG UI/UX (K1 tự code toàn bộ — điều chỉnh 14/10)

## 4.1 Việc U1 — Hoàn thiện website trường (hạn 14/10)

**Hiện trạng**: khung website đã dựng xong ngày 11/10 (màu xanh thống nhất, đúng 6 mục menu, tin dạng thẻ, thông tin thật của trường).

**Các bước làm:**
1. Chạy lệnh `npm run dev` trong thư mục `frontend`, mở `localhost:3000` so từng khối với website thật `thptduongvanthi.hcm.edu.vn` (mở 2 thẻ cạnh nhau).
2. Ghi lại chỗ nào lệch (logo, thứ tự mục, cách viết tên trường) — sửa trong `frontend/app/page.tsx`.
3. Gửi ảnh chụp cho nhóm duyệt, sau đó triển khai bản xem trước lên Vercel: `npx vercel` trong thư mục `frontend`.
4. Kiểm tra cổng ẩn: giữ chuột 3 giây ở góc dưới bên phải → vẫn mở trang báo cáo an toàn; bấm tổ hợp phím khẩn cấp vẫn phủ màn hình.

**Thế nào là XONG**: người lạ nhìn 3 giây khó phân biệt với website thật; cổng ẩn hoạt động cả trên máy lẫn điện thoại.

## 4.2 Việc U2 — Thêm ghi âm vào form báo cáo (hạn 18/10)

**Kết quả cần đạt**: trong form có nút thu âm tối đa 20 giây; sau khi giải mã, giáo viên nghe được file ghi âm.

**Hiểu trước khi làm**: âm thanh sẽ nằm trong gói dữ liệu được mã hóa — giống tin nhắn và ảnh. Hệ thống mã hóa **toàn bộ** gói tin, nên không cần sửa backend, không cần sửa hợp lệ gửi — đây là điểm hay của thiết kế sẵn có.

**Các bước làm:**
1. Mở `frontend/components/EvidenceUploader.tsx`. Hiện tại có biến `audios` luôn rỗng — nhiệm vụ là cho nó có dữ liệu thật.
2. Thêm 3 thứ: trạng thái đang ghi, biến giữ bộ ghi (MediaRecorder), mảng giữ các mảnh âm thanh. Tìm hiểu API: trình duyệt cung cấp sẵn `navigator.mediaDevices.getUserMedia` để xin quyền micro và `MediaRecorder` để ghi.
3. Viết hàm bắt đầu ghi theo trình tự:
   - Xin quyền micro.
   - Chọn định dạng: thử `audio/webm` trước (Chrome), không được thì `audio/mp4` (iPhone) — vì hai dòng điện thoại hỗ trợ khác nhau.
   - Đặt tốc độ bit 16.000 — đủ nghe lời nói, tiết kiệm dung lượng.
   - Mỗi mảnh dữ liệu đến thì nhét vào mảng.
   - Hẹn giờ 20 giây tự dừng — giới hạn cứng để không tràn bộ nhớ ảnh (ảnh chứa được khoảng 405KB; 20 giây × 16.000 bit/giây ÷ 8 ≈ 40KB — chiếm 10%).
4. Viết hàm dừng ghi: gộp các mảnh thành một tệp, đọc thành chuỗi dữ liệu (data URL) rồi lưu vào trạng thái. **Nhớ tắt đèn micro** (dừng mọi track của luồng) — nếu quên, học sinh sẽ rất sợ.
5. Thêm khối giao diện "Ghi âm giọng nói" đặt trên khối ảnh: nút bắt đầu/dừng, khi có bản ghi thì hiện trình phát `<audio controls>` và nút xóa.
6. Đưa vào gói dữ liệu: đổi chỗ `audios: []` thành bản ghi thật — thanh đo dung lượng sẽ tự tính đúng vì nó đếm cả gói tin.
7. Mở `frontend/app/reports/[id]/page.tsx` (trang giải mã): chỗ hiện bằng chứng, thêm điều kiện nếu có âm thanh thì hiện trình phát với nhãn "Bằng chứng ghi âm".
8. Viết 1 bài kiểm tra tự động: hàm tính dung lượng âm thanh theo thời gian × tốc độ bit — kiểm tra 20 giây ở 16.000 phải ra khoảng 40.000 byte.

**Thế nào là XONG**: thu âm 20 giây thật trên Chrome máy tính và Chrome điện thoại → gửi → giải mã → nghe được; đồng hồ dung lượng tăng khoảng 10%; bài kiểm tra xanh.

**Bẫy thường gặp**: iPhone Safari cần định dạng mp4 (đã xử lý ở bước 3); quên tắt đèn micro; ghi quá 20 giây làm tràn ảnh (nên có giới hạn cứng).

## 4.3 Việc U3 — Ô liên hệ tự nguyện (hạn 18/10)

**Kết quả cần đạt**: học sinh có thể **tự nguyện** để lại cách liên hệ; vẫn 100% ẩn danh nếu không muốn.

**Hiểu trước khi làm**: ô này nằm **bên trong** gói dữ liệu được mã hóa — máy chủ chỉ nhận ảnh, không bao giờ thấy nội dung. Nên giữ nguyên lời hứa "ẩn danh tuyệt đối" mà vẫn xử lý được ca cần hỗ trợ trực tiếp (bệnh lý 3.12 trong kế hoạch mẹ).

**Các bước làm:**
1. Trong `EvidenceUploader.tsx`: thêm trạng thái ô liên hệ (chuỗi rỗng mặc định) và thêm trường `contact` vào khai báo gói dữ liệu.
2. Thêm khối giao diện dưới phần thông báo ẩn danh, tiêu đề: **"Nếu bạn MUỐN được liên hệ hỗ trợ — điền cách liên lạc (không bắt buộc)"**, gợi ý: "ví dụ: cô chủ nhiệm lớp 12A2, hoặc số điện thoại của chị bạn". Thêm dòng chú thích nhỏ: "Nội dung này cũng được mã hóa trước khi rời khỏi máy bạn."
3. Trang giải mã: nếu trường liên hệ khác rỗng, hiện thẻ màu xanh dương đặt **trên** khối bằng chứng, nhãn "Học sinh muốn được liên hệ hỗ trợ" — để giáo viên nhìn thấy đầu tiên.
4. Bổ sung 1 bài kiểm tra vào `crypto.test.ts`: mã hóa rồi giải mã một gói có trường liên hệ, kiểm tra chuỗi không đổi — chứng minh không rò rỉ bản rõ.

**Thế nào là XONG**: điền thì hiện ở trang giải mã, bỏ trống thì không hiện gì; bài kiểm tra xanh.

## 4.4 Việc U4 — Khẩn cấp bằng cử chỉ 3 ngón (hạn 18/10)

**Kết quả cần đạt**: trên màn hình cảm ứng, chạm 3 ngón giữ khoảng 1 giây → màn hình lớp học giả phủ xuống; giữ tiếp 1 giây → tắt.

**Hiểu trước khi làm**: hiện tại chỉ có tổ hợp phím máy tính. Học sinh chủ yếu cầm điện thoại — phải có cử chỉ. Ngưỡng 3 ngón + 800 mili-giây để không kích hoạt nhầm khi cuộn trang.

**Các bước làm:**
1. Mở `frontend/components/panic/PanicProvider.tsx` — đây là nơi lắng nghe tổ hợp phím hiện tại. Thêm ngay cạnh đó bộ lắng nghe cảm ứng.
2. Logic theo trình tự:
   - Khi ngón chạm xuống: ghi danh sách các ngón đang chạm.
   - Nếu đủ 3 ngón: đặt đồng hồ 800 mili-giây.
   - Khi có ngón nhấc lên làm còn dưới 3 ngón: hủy đồng hồ (người dùng chỉ đang cuộn — không làm gì).
   - Đồng hồ kịp chạy hết: bật hoặc tắt lớp phủ (giống tổ hợp phím: bấm lần nữa thì tắt).
3. Đăng ký 3 sự kiện: chạm bắt đầu, chạm kết thúc, chạm bị hủy (điện thoại xoay ngang, có cuộc gọi đến). Ghi nhớ **hủy đăng ký khi trang đóng** để không rò rỉ bộ lắng nghe.
4. Không chặn hành vi mặc định của sự kiện — để cuộn trang vẫn mượt, ứng dụng khác không bị ảnh hưởng.
5. Thử thật trên 2 điện thoại: bật, tắt, cuộn trang bằng 3 ngón (không được kích hoạt nhầm), xoay ngang, có cuộc gọi đến giữa chừng.
6. Quay video 15 giây màn hình điện thoại — dùng cho slide và cho buổi tập huấn ngày 17/10.
7. Cập nhật poster và bài tập huấn: thêm dòng "Trên điện thoại: chạm 3 ngón giữ 1 giây · Trên máy tính: Ctrl+Shift+X".

**Thế nào là XONG**: video minh chứng có trong máy chiếu; 2 điện thoại thử đều chạy đúng cả 5 tình huống ở bước 5.

## 4.5 Việc U5 — Tô vàng từ khóa AI ở trang giải mã (hạn 18/10)

**Kết quả cần đạt**: khi giáo viên mở chi tiết báo cáo, các từ khóa AI nhận diện được tô vàng ngay trong câu.

**Hiểu trước khi làm**: phần AI (backend) đã trả về danh sách từ khóa quan trọng. Mảng UI/UX chỉ làm phần "vẽ": tìm các từ đó trong câu và bọc màu. Chia việc sạch: AI nghĩ, UI vẽ.

**Các bước làm:**
1. Tạo file mới `frontend/lib/highlight.ts` với một hàm thuần: đầu vào là một câu và danh sách từ khóa; đầu ra là các đoạn, mỗi đoạn đánh dấu có trúng từ khóa hay không. Yêu cầu: không phân biệt chữ hoa chữ thường; từ khóa có ký tự đặc biệt không làm hỏng câu lệnh tìm kiếm (phải "thoát" ký tự đặc biệt trước).
2. Viết 3 bài kiểm tra: có từ khóa → tô đúng; không có từ khóa nào → câu nguyên vẹn; từ khóa chứa dấu chấm hoặc ngoặc → không sinh lỗi.
3. Trong trang giải mã, nơi hiện từng tin nhắn: thay vì in câu thẳng, chia câu theo hàm trên; đoạn trúng bọc thẻ `<mark>` với nền vàng, chữ đen. Thêm chú thích: "🟡 Từ khóa AI nhận diện".
4. Chọn trước một báo cáo mẫu có từ như "đánh", "đe dọa", "tẩy chay" để ngày 07/11 màn hình demo rõ nét.

**Thế nào là XONG**: mở báo cáo cấp 2/3 thấy từ khóa tô vàng đúng chỗ, không tô lốp; 3 bài kiểm tra xanh.

## 4.6 Việc U6 — Dashboard cập nhật thời gian thực (hạn 17/10)

**Kết quả cần đạt**: giáo viên mở dashboard, học sinh vừa gửi, báo cáo hiện ngay trong 3 giây không cần bấm tải lại.

**Hiểu trước khi làm**: Supabase (cơ sở dữ liệu đang dùng) có tính năng phát sự kiện realtime — bảng `reports` có dòng mới thì mọi trình duyệt đang mở dashboard nhận được thông báo. Đây là "nghề" của cấu hình + vài dòng giao diện.

**Các bước làm:**
1. Bật tính năng cho bảng: vào trang quản trị Supabase → Database → Replication → bật Realtime cho bảng `reports`. (Hoặc chạy 1 câu lệnh SQL mà nhóm lập trình sẵn trong kế hoạch mẹ.)
2. Trong `frontend/app/dashboard/page.tsx`: mở một kênh lắng nghe, đăng ký sự kiện "có dòng mới chèn vào" trên bảng `reports`, lọc theo mã trường đang đăng nhập.
3. Khi có sự kiện: đưa báo cáo mới lên đầu danh sách + hiện bong bóng thông báo góc màn hình "🟢 Có báo cáo mới — Cấp X".
4. Chỉ phát âm thanh "ting" cho cấp 3 và 4 — vì khi pilot toàn trường, báo cáo cấp 1 có thể về hàng chục cái mỗi giờ, kêu liên tục sẽ gây phiền và mất cảnh giác với báo cáo thật sự nguy hiểm.
5. Nhớ hủy kênh khi rời trang (tránh rò rỉ kết nối).
6. Thử: 1 điện thoại gửi báo cáo, máy tính mở dashboard — bấm giờ xem dưới 3 giây chưa. Quay lại màn hình này làm bằng chứng demo.

## 4.7 Việc U7 — Trang hướng dẫn trường mới + mã QR (hạn 23/10 — sau ra mắt)

**Kết quả cần đạt**: 1 trang web chứng minh "một trường khác có thể dùng trong 30 phút" — bằng chứng cho tiêu chí khả năng mở rộng.

**Các bước làm:**
1. Tạo trang `frontend/app/onboarding/page.tsx` gồm 6 thẻ bước: tạo tên viết tắt trường → gửi mã bảo mật qua email ban giám hiệu → in poster có mã QR → gắn đoạn mã nhúng vào website trường → tập huấn 30 phút → hoàn tất. Mỗi thẻ có ô tick "đã xong".
2. Cài gói mã QR: `npm install qrcode.react`, dùng thành phần `QRCodeSVG` trỏ tới địa chỉ cổng báo cáo kèm tham số tên trường.
3. Kiểm tra `frontend/public/embed.js` (đoạn mã nhúng cho website khác) vẫn hoạt động khi chèn vào một trang HTML trống.
4. Chụp màn hình toàn trang dùng cho slide phần mở rộng 5–10 trường Thủ Đức.

---

# PHẦN 5 — MẢNG DATA (chủ trì: K2)

> **Điều chỉnh 14/10:** mảng DATA chỉ làm **5.1 → 5.4** (bộ dữ liệu). Các việc 5.5 (SMS), 5.6 (điểm tin cậy), 5.7 (Google Sheet), 5.8 (OTP) **chuyển sang K1** (mảng CODE) — hướng dẫn từng bước bên dưới vẫn dùng được nguyên văn.
>
> **→ Người làm mảng DATA đọc file này trước: `CAM_NANG_MANG_DATA.md`** — hướng dẫn chi
> tiết từ số 0 (cài công cụ, hiểu bộ nhãn, viết 500 câu seed có mẫu tham khảo, script
> gộp/tách, quy đổi ViHSD, bàn giao cho mảng AI).

## 5.1 Việc D1 — Kiểm tra và sửa bộ dữ liệu hiện tại (hạn 13/10) — ƯU TIÊN CAO

**Kết quả cần đạt**: bộ dữ liệu cũ được "làm sạch" — hết câu lỗi, hết câu trùng.

**Sự thật hiện tại (đã kiểm tra ngày 11/10)**: bộ dữ liệu ở `data/training/` gồm 687 câu sinh bằng máy từ các câu mẫu cố định, và đã phát hiện lỗi thật:
- Có câu chứa **chữ Trung Quốc lẫn vào giữa tiếng Việt**: ví dụ câu "thằng sợ tao" + 2 ký tự Trung Quốc (nghĩa là "bóc phốt") + "à" trong file `data/training/val.csv` — câu này phải xóa.
- Nhiều câu lặp nhau hoặc chỉ khác vài chữ vì sinh từ mẫu — model dễ "học thuộc lòng mẫu" thay vì hiểu ý nghĩa.

**Các bước làm:**
1. Mở từng file trong `data/training/` bằng phần mềm bảng tính (hoặc VS Code). Nhận diện file nào cột nào.
2. Viết hàm kiểm tra trong file Excel/Google Sheet hoặc dùng lệnh tìm kiếm biểu thức chính quy `[^\x00-\x7Fàáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]` để bắt ký tự lạ (chữ Trung Quốc, ký tự rác) — tìm thấy dòng nào xóa dòng đó.
3. Ghi lại vào `data/v2/NOTES.md` (tạo file mới): đã xóa bao nhiêu dòng lỗi, vì sao — bằng chứng quy trình chăm sóc dữ liệu, giám khảo rất thích câu chuyện này.

## 5.2 Việc D2 — Tạo bộ dữ liệu mẫu viết tay chuẩn thực tế (nháp 15/10 — hoàn thiện 16/10; chốt 14/10 tối: nâng lên 500 câu, 2 bạn cùng thu thập)

**Kết quả cần đạt**: file `data/v2/seed_realistic.csv` khoảng **500 câu — mỗi nhãn 100 câu** — viết theo ngôn ngữ học sinh thật. Chi tiết đầy đủ (quy tắc viết + mẫu câu từng nhãn + checklist) xem `CAM_NANG_MANG_DATA.md` Phần 3.

**Các bước làm:**
1. Tạo thư mục `data/v2` (nếu chưa có) và file `seed_realistic.csv` trong đó bằng VS Code.
2. Định dạng mỗi dòng: `"câu nói",nhãn` — câu đặt trong ngoặc kép để tránh lỗi dấu phẩy, nhãn là số 0–4 theo bảng ở mục 3.1.
3. Nguồn câu — lấy từ 3 nơi, trộn đều:
   - **Thực tế thu thập**: xin phép giáo viên, lấy các đoạn hội thoại mẫu trong nhóm lớp (PHẢI xóa hết tên người, số điện thoại, tên trường cụ thể trước khi đưa vào).
   - **Báo chí và phim ảnh về bạo lực học đường**: viết lại theo giọng học sinh.
   - **Tự viết**: đoán xem kẻ bắt nạt thường nhắn gì — đặt mình vào hoàn cảnh.
4. Quy tắc viết câu:
   - Giọng tự nhiên: dùng "mày – tao", "nó", từ lóng, viết tắt ("cl", "gato", "vmũ") — KHÔNG dùng văn phong giấy.
   - Mỗi câu 5–25 từ. Không tên thật. Không nội dung máu me quá mức — đủ để phân loại là được.
   - Câu ranh giới phải có để dạy model phân biệt: "mai tao chờ mày cổng trường" là nhãn 4 (hẹn gặp, đe dọa thể xác); "tao kể hết cho cả lớp" là nhãn 3 (đe dọa danh dự).
5. Phân bổ: **100 câu mỗi nhãn** (500 câu). 2 bạn thu thập phân nhau ~50 câu mỗi nhãn (~250 câu/người), sau đó người giữ chuẩn nhãn đọc lại và chỉnh nhãn.
6. Kiểm tra chéo: đổi file cho người khác đọc ngẫu nhiên 20 dòng xem nhãn có đúng không — không đồng thuận thì sửa.

**Thế nào là XONG**: đủ 500 dòng, 5 nhãn đều 100, không ký tự lạ, người kiểm tra chéo đồng ý.

## 5.3 Việc D3 — Viết script gộp và tách tập (hạn 16/10)

**Kết quả cần đạt**: 1 script chạy một lệnh là ra file `combined_dataset.csv` sạch, tách đúng tỷ lệ — notebook huấn luyện dùng đúng file này.

**Các bước làm (tự viết từng phần, hiểu từng phần):**
1. Tạo file `data/v2/build_training_set.py`. Dùng thư viện `pandas` (đã quen từ học data).
2. Phần 1 — đọc các nguồn: bộ mẫu viết tay (mục 5.2), bộ `data/manual_examples.csv` (câu thật thu thập sẵn), và bất kỳ file bổ sung nào đưa qua tham số dòng lệnh (như ViHSD đã quy đổi ở 3.1).
3. Phần 2 — làm sạch, lần lượt 3 bước:
   - Xóa dòng có ký tự ngoài bảng chữ Việt (phát hiện bằng biểu thức chính quy như mục 5.1 — nguyên nhân mất chữ Trung Quốc).
   - Chuẩn hóa câu: bỏ khoảng trắng thừa, viết thường để so sánh.
   - Xóa trùng: câu giống nhau (kể cả khác hoa thường) chỉ giữ 1.
4. Phần 3 — tách tập 80/10/10 (huấn luyện/kiểm định/kiểm tra) với **giữ nguyên tỷ lệ nhãn** trong từng tập (pandas có sẵn hàm nhóm và lấy mẫu; đặt hạt giống cố định 2026 để chạy lại ra cùng kết quả).
5. Phần 4 — ghi ra `data/training_v2/combined_dataset.csv` và in ra bảng thống kê: mỗi nhãn bao nhiêu câu trong toàn bộ và trong từng tập.
6. Chạy: mở Terminal trong thư mục dự án, gõ `python data/v2/build_training_set.py`. Nhìn bảng thống kê — 5 nhãn phải đều có mặt ở cả 3 tập.

**Hiểu nhanh vì sao**: tập kiểm tra phải là câu model CHƯA TỪNG THẤY — như đề thi. Nếu câu trong đề thi trùng với câu đã học thì điểm cao là ảo. Tách trước khi huấn luyện là tấm chắn.

## 5.4 Việc D4 — Gộp dữ liệu thật lớn: ViHSD + Zalo (hạn 16/10)

**Kết quả cần đạt**: bộ dữ liệu tổng ≥ 1.000 câu thật (không đếm câu tự viết), đủ để F1 ≥ 0,85 có thật.

**Các bước làm:**
1. Tải bộ ViHSD (bộ dữ liệu công khai của trường Đại học Công nghệ thông tin, tìm "ViHSD dataset GitHub") — hàng nghìn bình luận tiếng Việt có nhãn `hate`, `offensive`, `clean`. Quy đổi nhãn theo bảng mục 3.1.
2. Bộ Zalo: nhóm đã thu thập 150+ dòng — mảng DATA rà lại, gán nhãn tay theo bảng mục 3.1, ẩn danh hóa (xóa tên, avatar, số điện thoại, tên trường).
3. Đưa cả hai vào script mục 5.3 qua tham số, chạy gộp, nhìn thống kê: nhãn nào ít nhất (thường là nhãn 4) thì bổ sung thêm câu tự viết cho đủ tối thiểu 100 câu mỗi nhãn.
4. Nếu 1 nhãn gấp 5 lần nhãn khác — cân nhắc bỏ bớt nhãn đông hoặc bổ sung nhãn ít, vì lệch quá model bỏ rơi nhãn ít.

## 5.5 Việc D5 — SMS nhãn hiệu thật cho cấp 4 (hạn 14/10 — việc P0)

**Kết quả cần đạt**: báo cáo cấp 4 gửi đi, điện thoại ban giám hiệu nhận SMS trong 60 giây. Hiện tại code chỉ in dòng chữ giả lập (tìm "SMS MÔ PHỎNG" trong `backend/app/services/dispatcher.py`).

**Các bước làm:**
1. Đăng ký tài khoản nhà cung cấp SMS esms.vn (nạp 300.000–500.000đ). Chọn dịch vụ SMS nhãn hiệu (brandname) — lưu ý nhà cung cấp duyệt tên thương hiệu mất 1–2 ngày nên **đăng ký ngay ngày 12/10**. Trong lúc chờ dùng chế độ Sandbox (thử nghiệm miễn phí) để kiểm tra trọn luồng.
2. Tạo 4 biến cấu hình trong `backend/app/core/config.py`: khóa API, khóa bí mật, tên thương hiệu, cờ chế độ thử nghiệm (mặc định bật).
3. Trong `backend/app/services/notifier.py` viết hàm gửi SMS: gọi giao diện HTTP của nhà cung cấp, truyền số điện thoại, nội dung, tên thương hiệu, loại SMS nhãn hiệu; xử lý tương tự hàm gửi email hiện có — gửi thất bại thì in log, không làm sập chương trình.
4. Thay khối giả lập trong `dispatcher.py`: khi cấp độ là 4, xếp việc gửi SMS vào hàng nền (BackgroundTask) — số nhận là số đã cấu hình `EMERGENCY_PHONE`.
5. Nội dung SMS ngắn gọn: "BAO DONG DO: bao cao Cap 4 #mã8số. Mo dashboard de xac minh trong 24h." (SMS thuần, không emoji).
6. Viết 2 bài kiểm tra tự động: khi chưa có khóa thì hàm trả về không lỗi; khi giả lập lời gọi HTTP thành công thì các tham số gửi đúng.
7. Đo thật 3 lần: bấm gửi trên điện thoại → SMS kêu. Chụp 2 mốc giờ, ghi vào `docs/SLA_SMS.md` — bằng chứng "dưới 60 giây" cho slide.
8. Triển khai: thêm 4 biến vào Railway, khi tên thương hiệu duyệt xong và đã nạp tiền thì tắt chế độ thử nghiệm.

**Bẫy thường gặp**: duyệt tên thương hiệu chậm (khắc phục: dùng Sandbox trình diễn luồng, khi trả lời giám khảo nói thật "đang chờ duyệt thương hiệu riêng của trường"); số dư hết giữa chừng pilot (đặt cảnh báo sổ tiết kiệm).

## 5.6 Việc D6 — Điểm tin cậy + chặn spam ẩn danh (hạn 16/10 — sống còn vì pilot toàn trường 3 lần nhiều hơn)

**Kết quả cần đạt**: một thiết bị gửi quá 5 báo cáo/ngày bị chặn; thiết bị spam nhiều bị "tối quyền" — báo cáo vẫn nhận nhưng không hiện trên dashboard.

**Hiểu trước khi làm**: báo cáo ẩn danh không có tài khoản để trừ điểm → điểm gắn vào "dấu vân tay thiết bị": băm (mã hóa một chiều) địa chỉ IP + trình duyệt + muối bí mật. Không lưu IP thô → không thể truy ngược danh tính → giữ nguyên lời hứa ẩn danh.

**Các bước làm:**
1. Tạo bảng mới trong Supabase (mở SQL Editor, dán lệnh tạo bảng `device_reputation` với các cột: mã vân tay, điểm 0–100 mặc định 50, ngày đếm, số đếm, cờ tối quyền). Lưu câu lệnh SQL vào `backend/supabase_schema.sql` để có hồ sơ.
2. Tạo file `backend/app/services/trust.py` với 3 hàm thuần:
   - Tạo dấu vân tay từ IP + trình duyệt + muối.
   - Kiểm tra: quá 5 báo cáo/ngày → chặn; dưới điểm 20 → tối quyền.
   - Cập nhật: bị đánh dấu spam trừ 20 điểm, báo cáo xác thực cộng 5 điểm, chặn 0–100.
3. Viết 3 bài kiểm tra cho 3 hàm (chúng thuần logic nên dễ test, không cần cơ sở dữ liệu thật).
4. Nối vào điểm gửi báo cáo trong `main.py`: tạo dấu vân tay ngay khi nhận yêu cầu → kiểm tra trước khi xác minh mã bảo mật → ghi điểm sau khi nhận.
5. Dashboard: thêm công tắc "Hiện báo cáo bị lọc spam" — mặc định ẩn, tổ tư vấn có thể bật để xem lại.

## 5.7 Việc D7 — Google Sheet "1 nguồn — 2 bản xuất" (hạn 17/10 — phục vụ nghiệp vụ kép mục 5.5 kế hoạch mẹ)

**Kết quả cần đạt**: 1 bảng tính duy nhất, xuất ra 2 phiên bản — bản thi (đẹp, có biểu đồ) và bản hành chính gửi Sở (đúng khuôn mẫu hành chính).

**Các bước làm:**
1. Tạo Google Sheet tên `STEG-SHIELD — số liệu pilot 20/10→13/11` chia 5 tab: tổng quan ngày; báo cáo theo cấp; thời gian xử lý (SLA); sự cố; phép thử định kỳ.
2. Quy tắc "1 nguồn": mọi số liệu nhập 1 lần vào tab tổng quan; tab còn lại công thức tham chiếu — **không bao giờ gõ tay số vào lần thứ hai** (nguyên nhân 90% lệch số liệu).
3. Mỗi tối sau 22 giờ, người trực (Q1) điền ngày hôm đó.
4. Xuất 2 bản: File → Tải xuống → PDF cho bản hành chính; chụp/chèn biểu đồ cho slide thi. Hai bản ra từ cùng nguồn nên số luôn khớp — trả lời giám khảo tự tin.

## 5.8 Việc D8 — Mật khẩu hai lớp (OTP) cho tài khoản cấp 4 + kiểm thử tải (hạn 26/10 — không chặn pilot)

1. OTP: khi ban giám hiệu đăng nhập, hệ thống gửi mã 6 số qua email (dùng sẵn đường gửi email Brevo), mã sống 5 phút, nhập đúng mới cấp phiên. Thêm cờ bật/tắt trong cấu hình. Viết 1 bài kiểm tra với email giả lập.
2. Kiểm thử tải: viết script gửi 20 yêu cầu trong 10 giây → yêu cầu: đáp ứng trung bình dưới 2 giây, không lỗi máy chủ 5xx. Chạy trên bản triển khai thật, chụp kết quả.
3. Tự kiểm an toàn theo 10 điểm trong danh mục kiểm chứng của `TONG_HOP` — tick đủ, chụp màn hình.

---

# PHẦN 6 — LỊCH 3 MẢNG (11/10 → 07/11)

| Ngày | MẢNG AI (D1) | MẢNG CODE (K1) | MẢNG DATA (K2) |
|---|---|---|---|
| 11/10 T7 | Học kỹ bộ nhãn 0–4 (mục 3.1) | ✅ Website khung xong | Đọc kỹ lỗi bộ dữ liệu cũ (5.1) |
| 12/10 CN | Chọn chuẩn bị notebook Colab, thử chạy 1 vòng | So website ↔ thật; **đăng ký esms.vn** (duyệt 1–2 ngày) | Làm sạch dữ liệu cũ (5.1) |
| 13/10 T2 | Bổ sung từ khóa (3.6) cùng DATA | Sửa website theo góp ý + triển khai Vercel | Viết `NOTES.md` hoàn tất dọn dẹp |
| 14/10 T2 | Chuẩn bị Colab: GPU T4, nối Drive | **SMS thật (5.5)** — sandbox chạy trọn luồng | Bắt đầu viết bộ **500 câu** (5.2) — 2 bạn cùng viết |
| 15/10 T3 | Smoke test Colab 1 epoch | Ghi âm phần 1 + **điểm tin cậy (5.6)** | **✅ Nháp 500 câu xong**; tải + quy đổi nhãn ViHSD |
| 16/10 T4 | Kiểm tra chéo nhãn | Ghi âm xong + ô liên hệ (4.2–4.3) | **✅ Hoàn thiện 500 câu + kiểm tra chéo; script gộp + tách (5.3); gộp ViHSD + Zalo (5.4)** |
| 17/10 T5 | **Huấn luyện vòng 1, đo F1** (3.2) | **✅ Dashboard thời gian thực (4.6) + Google Sheet (5.7)** | Xem thống kê, bổ sung nhãn yếu (phối hợp A2) |
| 18/10 T6 | Nối model vào luồng thật (3.4) | **✅ 3 ngón (4.4) + tô vàng (4.5)** | Kiểm tra chéo nhãn lần cuối |
| **19/10 T7** | Tổng duyệt: phân loại đúng đầu cuối | **Chủ trì tổng duyệt 5 điều kiện** | Chốt bộ dữ liệu sạch trước 7h 20/10 |
| **20/10 T3** | Trực hỗ trợ AI | TRỰC RA MẮT | Trực kênh SMS + Sheet |
| 21–23/10 | Vòng 2 nếu F1 chưa đạt | Onboarding + QR (4.7) | Sửa phản hồi pilot |
| 23/10 T6 | — **Mentoring BTC cả nhóm** — | — | — |
| 24–26/10 | **Đóng băng model 25/10** + biên bản (3.5) | Sửa góp ý mentor | OTP + kiểm thử tải (5.8) |
| 27–29/10 | Chốt số liệu cho slide | Sửa lỗi pilot, làm mượt | Tự kiểm an toàn 10 điểm |
| **30/10 T6** | **MVP FREEZE** | **MVP FREEZE** | **MVP FREEZE + sao lưu** |
| 31/10–05/11 | Soạn trả lời hỏi đáp phần AI | Diễn tập demo ×3 | Soạn trả lời hỏi đáp phần dữ liệu + SMS |
| **07/11 T7** | **ĐÁNH GIÁ VÒNG CHINH PHỤC — demo trực tiếp cả nhóm** | | |

---

# PHẦN 7 — PHỤ LỤC

## 7.1 Danh mục kiểm tra sáng 19/10 (in ra, tick tay)

- [ ] Gộp đủ 3 nhánh, đặt nhãn phiên bản `pilot-v0.1`
- [ ] Vercel + Railway triển khai bản mới, tên miền trường trỏ đúng
- [ ] Gửi báo cáo từ ĐIỆN THOẠI thật (4G, không dùng wifi trường) → giải mã đủ: tin nhắn, ảnh, **ghi âm**, **ô liên hệ**
- [ ] Báo cáo cấp 4 → SMS thật tới điện thoại BGH **dưới 60 giây** (lần thứ 3)
- [ ] Dashboard hiện báo cáo mới **dưới 3 giây** không bấm tải lại
- [ ] Từ khóa **tô vàng** hiện đúng ở trang giải mã
- [ ] 3 ngón trên điện thoại → lớp phủ khẩn cấp bật/tắt được
- [ ] 33 pytest + ≥29 vitest xanh
- [ ] Xóa toàn bộ báo cáo thử + reset bảng điểm tin cậy trước 7 giờ sáng 20/10

## 7.2 Rủi ro và phương án

| Rủi ro | Phương án |
|---|---|
| Tên thương hiệu SMS duyệt chậm quá 15/10 | Chạy Sandbox trọn luồng; ngày thi dùng thương hiệu mặc định; trả lời giám khảo trung thực: "đang chờ duyệt thương hiệu riêng của trường" |
| F1 vòng 1 và vòng 2 đều dưới 0,85 | Trình bày trung thực số vòng 1 + nhấn mạnh kiến trúc dự phòng kép (model + bộ quy tắc) — không được nói số chưa đạt là 0,85 |
| Máy tính yếu, hết RAM (đã gặp khi chạy toàn bộ vitest) | Chạy kiểm tra theo từng file; đóng các thẻ trình duyệt khi chạy; nhóm chạy luân phiên |
| Có người ốm/bận | Mỗi việc có người phó (mục 2.1); tài khoản Bitwarden chia sẵn 3 người |
| Dữ liệu thật chưa đủ 1.000 câu trước 16/10 | Ưu tiên chất lượng 500 câu seed viết tay + ViHSD; train vòng 1 với phần có sẵn, vòng 2 (25/10) nạp đủ; trình bày rõ quy trình thu thập đang tiếp diễn |

## 7.3 Nhật ký nhóm (ghi mỗi tối sau họp 20 giờ)

| Ngày | AI | UI/UX | DATA | Vướng mắc / quyết định |
|---|---|---|---|---|
| 11/10 | — | Website khung xong | Phát hiện lỗi chữ lạ + câu trùng trong bộ cũ | Ban hành cẩm nang |
| … | | | | |

## 7.4 Bảng thuật ngữ (dùng khi giải thích cho thành viên mới và trả lời giám khảo)

| Thuật ngữ | Giải thích một câu |
|---|---|
| Mã hóa AES-256-GCM | Khóa dữ liệu bằng khóa bí mật; sửa dù 1 bit thì giải mã tự thất bại — tự chứng minh tính toàn vẹn |
| Giấu tin vào ảnh (LSB) | Nhét dữ liệu vào bit cuối của mỗi điểm ảnh — mắt thường không thấy khác |
| Zero-Knowledge | Máy chủ nhận dữ liệu nhưng KHÔNG đọc được nội dung — chỉ người giữ mã trường mới mở được |
| F1 trung bình theo lớp (macro) | Điểm trung bình công bằng giữa các nhãn, kể cả nhãn ít câu |
| Ma trận nhầm lẫn | Bảng cho biết model nhầm nhãn nào thành nhãn nào — công cụ tìm điểm yếu |
| Dấu vân tay thiết bị | Mã băm một chiều của IP + trình duyệt + muối — nhận diện thiết bị mà không biết ai |
| Tối quyền (shadow-ban) | Báo cáo spam vẫn nhận nhưng ẩn đi — kẻ spam tưởng vẫn gửi được, thực tế không ảnh hưởng ai |
| SMS nhãn hiệu (brandname) | SMS có tên người gửi là tên thương hiệu thay vì số điện thoại lạ |
| Sandbox | Chế độ thử nghiệm của nhà cung cấp — đi trọn quy trình mà không tốn tiền/thật |
| Thời gian thực (realtime) | Dữ liệu mới hiện ngay lập tức không cần tải lại trang |
| OTP | Mật khẩu dùng một lần gửi qua email/tin nhắn, sống vài phút |
| SLA | Cam kết thời gian xử lý (ví dụ: cảnh báo cấp 4 trong 60 giây) |

---
*Cẩm nang do nhóm biên soạn ngày 11/10/2026. Mọi sửa đổi ghi vào 7.3. File mẹ: `KE_HOACH_TOP30_VONG_CHINH_PHUC.md` mục 7.0.*
