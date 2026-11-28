/**
 * Test lib/preTriage.ts — khớp logic rule-based backend ai_engine.py.
 * Chạy: npm test
 */
import { describe, it, expect } from 'vitest'
import { preTriage } from '../preTriage'

describe('preTriage', () => {
  it('Câu L4 (bạo lực vật lý) → 4', () => {
    const r = preTriage([
      'Nó bị đánh bị thương chảy máu ở sân trường, chúng nó còn nói giết luôn',
    ])
    expect(r.level).toBe(4)
  })

  it('Câu L3 (đe dọa) → 3', () => {
    const r = preTriage(['Chúng nó đe dọa tống tiền và dọa bêu rếu clip của Nam'])
    expect(r.level).toBe(3)
  })

  it('Xích mích nhỏ → 1', () => {
    const r = preTriage(['Hai đứa cãi nhau vì hiểu lầm nhỏ, đang không vui'])
    expect(r.level).toBe(1)
  })

  it('L2 cần ≥2 từ khóa (tẩy chay + cô lập) → 2', () => {
    const r = preTriage(['Cả lớp tẩy chay và cô lập Minh suốt tuần nay'])
    expect(r.level).toBe(2)
  })

  it('Văn bản bình thường → null (không có tín hiệu)', () => {
    const r = preTriage(['Hôm nay lớp học bài toán vui vẻ'])
    expect(r.level).toBeNull()
  })

  it('Rỗng → null', () => {
    expect(preTriage([]).level).toBeNull()
  })

  it('Loại bạo lực: đánh → physical', () => {
    const r = preTriage(['Bị tát và đánh ngay trước lớp'])
    expect(r.violenceType).toBe('physical')
  })
})
