import { describe, it, expect } from 'vitest'
import { STATUS_NEUTRAL } from '../labels'

/**
 * QUY_TRINH_XU_LY_AN_TOAN_NAN_NHAN.md mục 4.2:
 * nhãn trạng thái phải TRUNG TÍNH — ai lân la nhìn màn hình cũng không
 * đọc ra chữ "bạo lực" hay suy ra nội dung vụ việc.
 */
describe('STATUS_NEUTRAL — nhãn trung tính 4.2', () => {
  const ALL_STATUSES = [
    'pending',
    'analyzing',
    'dispatched',
    'monitoring',
    'resolved',
    'false_alarm',
  ]

  it('mọi trạng thái backend đều có nhãn trung tính', () => {
    for (const s of ALL_STATUSES) {
      expect(STATUS_NEUTRAL[s], `thiếu nhãn cho "${s}"`).toBeTruthy()
    }
  })

  it('KHÔNG nhãn nào chứa từ nhạy cảm lộ nội dung vụ', () => {
    const FORBIDDEN = ['bạo lực', 'bạo', 'nạn nhân', 'tố cáo', 'báo cáo']
    for (const [key, label] of Object.entries(STATUS_NEUTRAL)) {
      for (const word of FORBIDDEN) {
        expect(
          label.toLowerCase().includes(word),
          `nhãn "${key}"="${label}" chứa từ nhạy cảm "${word}"`
        ).toBe(false)
      }
    }
  })

  it('monitoring = nhãn giống dispatched ("Đang theo dõi lớp học") — không phân biệt ra là đã có hành động', () => {
    expect(STATUS_NEUTRAL.monitoring).toBe(STATUS_NEUTRAL.dispatched)
  })
})
