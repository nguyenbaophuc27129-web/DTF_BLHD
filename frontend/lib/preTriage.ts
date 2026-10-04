/**
 * STEG-SHIELD — Pre-triage phía học sinh (client-side)
 *
 * Port từ backend/app/services/ai_engine.py (rule-based).
 * Chạy ngay trên máy học sinh để ước lượng cấp độ khẩn cấp trước khi
 * gửi → server điều phối ngay mà KHÔNG cần đọc nội dung (zero-knowledge).
 * Sau đó giáo viên decode → /analyze (PhoBERT) tinh chỉnh lại cấp độ.
 *
 * LƯU Ý: từ khóa phải đồng bộ với ai_engine.py — sửa 2 nơi cùng lúc.
 */

export interface PreTriageResult {
  /** 1–4, hoặc null nếu không có tín hiệu nào (frontend sẽ gửi null, server mặc định 1) */
  level: 1 | 2 | 3 | 4 | null
  violenceType: 'physical' | 'verbal' | 'social' | 'cyber' | 'psychological'
  matchedKeywords: string[]
  confidence: number
}

// Đồng bộ với ai_engine.py::_load_keywords
const LEVEL_1_KEYWORDS = [
  'mâu thuẫn', 'xích mích', 'cãi nhau', 'hiểu lầm',
  'không vui', 'bức xúc', 'không đồng tình',
]

const LEVEL_2_KEYWORDS = [
  'tẩy chay', 'nói xấu', 'bôi nhọ', 'đòn XK',
  'lạnh nhạt', 'làm ngơ', 'bỏ ngoài tai', 'coi thường',
  'không nói chuyện', 'cô lập', 'lạnh lùng',
]

const LEVEL_3_KEYWORDS = [
  'đe dọa', 'dọa nạt', 'quay phim', 'chụp hình',
  'blackmail', 'tống tiền', 'bêu rếu', 'lộ clip',
  'nhục mạ', 'xúc phạm', 'vũ khục', 'thương lượng',
  'danh dự', 'nhân phẩm', 'tự do',
]

const LEVEL_4_KEYWORDS = [
  'đánh', 'tát', 'đá', 'tấn công', 'bạo lực',
  'đau', 'thương', 'chảy máu', 'bầm',
  'đe dọa tính mạng', 'giết', 'tử', 'nguy hiểm',
  'vũ khí', 'dao', 'súng', 'hung khí',
]

const VIOLENCE_TYPE_KEYWORDS: Record<PreTriageResult['violenceType'], string[]> = {
  physical: ['đánh', 'tát', 'đá', 'tấn công', 'bạo lực', 'đau'],
  verbal: ['chửi', 'măng', 'nói xấu', 'bôi nhọ', 'xúc phạm'],
  social: ['tẩy chay', 'cô lập', 'lạnh nhạt', 'làm ngơ'],
  cyber: ['đàn em', 'nhóm', 'facebook', 'zalo', 'tiktok', 'lên mạng'],
  psychological: ['mỉa mai', 'châm chọc', 'thao túng', 'kiểm soát'],
}

const NEGATIVE_WORDS = ['đau', 'buồn', 'sợ', 'khủng', 'đáng', 'ghét', 'ghê', 'kinh']
const POSITIVE_WORDS = ['vui', 'hạnh phúc', 'thích', 'yêu', 'tốt', 'đẹp']

function ruleBasedSentiment(text: string): number {
  const neg = NEGATIVE_WORDS.filter((w) => text.includes(w)).length
  const pos = POSITIVE_WORDS.filter((w) => text.includes(w)).length
  if (neg + pos === 0) return 0
  return Math.max(-1, Math.min(1, (pos - neg) / (neg + pos)))
}

function countKeywords(text: string, keywords: string[], matched: string[]): number {
  let count = 0
  for (const kw of keywords) {
    if (text.includes(kw)) {
      count++
      if (!matched.includes(kw)) matched.push(kw)
    }
  }
  return count
}

/**
 * Phân loại cấp độ sơ bộ từ toàn bộ văn bản báo cáo.
 * Khớp logic ai_engine.py::_classify_level.
 */
export function preTriage(texts: (string | null | undefined)[]): PreTriageResult {
  const combined = texts
    .filter(Boolean)
    .join(' ')
    .toLowerCase()

  if (!combined.trim()) {
    return { level: null, violenceType: 'verbal', matchedKeywords: [], confidence: 0.3 }
  }

  const matched: string[] = []
  const scores = {
    1: countKeywords(combined, LEVEL_1_KEYWORDS, matched),
    2: countKeywords(combined, LEVEL_2_KEYWORDS, matched),
    3: countKeywords(combined, LEVEL_3_KEYWORDS, matched),
    4: countKeywords(combined, LEVEL_4_KEYWORDS, matched),
  }

  // Loại bạo lực
  const typeScores = Object.entries(VIOLENCE_TYPE_KEYWORDS).map(([type, kws]) => ({
    type,
    score: countKeywords(combined, kws, []),
  }))
  const violenceType = typeScores.reduce((a, b) => (b.score > a.score ? b : a))
    .type as PreTriageResult['violenceType']

  // Cấp độ — L4 ưu tiên cao nhất, L2 cần ≥2 từ khóa (giống backend)
  const sentiment = ruleBasedSentiment(combined)
  let level: 1 | 2 | 3 | 4 | null
  if (scores[4] > 0) level = 4
  else if (scores[3] > 0) level = 3
  else if (scores[2] >= 2) level = 2
  else if (scores[1] > 0 || sentiment < -0.3) level = 1
  else level = null

  const totalKeywords = scores[1] + scores[2] + scores[3] + scores[4]
  const confidence =
    totalKeywords === 0
      ? 0.5
      : Math.min(0.95, 0.5 + totalKeywords * 0.1 + Math.abs(sentiment) * 0.2)

  return {
    level,
    violenceType,
    matchedKeywords: matched.slice(0, 5),
    confidence: Math.round(confidence * 100) / 100,
  }
}
