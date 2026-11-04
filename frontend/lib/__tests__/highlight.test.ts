import { describe, it, expect } from 'vitest'
import { splitByPhrases, countHits } from '../highlight'

describe('splitByPhrases — XAI tô đỏ', () => {
  it('tô đúng cụm trong câu Cấp 4 rõ ràng', () => {
    const segs = splitByPhrases('Mai tan học ở lại có quà, không thì tao đánh mày', [
      'ở lại có quà',
    ])
    expect(segs).toHaveLength(3)
    expect(segs[0].hit).toBe(false)
    expect(segs[1].text).toBe('ở lại có quà')
    expect(segs[1].hit).toBe(true)
    expect(countHits(segs)).toBe(1)
  })

  it('câu Cấp 3 ẩn ý: khớp không phân biệt hoa/thường, ưu tiên cụm dài hơn', () => {
    const segs = splitByPhrases('Ở Lại Có Quà nha mày, biết đấy', [
      'quà', // ngắn
      'Ở Lại Có Quà', // dài — phải thắng cụm ngắn
    ])
    const hit = segs.find((s) => s.hit)
    expect(hit?.text).toBe('Ở Lại Có Quà')
    expect(countHits(segs)).toBe(1)
  })

  it('an toàn với đầu vào rác: text rỗng, cụm rỗng, cụm không có trong text', () => {
    expect(splitByPhrases('', ['abc'])).toEqual([{ text: '', hit: false }])
    expect(splitByPhrases('câu thường', [])).toEqual([{ text: 'câu thường', hit: false }])
    expect(splitByPhrases('câu thường', ['', '  '])).toEqual([
      { text: 'câu thường', hit: false },
    ])
    expect(splitByPhrases('không có gì', ['xyz'])).toEqual([
      { text: 'không có gì', hit: false },
    ])
    // ký tự đặc biệt regex (dấu chấm, ngoặc) trong cụm không làm vỡ
    const segs = splitByPhrases('phiền ghê, 100.000đ (ngay) nhé', ['100.000đ (ngay)'])
    expect(countHits(segs)).toBe(1)
    expect(segs.find((s) => s.hit)?.text).toBe('100.000đ (ngay)')
  })
})
