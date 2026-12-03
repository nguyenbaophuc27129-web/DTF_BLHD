/**
 * STEG-SHIELD — Secure Portal 2.0 (Zero-Knowledge)
 *
 * Luồng: SecretGate (mã bảo mật trường) → form bằng chứng →
 *   mã hóa AES-256-GCM trên máy → nhúng LSB vào ảnh cover → submit
 * Server chỉ nhận ảnh PNG "bình thường" — không đọc được nội dung.
 * Mất mạng → payload (đã mã hóa) vào hàng đợi IndexedDB, có mạng tự gửi.
 */
'use client'

import { useState, useEffect, useCallback, useMemo } from 'react'
import { useRouter } from 'next/navigation'
import { motion, AnimatePresence } from 'framer-motion'
import { Shield, ArrowLeft, CheckCircle, AlertCircle, WifiOff, Clock } from 'lucide-react'
import EvidenceUploader, { ReportPayload } from '@/components/EvidenceUploader'
import SecretGate, { GateSuccess } from '@/components/SecretGate'
import { api } from '@/lib/api'
import { encryptJson } from '@/lib/crypto'
import { embedPayloadIntoCover, sha256OfDataUrl } from '@/lib/stego'
import {
  countQueued, dequeueSubmission, enqueueSubmission, listQueued,
} from '@/lib/offlineQueue'

type Step = 'gate' | 'upload' | 'processing' | 'success' | 'queued' | 'error'

const COVERS = ['/covers/cover-baitap.png', '/covers/cover-tkb.png', '/covers/cover-ghichu.png']

// Lỗi vĩnh viễn (mã sai, trường không có, hash lệch, quá dung lượng) —
// giữ trong hàng đợi chỉ làm kẹt, bỏ đi là đúng.
const PERMANENT_ERRORS = new Set([400, 403, 404, 413])

export default function SecurePortalPage() {
  const router = useRouter()

  // slug trường: ?school=... hoặc mặc định pilot
  const slug = useMemo(() => {
    if (typeof window === 'undefined') return 'dvt-pilot'
    return (
      new URLSearchParams(window.location.search).get('school') ||
      process.env.NEXT_PUBLIC_PILOT_SLUG ||
      'dvt-pilot'
    )
  }, [])

  const [step, setStep] = useState<Step>('gate')
  const [gate, setGate] = useState<GateSuccess | null>(null)
  const [schoolName, setSchoolName] = useState('')
  const [reportId, setReportId] = useState<string | null>(null)
  const [trackingCode, setTrackingCode] = useState<string | null>(null)
  const [dispatchedTo, setDispatchedTo] = useState<string[]>([])
  const [error, setError] = useState<string | null>(null)
  const [queuedCount, setQueuedCount] = useState(0)

  const refreshQueueCount = useCallback(async () => {
    try {
      setQueuedCount(await countQueued())
    } catch {
      /* IndexedDB không có — bỏ qua */
    }
  }, [])

  // Gửi lần lượt các báo cáo đang chờ; dừng ở lỗi mạng (vẫn offline)
  const flushQueue = useCallback(async () => {
    const items = await listQueued().catch(() => [])
    for (const item of items) {
      if (!item.id) continue
      try {
        await api.submitReportZK(item.payload)
        await dequeueSubmission(item.id)
      } catch (err: any) {
        if (err?.status && PERMANENT_ERRORS.has(err.status)) {
          await dequeueSubmission(item.id)
        } else {
          break
        }
      }
    }
    await refreshQueueCount()
  }, [refreshQueueCount])

  // Khi mở portal + khi mạng trở lại → thử xả hàng đợi
  useEffect(() => {
    refreshQueueCount()
    flushQueue()
    window.addEventListener('online', flushQueue)
    return () => window.removeEventListener('online', flushQueue)
  }, [flushQueue, refreshQueueCount])

  const handleUnlocked = (result: GateSuccess) => {
    setGate(result)
    setSchoolName(result.school.name)
    setStep('upload')
  }

  const handleSubmit = async (payload: ReportPayload) => {
    if (!gate) return
    setStep('processing')
    setError(null)

    try {
      // 1. MÃ HÓA trên máy học sinh — server không bao giờ thấy bản rõ
      const ciphertext = await encryptJson(gate.key, payload)

      // 2. Nhúng vào ảnh cover ngẫu nhiên (ảnh bài tập/thời khóa biểu)
      const cover = COVERS[Math.floor(Math.random() * COVERS.length)]
      const { stegoDataUrl, capacityBytes, payloadBytes } = await embedPayloadIntoCover(
        cover,
        ciphertext
      )

      // 3. Hash ảnh stego (chống thay đổi) + submit
      const imageSha256 = await sha256OfDataUrl(stegoDataUrl)
      const zkPayload = {
        school_slug: slug,
        stego_image: stegoDataUrl,
        image_sha256: imageSha256,
        challenge: gate.challenge,
        pre_level: payload.pre_triage.level,
        evidence_count:
          payload.messages.filter(Boolean).length +
          payload.images.length +
          (payload.audios?.length || 0),
        client_meta: {
          capacity_bytes: capacityBytes,
          payload_bytes: payloadBytes,
        },
      }

      try {
        const result = await api.submitReportZK(zkPayload)
        setReportId(result.id)
        setTrackingCode(result.tracking_code)
        setDispatchedTo(result.dispatched_to)
        setStep('success')
      } catch (err: any) {
        const offline =
          (typeof navigator !== 'undefined' && !navigator.onLine) ||
          /kết nối|mạng|network/i.test(err?.message || '')
        if (offline) {
          // Mất mạng: dữ liệu ĐÃ MÃ HÓA trong ảnh — lưu lại gửi sau
          await enqueueSubmission(zkPayload)
          await refreshQueueCount()
          setStep('queued')
          return
        }
        throw err
      }
    } catch (err: any) {
      setError(err.message || 'Đã có lỗi xảy ra')
      setStep('error')
    }
  }

  const stepTitles: Record<Step, string> = {
    gate: 'Cổng báo cáo an toàn',
    upload: `Báo cáo cho ${schoolName || 'trường'}`,
    processing: 'Đang bảo vệ bằng chứng…',
    success: 'Gửi thành công!',
    queued: 'Đã lưu — chờ có mạng',
    error: 'Đã có lỗi',
  }

  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-900 via-blue-950 to-blue-950">
      {/* Header */}
      <header className="bg-blue-950/50 backdrop-blur-sm border-b border-blue-800/60">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <button
              onClick={() => router.push('/')}
              className="flex items-center gap-2 text-white/70 hover:text-white transition"
            >
              <ArrowLeft size={20} />
              <span>Quay lại</span>
            </button>
            <div className="flex items-center gap-2">
              <Shield className="text-blue-400" size={22} />
              <span className="text-white font-semibold">{stepTitles[step]}</span>
            </div>
          </div>
        </div>
      </header>

      <div className="container mx-auto px-4 py-8">
        <AnimatePresence mode="wait">
          {step === 'gate' && (
            <motion.div
              key="gate"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
            >
              <div className="text-center mb-8">
                <motion.div
                  initial={{ scale: 0 }}
                  animate={{ scale: 1 }}
                  transition={{ delay: 0.15, type: 'spring' }}
                  className="inline-flex items-center justify-center w-20 h-20 bg-blue-800 rounded-full mb-4"
                >
                  <Shield className="text-blue-300" size={40} />
                </motion.div>
                <h1 className="text-3xl font-bold text-white mb-2">
                  Kênh hỗ trợ học sinh
                </h1>
                <p className="text-blue-300 max-w-lg mx-auto">
                  Gặp bạo lực học đường? Gửi báo cáo <strong>ẩn danh</strong> — nội
                  dung được mã hóa ngay trên máy bạn, nhà trường giải mã riêng để giúp bạn.
                </p>
              </div>
              <SecretGate slug={slug} onSuccess={handleUnlocked} />
            </motion.div>
          )}

          {step === 'upload' && (
            <motion.div
              key="upload"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              className="max-w-3xl mx-auto"
            >
              <div className="bg-orange-500/15 border border-orange-500/60 rounded-lg p-4 mb-6">
                <p className="text-orange-200 text-sm">
                  ⚠️ <strong>Quan trọng:</strong> Kênh này dành cho vấn đề bạo lực
                  học đường. Trong trường hợp khẩn cấp (nguy hiểm ngay), gọi ngay
                  gia đình hoặc 113.
                </p>
              </div>
              {queuedCount > 0 && (
                <div className="bg-blue-500/15 border border-blue-500/60 rounded-lg p-4 mb-6 flex items-center gap-3">
                  <Clock className="text-blue-300 shrink-0" size={18} />
                  <p className="text-blue-200 text-sm">
                    Bạn có <strong>{queuedCount}</strong> báo cáo đang chờ trên máy này —
                    sẽ tự động gửi khi có kết nối mạng.
                  </p>
                </div>
              )}
              <EvidenceUploader onSubmit={handleSubmit} />
            </motion.div>
          )}

          {step === 'processing' && (
            <motion.div
              key="processing"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="max-w-md mx-auto text-center"
            >
              <div className="bg-blue-900/50 backdrop-blur-sm rounded-lg p-8">
                <div className="w-20 h-20 mx-auto mb-6 relative">
                  <div className="absolute inset-0 border-4 border-blue-600 rounded-full" />
                  <div className="absolute inset-0 border-4 border-transparent border-t-blue-400 rounded-full animate-spin" />
                </div>
                <h2 className="text-2xl font-bold text-white mb-2">Đang bảo vệ bằng chứng</h2>
                <div className="text-left text-sm text-blue-300 space-y-2 mt-4">
                  <p>✓ Mã hóa AES-256 trên máy bạn…</p>
                  <p>✓ Giấu vào ảnh bài tập bình thường…</p>
                  <p>✓ Gửi an toàn đến nhà trường…</p>
                </div>
              </div>
            </motion.div>
          )}

          {step === 'success' && (
            <motion.div
              key="success"
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.9 }}
              className="max-w-md mx-auto"
            >
              <div className="bg-green-900/30 backdrop-blur-sm rounded-lg p-8 text-center border border-green-700">
                <div className="w-20 h-20 mx-auto mb-6 bg-green-600 rounded-full flex items-center justify-center">
                  <CheckCircle className="text-white" size={40} />
                </div>
                <h2 className="text-2xl font-bold text-white mb-2">
                  Báo cáo đã gửi an toàn!
                </h2>
                <p className="text-green-300 mb-4">
                  Bằng chứng của bạn đã được mã hóa và trao tận tay bộ phận phụ trách.
                </p>
                {trackingCode && (
                  <div className="bg-white/10 border border-green-500/50 rounded-lg px-4 py-3 mb-4">
                    <p className="text-green-200 text-xs mb-1">
                      MÃ TRUY VẾT — ghi lại để theo dõi tiến độ mà vẫn ẩn danh:
                    </p>
                    <p className="font-mono text-2xl font-bold tracking-widest text-white">
                      {trackingCode}
                    </p>
                    <p className="text-green-300/80 text-xs mt-1.5">
                      Dùng mã này tại trang “Tra cứu” để hỏi tiến độ xử lý —
                      không cần đăng nhập, không lộ danh tính.
                    </p>
                  </div>
                )}
                <p className="text-white/60 text-xs mb-4">
                  Mã hệ thống: <span className="font-mono">{reportId?.slice(0, 8).toUpperCase()}</span>
                </p>
                <div className="space-y-2 text-sm text-green-200 mb-6">
                  <p>
                    ✅ Đã chuyển đến:{' '}
                    {dispatchedTo.length
                      ? dispatchedTo.map((r) => r.toUpperCase()).join(', ')
                      : 'bộ phận phụ trách'}
                  </p>
                  <p>✅ Không ai đọc được nội dung nếu không có mã trường</p>
                </div>
                <button
                  onClick={() => router.push('/')}
                  className="w-full bg-green-600 text-white py-3 rounded-lg font-semibold hover:bg-green-700 transition"
                >
                  Đóng & quay lại trang học tập
                </button>
              </div>
            </motion.div>
          )}

          {step === 'queued' && (
            <motion.div
              key="queued"
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.9 }}
              className="max-w-md mx-auto"
            >
              <div className="bg-blue-900/30 backdrop-blur-sm rounded-lg p-8 text-center border border-blue-700">
                <div className="w-20 h-20 mx-auto mb-6 bg-blue-600 rounded-full flex items-center justify-center">
                  <WifiOff className="text-white" size={40} />
                </div>
                <h2 className="text-2xl font-bold text-white mb-2">
                  Mất kết nối — không sao cả
                </h2>
                <p className="text-blue-200 mb-4">
                  Báo cáo của bạn đã được <strong>mã hóa và lưu an toàn ngay trên máy này</strong>.
                  Khi có mạng lại, hệ thống sẽ tự động gửi đi — bạn không cần làm gì thêm.
                </p>
                <p className="text-xs text-blue-300/80 mb-6">
                  Lưu ý: giữ mở trình duyệt này (hoặc mở lại portal bằng đúng mã bảo mật)
                  để báo cáo được gửi tự động.
                </p>
                <button
                  onClick={() => router.push('/')}
                  className="w-full bg-slate-600 text-white py-3 rounded-lg font-semibold hover:bg-slate-700 transition"
                >
                  Đóng & quay lại trang học tập
                </button>
              </div>
            </motion.div>
          )}

          {step === 'error' && (
            <motion.div
              key="error"
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.9 }}
              className="max-w-md mx-auto"
            >
              <div className="bg-red-900/30 backdrop-blur-sm rounded-lg p-8 text-center border border-red-700">
                <div className="w-20 h-20 mx-auto mb-6 bg-red-600 rounded-full flex items-center justify-center">
                  <AlertCircle className="text-white" size={40} />
                </div>
                <h2 className="text-2xl font-bold text-white mb-2">Gửi chưa thành công</h2>
                <p className="text-red-300 mb-6">{error}</p>
                <div className="space-y-3">
                  <button
                    onClick={() => setStep('upload')}
                    className="w-full bg-red-600 text-white py-3 rounded-lg font-semibold hover:bg-red-700 transition"
                  >
                    Thử lại (nội dung vẫn còn nguyên)
                  </button>
                  <button
                    onClick={() => router.push('/')}
                    className="w-full bg-slate-600 text-white py-3 rounded-lg font-semibold hover:bg-slate-700 transition"
                  >
                    Quay lại trang học tập
                  </button>
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  )
}
