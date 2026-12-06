/**
 * STEG-SHIELD — Trang chi tiết báo cáo (dashboard)
 *
 * Server KHÔNG có plaintext. Trang này:
 *   1. Xin signed URL (backend đã audit mỗi lần xem)
 *   2. Tải ảnh stego → kiểm tra SHA-256 (tính toàn vẹn)
 *   3. Trích LSB container SGSH → giải mã AES bằng mã bảo mật trường
 *      (nhập 1 lần/phân trình duyệt, PanicProvider tự xóa khi panic)
 *   4. "Phân tích AI" → PhoBERT tinh chỉnh cấp độ → tự tái điều phối nếu nâng cấp
 */
'use client'

import { useState, useEffect, useCallback, useRef } from 'react'
import { useRouter } from 'next/navigation'
import Link from 'next/link'
import { motion } from 'framer-motion'
import {
  ArrowLeft, KeyRound, ShieldCheck, ShieldAlert, ShieldX, Cpu, CheckCircle2,
  AlertTriangle, Loader2, ThumbsUp, ThumbsDown, Eye, HeartHandshake, Volume2, Lightbulb,
} from 'lucide-react'
import { api, ReportDetailResponse, AnalysisResult, DecodedEvidence } from '@/lib/api'
import { decryptJson, deriveAesSecret } from '@/lib/crypto'
import { extractPayloadFromStego } from '@/lib/stego'
import { splitByPhrases } from '@/lib/highlight'
import { slaState, SLA_TONE_STYLE } from '@/lib/sla'
import { getToken, ensureSchoolKey } from '@/lib/session'
import { STATUS_NEUTRAL } from '@/lib/labels'

const SLUG = process.env.NEXT_PUBLIC_PILOT_SLUG || 'dvt-pilot'

const LEVEL_STYLE: Record<number, { chip: string; label: string }> = {
  1: { chip: 'bg-green-100 text-green-700 border-green-300', label: 'Cấp 1 · Mâu thuẫn nhỏ' },
  2: { chip: 'bg-yellow-100 text-yellow-700 border-yellow-300', label: 'Cấp 2 · Tẩy chay/nói xấu' },
  3: { chip: 'bg-orange-100 text-orange-700 border-orange-300', label: 'Cấp 3 · Đe dọa danh dự' },
  4: { chip: 'bg-red-100 text-red-700 border-red-300', label: 'Cấp 4 · Bạo lực vật lý' },
}
const VIOLENCE_LABEL: Record<string, string> = {
  physical: 'Vật lý', verbal: 'Ngôn từ', social: 'Cô lập/tẩy chay',
  cyber: 'Trên mạng', psychological: 'Tâm lý',
}

type DecodeState = 'idle' | 'wrongCode' | 'noStego' | 'decryptFail' | 'ok'

const getInterventionScript = (level: number, violenceType?: string) => {
  switch (level) {
    case 4:
      return {
        title: 'Kịch bản can thiệp khẩn cấp (Độ lộ 1–2 / Bảo vệ tuyệt đối nạn nhân)',
        steps: [
          'Trích xuất camera hành lang / khu vực liên quan dưới danh nghĩa "Kiểm tra nề nếp toàn trường định kỳ" để tình cờ ghi nhận sự việc, tuyệt đối không triệu tập học sinh ngay tại lớp.',
          'Ban giám hiệu phối hợp Giáo viên chủ nhiệm gặp riêng từng học sinh trong phòng tư vấn kín, không đối chất trực tiếp khi đối tượng bạo lực đang kích động.',
          'Kích hoạt quy trình an toàn nạn nhân theo Nghị định 80/2017/NĐ-CP; thông báo phụ huynh hai bên với biên bản sự vụ khách quan.',
          'Nếu có dấu hiệu hung khí, thương tích hoặc tống tiền: Thông báo ngay Công an khu vực theo đường dây nóng khẩn cấp.'
        ]
      }
    case 3:
      return {
        title: 'Kịch bản can thiệp bảo vệ danh dự & tâm lý (Độ lộ 1)',
        steps: [
          'Chuyên viên tâm lý trường mời riêng học sinh bị nhắm đến dưới lý do "Khảo sát định hướng học tập / tâm lý đầu năm" để lắng nghe và ổn định tinh thần.',
          'Lập biên bản ghi nhận hành vi đe dọa / bêu xấu trên không gian mạng, yêu cầu học sinh vi phạm gỡ bỏ nội dung dưới sự giám sát của GVCN và Phụ huynh.',
          'Bảo mật tuyệt đối danh tính học sinh đã cung cấp bằng chứng để ngăn chặn nguy cơ bị trả thù thứ cấp.'
        ]
      }
    case 2:
      return {
        title: 'Kịch bản can thiệp bạo lực trắng & tẩy chay đám đông (Độ lộ 0)',
        steps: [
          'GVCN tổ chức sinh hoạt chuyên đề lớp về "Văn hóa ứng xử & tình bạn học đường", không chỉ trích cá nhân mà định hướng lại dư luận lớp.',
          'Giao bài tập nhóm hoặc hoạt động ngoại khóa có sự phân chia lại nhóm bạn để phá vỡ cấu trúc cô lập.',
          'Tăng cường quan sát tự nhiên qua đội ngũ cán sự lớp và camera học đường.'
        ]
      }
    default:
      return {
        title: 'Kịch bản ghi nhận thầm lặng & theo dõi mầm mống (Độ lộ 0)',
        steps: [
          'Ghi nhận sự việc vào hệ thống giám sát thầm lặng, tiếp tục gom nhặt dữ liệu tín hiệu yếu.',
          'GVCN theo dõi biểu hiện tương tác giữa các học sinh trong các tiết học.',
          'Nếu xuất hiện thêm 2 báo cáo tương tự trong 30 ngày, hệ thống sẽ tự động kích hoạt Cảnh báo Vàng can thiệp sớm.'
        ]
      }
  }
}

export default function ReportDetailPage() {
  const router = useRouter()
  // Route tĩnh /dashboard/reports/view?id=... — đọc id từ query string
  // (route động [id] + useParams không tương thích output: export cho hosting tĩnh)
  const [reportId, setReportId] = useState('')
  useEffect(() => {
    setReportId(new URLSearchParams(window.location.search).get('id') || '')
  }, [])

  const [report, setReport] = useState<ReportDetailResponse | null>(null)
  const [error, setError] = useState<string | null>(null)

  // Giải mã client-side
  const [needCode, setNeedCode] = useState(false)
  const [codeInput, setCodeInput] = useState('')
  const [decodeState, setDecodeState] = useState<DecodeState>('idle')
  const [decodeMsg, setDecodeMsg] = useState('')
  const [evidence, setEvidence] = useState<DecodedEvidence | null>(null)
  const [integrity, setIntegrity] = useState<'unknown' | 'ok' | 'bad'>('unknown')
  const [stegoThumb, setStegoThumb] = useState<string | null>(null)

  // AI
  const [analyzing, setAnalyzing] = useState(false)
  const [analysis, setAnalysis] = useState<AnalysisResult | null>(null)
  const [analysisError, setAnalysisError] = useState<string | null>(null)

  // Workflow
  const [savingStatus, setSavingStatus] = useState(false)
  // 4.1 — chế độ "Chỉ ghi nhận – theo dõi" + đếm mẫu hình lặp (30 ngày)
  const [patternCount, setPatternCount] = useState<number | null>(null)

  // Feedback chấm lại AI (4.1)
  const [fbSending, setFbSending] = useState(false)
  const [fbDone, setFbDone] = useState(false)
  const [fbError, setFbError] = useState<string | null>(null)
  const [fbLevel, setFbLevel] = useState('')

  const decodedForAnalysisRef = useRef<DecodedEvidence | null>(null)

  const askSecret = useCallback(
    () => new Promise<string>((resolve) => {
      setNeedCode(true)
      ;(window as any).__resolveSecret = (code: string) => {
        setNeedCode(false)
        resolve(code)
      }
    }),
    []
  )

  // 1. Load metadata + signed URL
  useEffect(() => {
    const token = getToken()
    if (!token || !reportId) return
    api.getReport(token, reportId)
      .then((r) => {
        setReport(r)
        if (r.analysis) setAnalysis(r.analysis)
      })
      .catch((err) => {
        if (err.status === 401) router.replace('/dashboard/login')
        else setError(err.message)
      })
  }, [reportId, router])

  // 3. Phân tích AI — đặt TRƯỚC runDecode để giải mã xong tự chạy phân tích
  const handleAnalyze = useCallback(async () => {
    const token = getToken()
    const ev = decodedForAnalysisRef.current
    if (!token || !ev) return
    setAnalyzing(true)
    setAnalysisError(null)
    try {
      const result = await api.analyzeReportServer(token, reportId, {
        messages: ev.messages ?? [],
        description: ev.description ?? null,
      })
      setAnalysis(result)
      setReport((prev) => prev ? { ...prev, level: Number(result.level), analysis: result } : prev)
    } catch (err: any) {
      setAnalysisError(err.message)
    } finally {
      setAnalyzing(false)
    }
  }, [reportId])

  // 2. Decode flow — chạy khi có report + có/không cần nhập mã
  const runDecode = useCallback(async () => {
    if (!report) return
    setDecodeState('idle')
    setDecodeMsg('')
    try {
      const school = await api.getSchoolPublic(SLUG)
      const key = await ensureSchoolKey(SLUG, school.kdf_salt, askSecret)
      if (!key) return

      // Tải ảnh từ signed URL + kiểm tra hash
      const res = await fetch(report.signed_url)
      if (!res.ok) throw new Error('Không tải được ảnh từ kho riêng tư')
      const buf = await res.arrayBuffer()
      const digest = await crypto.subtle.digest('SHA-256', buf)
      const hex = Array.from(new Uint8Array(digest))
        .map((b) => b.toString(16).padStart(2, '0')).join('')
      setIntegrity(hex === report.image_sha256 ? 'ok' : 'bad')

      const blob = new Blob([buf], { type: 'image/png' })
      const dataUrl = await new Promise<string>((resolve) => {
        const fr = new FileReader()
        fr.onload = () => resolve(fr.result as string)
        fr.readAsDataURL(blob)
      })
      setStegoThumb(dataUrl)

      // Trích LSB
      const payload = await extractPayloadFromStego(dataUrl)
      if (!payload) {
        setDecodeState('noStego')
        setDecodeMsg(
          'Ảnh này KHÔNG chứa dấu hiệu giấu tin SGSH — có thể là ảnh thường (báo cáo nhầm) hoặc dữ liệu đã hỏng.'
        )
        return
      }

      // Giải mã AES
      try {
        const decoded = await decryptJson<DecodedEvidence>(key, payload)
        setEvidence(decoded)
        decodedForAnalysisRef.current = decoded
        setDecodeState('ok')
        // Tự chạy phân tích AI ngay sau khi giải mã lần đầu
        // (demo <60s: mở báo cáo là thấy từ khóa đỏ, không phải bấm thêm nút)
        if (!report.analysis) void handleAnalyze()
      } catch {
        setDecodeState('decryptFail')
        setDecodeMsg(
          'Giải mã thất bại — mã bảo mật chưa đúng hoặc trường đã đổi mã (key_version).'
        )
      }
    } catch (err: any) {
      setDecodeState('decryptFail')
      setDecodeMsg(err.message || 'Lỗi không xác định khi giải mã')
    }
  }, [report, askSecret, handleAnalyze])

  useEffect(() => {
    if (report) runDecode()
  }, [report, runDecode])

  const handleCodeSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    const resolver = (window as any).__resolveSecret
    if (codeInput.trim() && resolver) resolver(codeInput.trim())
  }

  // 4. Workflow — B3 quy trình 5 bước: nạn nhân định tốc độ (hành động / chỉ ghi nhận)
  const handleStatus = async (status: string) => {
    const token = getToken()
    if (!token) return
    setSavingStatus(true)
    try {
      const res = await api.updateReportStatus(token, reportId, status)
      setReport((prev) => (prev ? { ...prev, status } : prev))
      if (status === 'monitoring' && typeof res?.pattern_count === 'number') {
        setPatternCount(res.pattern_count)
      }
    } catch (err: any) {
      setAnalysisError(err.message)
    } finally {
      setSavingStatus(false)
    }
  }

  // 5. Chấm lại AI (vòng lặp retrain)
  const handleFeedback = async (isCorrect: boolean, contribute: boolean) => {
    const token = getToken()
    if (!token) return
    if (!isCorrect && !fbLevel) {
      setFbError('Hãy chọn cấp độ đúng của bạn')
      return
    }
    setFbSending(true)
    setFbError(null)
    try {
      await api.submitFeedback(token, reportId, {
        is_correct: isCorrect,
        suggested_level: isCorrect ? null : Number(fbLevel),
        sample_text: contribute
          ? [
              decodedForAnalysisRef.current?.description || '',
              ...(decodedForAnalysisRef.current?.messages || []),
            ].filter(Boolean).join(' | ')
          : null,
        contribute_text: contribute,
      })
      setFbDone(true)
    } catch (err: any) {
      setFbError(err.message)
    } finally {
      setFbSending(false)
    }
  }

  if (error) {
    return <ErrorBox message={error} />
  }
  if (!report) {
    return (
      <div className="flex items-center gap-3 text-slate-500 p-8 justify-center">
        <Loader2 className="animate-spin" size={18} /> Đang tải báo cáo…
      </div>
    )
  }

  const level = Number(report.level ?? 1)
  const lvl = LEVEL_STYLE[level] ?? LEVEL_STYLE[1]

  return (
    <div className="max-w-5xl mx-auto space-y-4">
      {/* Header */}
      <div className="flex items-center gap-3">
        <Link href="/dashboard" className="p-2 hover:bg-white rounded-lg text-slate-500">
          <ArrowLeft size={18} />
        </Link>
        <h1 className="font-mono font-bold text-lg text-slate-800">
          #{report.id.slice(0, 8).toUpperCase()}
        </h1>
        <span className={`text-xs font-bold px-3 py-1 rounded-full border ${lvl.chip}`}>
          {lvl.label}
        </span>
        <span className="text-xs text-slate-400">
          {new Date(report.created_at).toLocaleString('vi-VN')}
        </span>
        {report.status !== 'resolved' && report.status !== 'false_alarm' && (
          <span
            className={`ml-auto text-xs font-semibold border rounded-full px-3 py-1 ${
              SLA_TONE_STYLE[slaState(report.level, report.created_at).tone]
            }`}
          >
            SLA: {slaState(report.level, report.created_at).label}
          </span>
        )}
      </div>

      {/* Nhập mã bảo mật nếu chưa có */}
      {needCode && (
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}
          className="bg-white border border-slate-200 rounded-xl p-6">
          <form onSubmit={handleCodeSubmit} className="flex items-center gap-3 max-w-md mx-auto">
            <KeyRound className="text-blue-500 shrink-0" size={22} />
            <input
              type="password"
              value={codeInput}
              onChange={(e) => setCodeInput(e.target.value)}
              placeholder="Mã bảo mật trường…"
              autoFocus
              className="flex-1 px-4 py-2.5 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none"
            />
            <button type="submit" className="px-4 py-2.5 bg-blue-600 text-white rounded-lg font-semibold">
              Mở
            </button>
          </form>
        </motion.div>
      )}

      {/* Trạng thái giải mã */}
      {decodeState === 'noStego' && (
        <Banner tone="warn" icon={<ShieldAlert size={18} />} text={decodeMsg} />
      )}
      {decodeState === 'decryptFail' && (
        <Banner tone="warn" icon={<ShieldX size={18} />} text={decodeMsg} />
      )}
      {decodeState === 'ok' && (
        <Banner
          tone="ok"
          icon={<ShieldCheck size={18} />}
          text={
            integrity === 'ok'
              ? 'Giải mã thành công · Ảnh nguyên vẹn (SHA-256 khớp)'
              : 'Giải mã thành công · ⚠️ Hash ảnh KHÔNG khớp — ảnh có thể đã bị thay đổi!'
          }
        />
      )}

      <div className="grid grid-cols-1 lg:grid-cols-5 gap-4">
        {/* Cột trái: ảnh stego + metadata */}
        <div className="lg:col-span-2 space-y-4">
          <div className="bg-white border border-slate-200 rounded-xl p-4">
            <p className="text-xs font-semibold text-slate-400 uppercase mb-2">Ảnh nộp (bình thường với người ngoài)</p>
            {stegoThumb ? (
              // eslint-disable-next-line @next/next/no-img-element
              <img src={stegoThumb} alt="Ảnh stego" className="w-full rounded-lg border border-slate-100" />
            ) : (
              <div className="h-40 bg-slate-50 rounded-lg animate-pulse" />
            )}
            <div className="mt-3 space-y-1 text-xs text-slate-500 font-mono break-all">
              <p>SHA-256: {report.image_sha256.slice(0, 24)}…</p>
              {integrity !== 'unknown' && (
                <p className={integrity === 'ok' ? 'text-green-600' : 'text-red-600'}>
                  {integrity === 'ok' ? '✓ Nguyên vẹn' : '✗ Bị thay đổi!'}
                </p>
              )}
            </div>
          </div>

          {/* Workflow — quy trình 5 bước B3/B4 (nạn nhân định tốc độ + thang độ lộ) */}
          <div className="bg-white border border-slate-200 rounded-xl p-4 space-y-2">
            <p className="text-xs font-semibold text-slate-400 uppercase">Quyết định xử lý — nạn nhân định tốc độ</p>
            <div className="flex flex-wrap gap-2">
              <button
                onClick={() => handleStatus('monitoring')}
                disabled={savingStatus || report.status === 'monitoring'}
                className="flex items-center gap-1.5 px-3 py-2 bg-blue-50 text-blue-700 border border-blue-200 rounded-lg text-sm font-medium hover:bg-blue-100 disabled:opacity-40"
              >
                <Eye size={15} /> Chỉ ghi nhận – theo dõi
              </button>
              <button
                onClick={() => handleStatus('resolved')}
                disabled={savingStatus || report.status === 'resolved'}
                className="flex items-center gap-1.5 px-3 py-2 bg-green-600 text-white rounded-lg text-sm font-medium disabled:opacity-40"
              >
                <CheckCircle2 size={15} /> Đánh dấu đã giải quyết
              </button>
              <button
                onClick={() => handleStatus('false_alarm')}
                disabled={savingStatus || report.status === 'false_alarm'}
                className="flex items-center gap-1.5 px-3 py-2 bg-slate-500 text-white rounded-lg text-sm font-medium disabled:opacity-40"
              >
                <ShieldX size={15} /> Báo cáo nhầm
              </button>
            </div>
            <p className="text-xs text-slate-400">
              Nhãn hiển thị: {STATUS_NEUTRAL[report.status] ?? report.status}
              <span className="text-slate-300"> — nhãn trung tính, người ngoài nhìn màn hình không đọc ra nội dung vụ</span>
            </p>
            {report.status === 'monitoring' && (
              <div className="text-xs bg-blue-50 border border-blue-200 text-blue-700 rounded-lg px-3 py-2 space-y-1">
                <p className="font-semibold">Chế độ CHỈ GHI NHẬN — chưa có bất kỳ hành động nào lộ ra ngoài.</p>
                <p>
                  Hệ thống đếm mẫu hình lặp theo cấp độ trong 30 ngày.
                  {patternCount !== null && (
                    <> Hiện có <b>{patternCount}</b> trường hợp cùng cấp trong 30 ngày
                      {patternCount >= 3
                        ? ' — mẫu hình LẶP LẠI: đủ điều kiện cân nhắc biện pháp độ lộ 0–1 (quan sát tự nhiên, chuyên đề chung cả lớp).'
                        : ' — chưa đủ ngưỡng mẫu hình lặp, tiếp tục ghi nhận thầm lặng.'}
                    </>
                  )}
                </p>
              </div>
            )}
          </div>
        </div>

        {/* Cột phải: bằng chứng giải mã + AI */}
        <div className="lg:col-span-3 space-y-4">
          <div className="bg-white border border-slate-200 rounded-xl p-5">
            <div className="flex items-center justify-between mb-3">
              <p className="text-xs font-semibold text-slate-400 uppercase">Bằng chứng đã giải mã (chỉ trên máy bạn)</p>
              <button
                onClick={runDecode}
                disabled={needCode}
                className="text-xs text-blue-600 hover:underline disabled:opacity-40"
              >
                Giải mã lại
              </button>
            </div>

            {decodeState !== 'ok' ? (
              <div className="h-32 flex items-center justify-center text-sm text-slate-400">
                {needCode ? 'Nhập mã bảo mật để xem bằng chứng…' : 'Chưa giải mã được'}
              </div>
            ) : (
              <div className="space-y-4">
                {analyzing && (
                  <p className="flex items-center gap-2 text-xs text-slate-500">
                    <Loader2 size={13} className="animate-spin" /> AI đang phân tích nội dung…
                  </p>
                )}

                {/* Học sinh tự nguyện yêu cầu liên hệ (P1-1) */}
                {evidence?.contact && (
                  <div className="bg-blue-50 border border-blue-200 rounded-lg p-3.5 flex items-start gap-3">
                    <HeartHandshake className="text-blue-600 shrink-0 mt-0.5" size={18} />
                    <div className="min-w-0 flex-1">
                      <p className="text-[11px] font-bold text-blue-900 uppercase tracking-wide">
                        Học sinh tự nguyện yêu cầu / đồng ý liên hệ hỗ trợ
                      </p>
                      <p className="text-sm font-semibold text-blue-800 mt-1 break-words">
                        {evidence.contact}
                      </p>
                      <p className="text-[11px] text-blue-600 mt-0.5">
                        Thông tin được mã hóa ngay trên máy học sinh, chỉ Ban giám hiệu giải mã mới đọc được.
                      </p>
                    </div>
                  </div>
                )}

                {(analysis?.key_phrases?.length ?? 0) > 0 && (
                  <p className="text-[11px] text-red-600">
                    <span className="inline-block w-2.5 h-2.5 bg-red-500 rounded-sm align-middle mr-1.5" />
                    Đỏ = cụm từ AI (PhoBERT + XAI) nhận diện là tín hiệu rủi ro trong lời kể
                  </p>
                )}
                {evidence?.description && (
                  <div className="bg-slate-50 rounded-lg p-3">
                    <p className="text-[11px] font-semibold text-slate-400 uppercase mb-1">Mô tả</p>
                    <p className="text-sm text-slate-800 whitespace-pre-wrap">
                      {highlightText(evidence.description, analysis?.key_phrases ?? [])}
                    </p>
                  </div>
                )}
                {evidence?.messages?.filter(Boolean).map((m, i) => (
                  <div key={i} className="bg-blue-50 rounded-lg p-3">
                    <p className="text-[11px] font-semibold text-blue-400 uppercase mb-1">Tin nhắn {i + 1}</p>
                    <p className="text-sm text-slate-800 whitespace-pre-wrap">
                      {highlightText(m, analysis?.key_phrases ?? [])}
                    </p>
                  </div>
                ))}

                {/* Bằng chứng ghi âm (P1-2) */}
                {evidence?.audios && evidence.audios.length > 0 && (
                  <div className="bg-slate-50 border border-slate-200 rounded-lg p-3">
                    <p className="text-[11px] font-semibold text-slate-500 uppercase mb-2 flex items-center gap-1.5">
                      <Volume2 size={14} className="text-blue-600" />
                      Bằng chứng ghi âm giọng nói ({evidence.audios.length})
                    </p>
                    {evidence.audios.map((src, i) => (
                      <audio key={i} controls src={src} className="w-full h-9 mb-1" />
                    ))}
                  </div>
                )}

                {evidence?.images && evidence.images.length > 0 && (
                  <div>
                    <p className="text-[11px] font-semibold text-slate-400 uppercase mb-2">
                      Ảnh trong bằng chứng ({evidence.images.length})
                    </p>
                    <div className="grid grid-cols-3 gap-2">
                      {evidence.images.map((src, i) => (
                        // eslint-disable-next-line @next/next/no-img-element
                        <img key={i} src={src} alt={`Bằng chứng ${i + 1}`}
                          className="w-full h-28 object-cover rounded-lg border border-slate-100" />
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>

          {/* AI Analysis */}
          <div className="bg-white border border-slate-200 rounded-xl p-5">
            <div className="flex items-center justify-between mb-3">
              <p className="text-xs font-semibold text-slate-400 uppercase flex items-center gap-1.5">
                <Cpu size={13} /> Phân tích AI (PhoBERT)
              </p>
              <button
                onClick={handleAnalyze}
                disabled={analyzing || decodeState !== 'ok'}
                className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg text-sm font-semibold disabled:opacity-40"
              >
                {analyzing ? <Loader2 size={15} className="animate-spin" /> : <Cpu size={15} />}
                {analysis ? 'Phân tích lại' : 'Phân tích AI'}
              </button>
            </div>

            {analysisError && (
              <p className="text-sm text-red-600 bg-red-50 rounded-lg px-3 py-2 mb-3">{analysisError}</p>
            )}

            {!analysis ? (
              <p className="text-sm text-slate-400 py-6 text-center">
                Chạy phân tích để tinh chỉnh cấp độ khẩn cấp — nếu AI nâng cấp,
                hệ thống tự động thông báo cho BGH.
              </p>
            ) : (
              <motion.div initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} className="space-y-3">
                <div className="flex flex-wrap items-center gap-2">
                  <span className={`text-xs font-bold px-3 py-1.5 rounded-full border ${
                    (LEVEL_STYLE[Number(analysis.level)] ?? LEVEL_STYLE[1]).chip
                  }`}>
                    {(LEVEL_STYLE[Number(analysis.level)] ?? LEVEL_STYLE[1]).label}
                  </span>
                  <span className="text-xs bg-slate-100 text-slate-600 px-3 py-1.5 rounded-full">
                    {VIOLENCE_LABEL[analysis.violence_type] ?? analysis.violence_type}
                  </span>
                  <span className="text-xs text-slate-400">
                    Tin cậy: {Math.round((analysis.confidence ?? 0) * 100)}%
                  </span>
                </div>

                {analysis.outcome?.escalated && (
                  <div className="flex items-start gap-2 bg-red-50 border border-red-200 text-red-700 rounded-lg px-3 py-2 text-sm">
                    <AlertTriangle size={16} className="mt-0.5 shrink-0" />
                    <span>
                      AI đã NÂNG CẤP mức độ — hệ thống tự điều phối lại tới:{' '}
                      {analysis.outcome.dispatched_to.map((r) => r.toUpperCase()).join(', ')}
                    </span>
                  </div>
                )}

                <p className="text-sm text-slate-700">{analysis.recommendation}</p>

                {analysis.key_phrases?.length > 0 && (
                  <div className="flex flex-wrap gap-1.5">
                    {analysis.key_phrases.map((p) => (
                      <span key={p} className="text-xs bg-orange-50 text-orange-600 border border-orange-200 px-2 py-0.5 rounded-full">
                        “{p}”
                      </span>
                    ))}
                  </div>
                )}

                {/* Kịch bản Can thiệp Trắng (AI Intervention Scripts — TẦNG 4) */}
                <div className="mt-4 p-4 bg-emerald-50/80 border border-emerald-200 rounded-lg">
                  <div className="flex items-center gap-2 text-emerald-900 font-bold text-xs mb-1.5 uppercase tracking-wide">
                    <Lightbulb size={16} className="text-emerald-600 shrink-0" />
                    {getInterventionScript(Number(analysis.level || level), analysis.violence_type).title}
                  </div>
                  <p className="text-[11px] text-emerald-800 mb-2.5">
                    Khuyến nghị can thiệp thông minh nhằm xử lý dứt điểm sự việc mà <b>KHÔNG làm lộ danh tính người báo cáo</b>:
                  </p>
                  <ul className="space-y-1.5 text-xs text-slate-700">
                    {getInterventionScript(Number(analysis.level || level), analysis.violence_type).steps.map((step, idx) => (
                      <li key={idx} className="flex items-start gap-2">
                        <span className="w-4 h-4 rounded-full bg-emerald-200 text-emerald-800 font-bold flex items-center justify-center shrink-0 text-[10px] mt-0.5">
                          {idx + 1}
                        </span>
                        <span className="leading-relaxed">{step}</span>
                      </li>
                    ))}
                  </ul>
                </div>

                {/* Chấm lại AI — dữ liệu giúp model càng ngày càng đúng */}
                {!fbDone ? (
                  <div className="border-t border-slate-100 pt-3 mt-1">
                    <p className="text-[11px] font-semibold text-slate-400 uppercase mb-2">
                      AI đúng chưa? (giúp cải thiện model)
                    </p>
                    {fbError && <p className="text-xs text-red-600 mb-2">{fbError}</p>}
                    <div className="flex flex-wrap items-center gap-2">
                      <button
                        onClick={() => handleFeedback(true, true)}
                        disabled={fbSending}
                        className="flex items-center gap-1.5 px-3 py-1.5 bg-green-50 text-green-700 border border-green-200 rounded-lg text-xs font-medium hover:bg-green-100 disabled:opacity-40"
                      >
                        <ThumbsUp size={13} /> Đúng — đóng góp dữ liệu
                      </button>
                      <button
                        onClick={() => handleFeedback(true, false)}
                        disabled={fbSending}
                        className="flex items-center gap-1.5 px-3 py-1.5 bg-slate-50 text-slate-600 border border-slate-200 rounded-lg text-xs font-medium hover:bg-slate-100 disabled:opacity-40"
                      >
                        <ThumbsUp size={13} /> Đúng (không đóng góp)
                      </button>
                      <span className="text-xs text-slate-400">hoặc</span>
                      <select
                        value={fbLevel}
                        onChange={(e) => setFbLevel(e.target.value)}
                        className="text-xs border border-slate-200 rounded-lg px-2 py-1.5"
                      >
                        <option value="">Cấp đúng là…</option>
                        {[1, 2, 3, 4].map((l) => (
                          <option key={l} value={l}>{LEVEL_STYLE[l]?.label ?? `Cấp ${l}`}</option>
                        ))}
                      </select>
                      <button
                        onClick={() => handleFeedback(false, true)}
                        disabled={fbSending || !fbLevel}
                        className="flex items-center gap-1.5 px-3 py-1.5 bg-orange-50 text-orange-700 border border-orange-200 rounded-lg text-xs font-medium hover:bg-orange-100 disabled:opacity-40"
                      >
                        <ThumbsDown size={13} /> Sai — gửi sửa lại
                      </button>
                    </div>
                    <p className="text-[10px] text-slate-400 mt-1.5">
                      "Đóng góp dữ liệu" = gửi kèm nội dung đã giải mã để huấn luyện lại model (chỉ khi bạn đồng ý).
                    </p>
                  </div>
                ) : (
                  <p className="flex items-center gap-1.5 text-xs text-green-600 border-t border-slate-100 pt-3">
                    <CheckCircle2 size={14} /> Cảm ơn — đánh giá của bạn đã được ghi nhận để cải thiện model.
                  </p>
                )}
              </motion.div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

function Banner({ tone, icon, text }: { tone: 'ok' | 'warn' | 'info'; icon: React.ReactNode; text: string }) {
  const palette =
    tone === 'ok'
      ? 'bg-green-50 border-green-200 text-green-700'
      : tone === 'info'
        ? 'bg-blue-50 border-blue-200 text-blue-700'
        : 'bg-amber-50 border-amber-200 text-amber-700'
  return (
    <motion.div
      initial={{ opacity: 0, y: -6 }}
      animate={{ opacity: 1, y: 0 }}
      className={`flex items-start gap-2.5 rounded-xl px-4 py-3 text-sm border ${palette}`}
    >
      <span className="mt-0.5">{icon}</span>
      <span>{text}</span>
    </motion.div>
  )
}

/**
 * XAI tô đỏ (P0-2): bôi các cụm từ key_phrases mà AI nhận diện là tín hiệu rủi ro
 * ngay trong câu mô tả/tin nhắn đã giải mã — "AI nhìn thấy gì trong lời kể".
 * Logic tách cụm nằm ở lib/highlight.ts (có vitest) — hàm này chỉ render <mark>.
 */
function highlightText(text: string, phrases: string[]): React.ReactNode[] {
  return splitByPhrases(text, phrases).map((seg, i) =>
    seg.hit ? (
      <mark key={i} className="bg-red-200/70 text-red-800 font-semibold rounded-sm px-0.5">
        {seg.text}
      </mark>
    ) : (
      <span key={i}>{seg.text}</span>
    )
  )
}

function ErrorBox({ message }: { message: string }) {
  return (
    <div className="max-w-md mx-auto bg-white border border-red-200 rounded-xl p-6 text-center">
      <ShieldAlert className="mx-auto text-red-400 mb-2" size={32} />
      <p className="text-sm text-slate-700">{message}</p>
      <Link href="/dashboard" className="inline-block mt-4 text-sm text-blue-600 hover:underline">
        ← Về danh sách báo cáo
      </Link>
    </div>
  )
}
