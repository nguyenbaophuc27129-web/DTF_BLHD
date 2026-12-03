/**
 * STEG-SHIELD — Apps Script tạo TỰ ĐỘNG 2 Google Form khảo sát ẩn danh
 * =====================================================================
 * Bản câu hỏi 03/12/2026 (chuẩn IEEE/APA): 11 câu HỌC SINH + 10 câu GIÁO VIÊN.
 * Mọi chữ là NGUYÊN VĂN khớp SSOT: web-khao-sat/backend/survey_config.py
 * (= khao-sat/BO_CAU_HOI_HS_GOOGLE_FORM.md + BO_CAU_HOI_GV_GOOGLE_FORM.md).
 * Script chấm điểm (tong_hop_khao_sat.py) đọc đúng chuỗi option này — KHÔNG
 * sửa chữ, không thêm bớt dấu, giữ đủ 5 mức likert để chấm 5→1.
 *
 * CÁCH DÙNG (≈ 1 phút):
 * 1. Mở script.google.com (đăng nhập Google) → bấm "Dự án mới".
 * 2. Xóa toàn bộ code mẫu, dán toàn bộ file này vào.
 * 3. Save (Ctrl+S) → bấm Chạy ▶ trên thanh công cụ.
 * 4. Lần đầu: "Yêu cầu ủy quyền" → Review permissions → chọn tài khoản →
 *    màn hình cảnh báo "chưa xác minh" → Nâng cao (Advanced) →
 *    "Đi tới ... (không an toàn)" → Cho phép (Allow).
 * 5. Nhìn khung "Nhật ký thực thi" phía dưới: thấy 4 link
 *    (link chỉnh sửa + link phát hành × HS/GV) — cả 2 Form cũng nằm sẵn trong Drive.
 *
 * CHUẨN ẨN DANH ĐÃ SET SẴN:
 *   - setCollectEmail(false)          → không thu email
 *   - setLimitOneResponsePerUser(false) → không giới hạn 1 lần (ai cũng gửi được)
 *   - setShowLinkToRespondAgain(false)  → không hiện link làm lại (tránh gộp phiếu)
 */

function taoKhaoSatStegShield() {
  taoFormHocSinh();
  taoFormGiaoVien();
  Logger.log('');
  Logger.log('ĐÃ TẠO XONG CẢ 2 FORM! Vào Google Drive lấy file, dùng link "PHÁT HÀNH (HS/GV làm bài)" gửi khảo sát.');
}

// ==========================================
// 1. FORM KHẢO SÁT HỌC SINH — 11 câu
// ==========================================
function taoFormHocSinh() {
  var form = FormApp.create('KHẢO SÁT ẨN DANH HỌC SINH — DỰ ÁN STEG-SHIELD');

  // Consent + trigger warning — NGUYÊN VĂN (survey_config.HS_CONSENT / HS_TRIGGER_WARNING)
  form.setDescription(
    'Khảo sát ẩn danh của dự án STEG-SHIELD — không thu email, không lưu danh tính, ' +
    'không có câu nào nhận dạng cá nhân. Em trả lời thẳng thắn, kết quả chỉ dùng ' +
    'thống kê chung cho toàn trường. Việc tham gia là hoàn toàn tự nguyện — em có thể ' +
    'bỏ qua bất kỳ câu nào hoặc dừng lại bất cứ lúc nào mà không ảnh hưởng gì.\n\n' +
    'Lưu ý nội dung: khảo sát có nhắc đến tình huống bạo lực học đường. ' +
    'Nếu em thấy không thoải mái, em không cần trả lời phần đó.'
  );

  // Thiết lập chuẩn ẩn danh tuyệt đối
  form.setCollectEmail(false);
  form.setLimitOneResponsePerUser(false);
  form.setShowLinkToRespondAgain(false);

  // Confirmation message — NGUYÊN VĂN (survey_config.HS_CONFIRM_MESSAGE)
  form.setConfirmationMessage(
    'Cảm ơn em đã tham gia khảo sát. Nếu em hoặc bạn bè em đang gặp áp lực hoặc bị ' +
    'bạo lực học đường và cần được hỗ trợ ngay, hãy liên hệ Phòng Tham vấn tâm lý của ' +
    'trường (phòng ___, SĐT ___) hoặc gọi Tổng đài Quốc gia Bảo vệ Trẻ em 111 ' +
    '(hoạt động 24/7, miễn phí). Em không đơn độc — chia sẻ với người lớn là hành động dũng cảm.'
  );

  // Câu 1 — HS01_KHOI
  form.addMultipleChoiceItem()
    .setTitle('Câu 1. Em đang học khối nào?')
    .setChoiceValues(['Khối 10', 'Khối 11', 'Khối 12'])
    .setRequired(true);

  // Câu 2 — HS02_CONG (sàng lọc truy cập cổng học tập — kênh giấu kênh báo cáo)
  form.addMultipleChoiceItem()
    .setTitle('Câu 2. Em truy cập cổng học tập của trường (trang web/e-learning mà trường phát bài tập) thường xuyên như thế nào?')
    .setChoiceValues(['Gần như mỗi ngày', 'Vài lần một tuần', 'Vài lần một tháng',
                      'Gần như không bao giờ', 'Em không biết cổng học tập là gì'])
    .setRequired(true);

  // Câu 3 — HS03_CHUNG (headline: % từng chứng kiến)
  form.addMultipleChoiceItem()
    .setTitle('Câu 3. Trong 12 tháng qua, em từng chứng kiến bạo lực học đường (đánh nhau, tẩy chay, nói xấu, đe dọa, bêu rếu trên mạng...) xảy ra ở trường chưa?')
    .setChoiceValues(['Chưa từng', '1–2 lần', '3–5 lần', 'Nhiều hơn 5 lần'])
    .setRequired(true);

  // Câu 4 — HS04_FORM (thí nghiệm A/B nhánh A: Google Form)
  form.addMultipleChoiceItem()
    .setTitle('Câu 4. Nếu em chứng kiến hoặc gặp bạo lực học đường, em sẽ báo qua Google Form ẩn danh của trường')
    .setChoiceValues(['Tôi sẽ gửi ngay', 'Cân nhắc', 'Có thể không gửi', 'Chắc chắn không gửi'])
    .setRequired(true);

  // Câu 5 — HS05_KENH (thí nghiệm A/B nhánh B: kênh giấu trong cổng học tập)
  form.addMultipleChoiceItem()
    .setTitle('Câu 5. Nếu trường có một kênh ẩn giấu trong cổng học tập (màn hình chỉ hiển thị nội dung bài tập, nội dung báo cáo được mã hóa ngay trên thiết bị của em trước khi gửi đi, hệ thống không lưu thông tin nhận dạng người gửi), em sẽ báo')
    .setChoiceValues(['Tôi sẽ gửi ngay', 'Cân nhắc', 'Có thể không gửi', 'Chắc chắn không gửi'])
    .setRequired(true);

  // Câu 6 — HS06_TIN (likert 5 mức)
  form.addMultipleChoiceItem()
    .setTitle('Câu 6. "Tôi tin nội dung báo cáo qua kênh ẩn đó sẽ không bao giờ bị lộ."')
    .setChoiceValues(['Hoàn toàn đồng ý', 'Đồng ý', 'Trung lập', 'Không đồng ý', 'Hoàn toàn không đồng ý'])
    .setRequired(true);

  // Câu 7 — HS07_SO
  form.addMultipleChoiceItem()
    .setTitle('Câu 7. Nguyên nhân lớn nhất khiến em không báo bạo lực học đường là gì?')
    .setChoiceValues(['Sợ bị phát hiện khi đang gửi', 'Sợ nội dung bị lộ',
                      'Sợ bị trả thù sau khi nhà trường xử lý', 'Nghĩ báo cũng vô ích',
                      'Không gặp trường hợp nào'])
    .setRequired(true);

  // Câu 8 — HS08_LO
  form.addMultipleChoiceItem()
    .setTitle('Câu 8. Điều em lo lớn nhất khi dùng một kênh báo cáo mới là gì?')
    .setChoiceValues(['Sợ ai đó nhìn thấy màn hình khi em đang gõ', 'Sợ máy bị mượn/giật để kiểm tra',
                      'Sợ nội dung bị admin đọc', 'Sợ bị truy tìm qua mạng/wifi của trường', 'Không lo gì'])
    .setRequired(true);

  // Câu 9 — HS09_PANIC (likert 5 mức)
  form.addMultipleChoiceItem()
    .setTitle('Câu 9. Kênh có chế độ thoát hiểm: khi em cảm thấy máy sắp bị người khác mượn hoặc kiểm tra, màn hình chuyển ngay sang trang bài tập và nội dung báo cáo đã gửi bị giấu đi. Em đánh giá mức độ cần thiết của chế độ này:')
    .setChoiceValues(['Rất cần thiết', 'Cần thiết', 'Bình thường', 'Ít cần thiết', 'Hoàn toàn không cần thiết'])
    .setRequired(true);

  // Câu 10 — HS10_MAM (mầm mống — likert 5 mức)
  form.addMultipleChoiceItem()
    .setTitle('Câu 10. Nếu kênh đủ an toàn, em có sẵn sàng báo những tín hiệu CHƯA thành sự việc nghiêm trọng (bạn bị cả lớp nói xấu, bị cô lập, nhận tin nhắn đe dọa) để nhà trường ngăn từ sớm không?')
    .setChoiceValues(['Chắc chắn sẵn sàng', 'Sẵn sàng', 'Phân vân', 'Không sẵn sàng', 'Chắc chắn không sẵn sàng'])
    .setRequired(true);

  // Câu 11 — HS11_GOPY (không bắt buộc)
  form.addParagraphTextItem()
    .setTitle('Câu 11. Em muốn kênh báo cáo có thêm gì? (câu trả lời ngắn gọn, không bắt buộc)')
    .setRequired(false);

  Logger.log('--- FORM HỌC SINH (11 câu) ---');
  Logger.log('Link chỉnh sửa: ' + form.getEditUrl());
  Logger.log('PHÁT HÀNH (HS làm bài): ' + form.getPublishedUrl());
}

// ==========================================
// 2. FORM KHẢO SÁT GIÁO VIÊN — 10 câu
// ==========================================
function taoFormGiaoVien() {
  var form = FormApp.create('KHẢO SÁT ẨN DANH GIÁO VIÊN — DỰ ÁN STEG-SHIELD');

  // Consent — NGUYÊN VĂN (survey_config.GV_CONSENT)
  form.setDescription(
    'Khảo sát ẩn danh dành cho giáo viên — phục vụ dự án STEG-SHIELD (hệ thống tiếp nhận ' +
    'báo cáo bạo lực học đường). Không thu email, không nhận dạng cá nhân, kết quả chỉ dùng ' +
    'thống kê chung. Việc tham gia là tự nguyện — thầy/cô có thể bỏ qua bất kỳ câu nào.'
  );

  // Thiết lập chuẩn ẩn danh
  form.setCollectEmail(false);
  form.setLimitOneResponsePerUser(false);
  form.setShowLinkToRespondAgain(false);

  // Confirmation message — NGUYÊN VĂN (survey_config.GV_CONFIRM_MESSAGE, derived)
  form.setConfirmationMessage(
    'Cảm ơn thầy/cô đã tham gia khảo sát. Nếu thầy/cô cần hỗ trợ xử lý một tình huống ' +
    'bạo lực học đường, hãy liên hệ Phòng Tham vấn tâm lý của trường (phòng ___, SĐT ___) ' +
    'hoặc gọi Tổng đài Quốc gia Bảo vệ Trẻ em 111 (hoạt động 24/7, miễn phí). ' +
    'Phiếu của thầy/cô đã được ghi nhận và chỉ dùng cho thống kê chung.'
  );

  // Câu 1 — GV01_VITRI
  form.addMultipleChoiceItem()
    .setTitle('Câu 1. Vị trí công tác của thầy/cô:')
    .setChoiceValues(['GVCN', 'Giáo viên bộ môn', 'Ban giám hiệu', 'Tổ tư vấn tâm lý học đường', 'Khác'])
    .setRequired(true);

  // Câu 2 — GV02_TINHIEU (headline: % "Không nhận được tín hiệu nào")
  form.addMultipleChoiceItem()
    .setTitle('Câu 2. Trong năm học qua, thầy/cô nhận được bao nhiêu tín hiệu về bạo lực học đường (từ học sinh, phụ huynh, đồng nghiệp)?')
    .setChoiceValues(['Không nhận được tín hiệu nào', '1–2 tín hiệu', '3–5 tín hiệu', 'Nhiều hơn 5 tín hiệu'])
    .setRequired(true);

  // Câu 3 — GV03_KENH (CHỌN NHIỀU — checkbox, xuất SPSS one-hot GV03_1..GV03_6)
  form.addCheckboxItem()
    .setTitle('Câu 3. Hiện nay thông tin về bạo lực học đường chủ yếu đến với thầy/cô qua những kênh nào? (chọn nhiều)')
    .setChoiceValues(['Học sinh trực tiếp trình bày', 'Giáo viên khác chuyển', 'Phụ huynh phản ánh',
                      'Bạn học kể lại', 'Giám thị/nhật ký lớp ghi nhận',
                      'Gần như không có tín hiệu nào đến trước khi sự việc bùng ra'])
    .setRequired(true);

  // Câu 4 — GV04_KHO
  form.addMultipleChoiceItem()
    .setTitle('Câu 4. Khi xử lý một vụ việc, thầy/cô gặp khó khăn lớn nhất ở đâu?')
    .setChoiceValues(['Khó phân định mức độ nghiêm trọng theo Nghị định 80/2017',
                      'Không biết xử lý mà không lộ người cung cấp thông tin',
                      'Thiếu thời gian trong chương trình dạy học',
                      'Thiếu chứng cứ/bằng chứng cụ thể',
                      'Không gặp khó khăn đáng kể'])
    .setRequired(true);

  // Câu 5 — GV05_THOIGIAN
  form.addMultipleChoiceItem()
    .setTitle('Câu 5. Theo thầy/cô, khoảng thời gian từ khi có tín hiệu đầu tiên đến khi nhà trường có hành động cụ thể thường là bao lâu?')
    .setChoiceValues(['Trong 24 giờ', '1–3 ngày', 'Hơn 1 tuần',
                      'Không nhớ/đa số vụ không có hành động rõ ràng'])
    .setRequired(true);

  // Câu 6 — GV06_TINAI (likert 5 mức)
  form.addMultipleChoiceItem()
    .setTitle('Câu 6. Nếu có hệ thống tự động phân loại mức độ 0–4 theo Nghị định 80/2017 và đếm ngược thời hạn xử lý cho từng báo cáo, thầy/cô tin nó giúp giảm thời gian và nhầm lẫn trong xử lý?')
    .setChoiceValues(['Hoàn toàn tin', 'Tin', 'Trung lập', 'Không tin', 'Hoàn toàn không tin'])
    .setRequired(true);

  // Câu 7 — GV07_READY (likert 5 mức — cân bằng, không dẫn dắt)
  form.addMultipleChoiceItem()
    .setTitle('Câu 7. Nếu hệ thống được thiết kế để (1) chỉ nhận báo cáo từ học sinh trong trường qua mã bảo mật, (2) ghi nhật ký kiểm tra mỗi lần có người xem nội dung, thầy/cô đánh giá mức độ sẵn sàng xử lý báo cáo ẨN DANH (không biết ai gửi):')
    .setChoiceValues(['Rất sẵn sàng', 'Sẵn sàng (nếu có quy trình rõ ràng kèm theo)', 'Phân vân',
                      'Chưa sẵn sàng', 'Không sẵn sàng'])
    .setRequired(true);

  // Câu 8 — GV08_LONGAI
  form.addMultipleChoiceItem()
    .setTitle('Câu 8. Lo ngại lớn nhất của thầy/cô khi trường đưa hệ thống tiếp nhận ẩn danh vào áp dụng:')
    .setChoiceValues(['Bị lạm dụng để báo cáo giả/vu khống', 'Trách nhiệm pháp lý khi lưu dữ liệu học sinh',
                      'Dư luận phụ huynh', 'Học sinh sẽ lạm dụng gửi tràn lan', 'Không có lo ngại đáng kể'])
    .setRequired(true);

  // Câu 9 — GV09_CAN (likert 5 mức)
  form.addMultipleChoiceItem()
    .setTitle('Câu 9. Thầy/cô đánh giá mức độ cần thiết của một kênh tiếp nhận ẩn danh cho bạo lực học đường tại trường:')
    .setChoiceValues(['Rất cần', 'Cần', 'Bình thường', 'Không cần', 'Hoàn toàn không cần'])
    .setRequired(true);

  // Câu 10 — GV10_GOPY (không bắt buộc)
  form.addParagraphTextItem()
    .setTitle('Câu 10. Góp ý thêm cho dự án (không bắt buộc)')
    .setRequired(false);

  Logger.log('--- FORM GIÁO VIÊN (10 câu) ---');
  Logger.log('Link chỉnh sửa: ' + form.getEditUrl());
  Logger.log('PHÁT HÀNH (GV làm bài): ' + form.getPublishedUrl());
}

/**
 * Sau khi chạy xong — 2 việc để số liệu khớp pipeline chấm điểm:
 * 1. Responses → menu ⋮ → "Chọn đích phản hồi" sang Google Sheet (hoặc tải CSV).
 * 2. Điền SĐT Phòng Tham vấn thật vào 2 chỗ "phòng ___, SĐT ___" trong
 *    description/confirmation (chiều theo CHECKLIST trong web-khao-sat/README.md).
 * Tải CSV về → đưa vào dashboard web-khao-sat (/admin.html) hoặc chạy
 * khao-sat/tong_hop_khao_sat.py để tính Delta A/B, % headline, xuất SPSS/R.
 */
