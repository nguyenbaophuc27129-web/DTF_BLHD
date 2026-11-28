/**
 * STEG-SHIELD — XAI tô đỏ (P0-2 / U5 cẩm nang 3 mảng)
 *
 * Tách các cụm từ key_phrases mà AI (PhoBERT + XAI) nhận diện là tín hiệu rủi ro
 * ngay trong câu mô tả/tin nhắn đã giải mã → dashboard bọc nền đỏ <mark>.
 *
 * Hàm THUẦN LOGIC (không React) để test được bằng vitest;
 * component chỉ việc map segment → <mark>.
 *
 * Nguyên tắc khớp (giống bản inline trước đây trong trang chi tiết):
 *  - cụm dài hơn được ưu tiên khớp trước (tránh cụm ngắn che mất cụm dài)
 *  - khớp KHÔNG phân biệt hoa/thường
 *  - cụm rỗng/không hợp lệ bị bỏ qua; text rỗng → trả nguyên đoạn
 */

export interface TextSegment {
  text: string
  hit: boolean
}

export function splitByPhrases(text: string, phrases: string[]): TextSegment[] {
  if (!text) return [{ text: '', hit: false }]

  const unique = [...new Set((phrases || []).map((p) => p.trim()).filter(Boolean))]
    .sort((a, b) => b.length - a.length)
  if (unique.length === 0) return [{ text, hit: false }]

  const escaped = unique.map((p) => p.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'))
  const re = new RegExp(`(${escaped.join('|')})`, 'gi')
  const phraseSet = new Set(unique.map((p) => p.toLowerCase()))

  return text.split(re).map((part) => ({
    text: part,
    hit: phraseSet.has(part.toLowerCase()),
  }))
}

/** Số cụm thực sự xuất hiện trong text (để hiển thị "N tín hiệu rủi ro"). */
export function countHits(segments: TextSegment[]): number {
  return segments.filter((s) => s.hit).length
}
