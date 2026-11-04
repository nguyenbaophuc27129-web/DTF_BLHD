/**
 * Nhãn hiển thị TRUNG TÍNH cho trạng thái xử lý — QUY_TRINH_XU_LY_AN_TOAN_NAN_NHAN.md mục 4.2.
 *
 * Nguyên tắc: ai lân la nhìn màn hình (học sinh, phụ huynh, người lạ) cũng
 * KHÔNG đọc ra chữ "báo cáo bạo lực" → không suy ra được rằng có vụ việc,
 * dù sao cũng không suy ra được ai là nguồn tin.
 * Người xử lý thật vẫn hiểu ý nghĩa từng nhãn (được tập huấn qua runbook).
 */
export const STATUS_NEUTRAL: Record<string, string> = {
  pending: 'Đang tiếp nhận thông tin',
  analyzing: 'Đang xem xét thông tin',
  dispatched: 'Đang theo dõi lớp học',
  monitoring: 'Đang theo dõi lớp học',
  resolved: 'Đã hoàn tất',
  false_alarm: 'Đã hoàn tất',
}
