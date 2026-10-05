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
import { useParams, useRouter } from 'next/navigation'
import Link from 'next/link'
import { motion } from 'framer-motion'
import {
  ArrowLeft, KeyRound, ShieldCheck, ShieldAlert, ShieldX, Cpu, CheckCircle2,
  AlertTriangle, Loader2, ThumbsUp, ThumbsDown,
} from 'lucide-react'
import { api, ReportDetailResponse, AnalysisResult, DecodedEvidence } from '@/lib/api'
import { decryptJson, deriveAesSecret } from '@/lib/crypto'
import { extractPayloadFromStego } from '@/lib/stego'
import { getToken, ensureSchoolKey } from '@/lib/session'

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

export default function ReportDetailPage() {
  const params = useParams<{ id: string }>()
  const router = useRouter()
  const reportId = params.id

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
    if (!token) return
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
  }, [report, askSecret])

  useEffect(() => {
    if (report) runDecode()
  }, [report, runDecode])

  const handleCodeSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    const resolver = (window as any).__resolveSecret
    if (codeInput.trim() && resolver) resolver(codeInput.trim())
  }

  // 3. Phân tích AI
  const handleAnalyze = async () => {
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
  }

  // 4. Workflow
  const handleStatus = async (status: string) => {
    const token = getToken()
    if (!token) return
    setSavingStatus(true)
    try {
      await api.updateReportStatus(token, reportId, status)
      setReport((prev) => (prev ? { ...prev, status } : prev))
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

          {/* Workflow */}
          <div className="bg-white border border-slate-200 rounded-xl p-4 space-y-2">
            <p className="text-xs font-semibold text-slate-400 uppercase">Xử lý</p>
            <div className="flex flex-wrap gap-2">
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
            <p className="text-xs text-slate-400">Trạng thái hiện tại: {report.status}</p>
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
                {evidence?.description && (
                  <div className="bg-slate-50 rounded-lg p-3">
                    <p className="text-[11px] font-semibold text-slate-400 uppercase mb-1">Mô tả</p>
                    <p className="text-sm text-slate-800 whitespace-pre-wrap">{evidence.description}</p>
                  </div>
                )}
                {evidence?.messages?.filter(Boolean).map((m, i) => (
                  <div key={i} className="bg-blue-50 rounded-lg p-3">
                    <p className="text-[11px] font-semibold text-blue-400 uppercase mb-1">Tin nhắn {i + 1}</p>
                    <p className="text-sm text-slate-800 whitespace-pre-wrap">{m}</p>
                  </div>
                ))}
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

function Banner({ tone, icon, text }: { tone: 'ok' | 'warn'; icon: React.ReactNode; text: string }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: -6 }}
      animate={{ opacity: 1, y: 0 }}
      className={`flex items-start gap-2.5 rounded-xl px-4 py-3 text-sm border ${
        tone === 'ok'
          ? 'bg-green-50 border-green-200 text-green-700'
          : 'bg-amber-50 border-amber-200 text-amber-700'
      }`}
    >
      <span className="mt-0.5">{icon}</span>
      <span>{text}</span>
    </motion.div>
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
