import { describe, it, expect } from 'vitest'
import { slaState, SLA_XU_LY_GIO } from '../sla'

const T0 = new Date('2026-11-06T08:00:00Z') // mốc cố định để test ổn định

describe('SLA countdown', () => {
  it('cấp 4 (khẩn) có SLA ngắn nhất 24h — đúng bảng hạn xử lý', () => {
    expect(SLA_XU_LY_GIO[4]).toBe(24)
    expect(SLA_XU_LY_GIO[3]).toBe(48)
  })

  it('vừa nộp → tone ok, đủ thời gian', () => {
    const s = slaState(4, T0.toISOString(), new Date(T0.getTime() + 2 * 3600_000))
    expect(s.tone).toBe('ok')
    expect(s.label).toBe('Còn 22h')
    expect(s.ratioLeft).toBeCloseTo(22 / 24, 5)
  })

  it('còn dưới 25% → chuyển warn (vàng)', () => {
    const s = slaState(4, T0.toISOString(), new Date(T0.getTime() + 19 * 3600_000))
    expect(s.tone).toBe('warn')
    expect(s.label).toBe('Còn 5h')
  })

  it('hết hạn → tone over + chữ "Quá hạn"', () => {
    const s = slaState(2, T0.toISOString(), new Date(T0.getTime() + 50 * 3600_000))
    expect(s.tone).toBe('over')
    expect(s.label).toBe('Quá hạn 2h')
  })

  it('còn dưới 1 giờ hiển thị theo phút', () => {
    const s = slaState(4, T0.toISOString(), new Date(T0.getTime() + 23.5 * 3600_000))
    expect(s.tone).toBe('warn')
    expect(s.label).toBe("Còn 30'")
  })

  it('level null → mặc định theo cấp 1 (không vỡ khi thiếu dữ liệu)', () => {
    const s = slaState(null, T0.toISOString(), T0)
    expect(s.totalHours).toBe(24)
    expect(s.tone).toBe('ok')
  })
})
