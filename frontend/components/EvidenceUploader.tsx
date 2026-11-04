/**
 * STEG-SHIELD — EvidenceUploader 2.0
 * Thu thập bằng chứng phía học sinh + đồng hồ dung lượng + pre-triage.
 *
 * Toàn bộ dữ liệu ở đây sẽ được MÃ HÓA trên máy (secure-portal page)
 * trước khi gửi — component này không gọi API nào.
 */
'use client'

import { useState, useCallback, useMemo, useEffect, useRef } from 'react'
import { useDropzone } from 'react-dropzone'
import { motion, AnimatePresence } from 'framer-motion'
import {
  Upload, X, Image as ImageIcon, Send, Lock, Gauge, Cpu,
  Mic, Square, Volume2, Trash2, HeartHandshake, AlertCircle,
} from 'lucide-react'
import { compressImage } from '@/lib/stego'
import { preTriage } from '@/lib/preTriage'

/** Dung lượng tối đa của container SGSH trong ảnh cover 1200×900 */
export const COVER_CAPACITY_BYTES = 405_000 - 8
/** Chi phí mã hóa: IV 12B + GCM tag 16B + header SGSH 8B */
const CRYPTO_OVERHEAD = 12 + 16 + 8

export interface ReportPayload {
  v: 1
  messages: string[]
  images: string[] // data URL JPEG ≤720px
  audios: string[] // data URL audio (WebM/MP4 ≤20s)
  contact?: string // Tùy chọn liên hệ tự nguyện
  description: string
  submitted_at: string
  pre_triage: {
    level: number | null
    confidence: number
    keywords: string[]
  }
}

interface EvidenceUploaderProps {
  onSubmit: (payload: ReportPayload) => Promise<void>
  isSubmitting?: boolean
}

const LEVEL_META: Record<number, { label: string; color: string }> = {
  1: { label: 'Cấp 1 — Mâu thuẫn nhỏ', color: 'bg-green-100 text-green-800 border-green-300' },
  2: { label: 'Cấp 2 — Tẩy chay/nói xấu', color: 'bg-yellow-100 text-yellow-800 border-yellow-300' },
  3: { label: 'Cấp 3 — Đe dọa danh dự', color: 'bg-orange-100 text-orange-800 border-orange-300' },
  4: { label: 'Cấp 4 — Bạo lực vật lý', color: 'bg-red-100 text-red-800 border-red-300' },
}

export default function EvidenceUploader({ onSubmit, isSubmitting = false }: EvidenceUploaderProps) {
  const [messages, setMessages] = useState<string[]>([''])
  const [images, setImages] = useState<string[]>([])
  const [audios, setAudios] = useState<string[]>([])
  const [contact, setContact] = useState('')
  const [description, setDescription] = useState('')
  const [compressing, setCompressing] = useState(false)
  const [isRecording, setIsRecording] = useState(false)
  const [recordingSeconds, setRecordingSeconds] = useState(0)
  const [recordError, setRecordError] = useState<string | null>(null)

  const mediaRecorderRef = useRef<MediaRecorder | null>(null)
  const streamRef = useRef<MediaStream | null>(null)
  const timerRef = useRef<NodeJS.Timeout | null>(null)

  // Dọn dẹp stream microphone khi component unmount
  useEffect(() => {
    return () => {
      if (timerRef.current) clearInterval(timerRef.current)
      if (streamRef.current) {
        streamRef.current.getTracks().forEach((t) => t.stop())
      }
    }
  }, [])

  const stopRecording = useCallback(() => {
    if (timerRef.current) {
      clearInterval(timerRef.current)
      timerRef.current = null
    }
    if (mediaRecorderRef.current && mediaRecorderRef.current.state !== 'inactive') {
      try {
        mediaRecorderRef.current.stop()
      } catch {
        /* ignore */
      }
    }
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((t) => t.stop())
      streamRef.current = null
    }
    setIsRecording(false)
  }, [])

  const startRecording = useCallback(async () => {
    setRecordError(null)
    setRecordingSeconds(0)
    try {
      if (typeof window === 'undefined' || !navigator.mediaDevices?.getUserMedia) {
        throw new Error('Trình duyệt chưa hỗ trợ ghi âm trực tiếp')
      }
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      streamRef.current = stream

      let options: MediaRecorderOptions = { audioBitsPerSecond: 16000 }
      if (typeof MediaRecorder !== 'undefined' && typeof MediaRecorder.isTypeSupported === 'function') {
        if (MediaRecorder.isTypeSupported('audio/webm;codecs=opus')) {
          options.mimeType = 'audio/webm;codecs=opus'
        } else if (MediaRecorder.isTypeSupported('audio/mp4')) {
          options.mimeType = 'audio/mp4'
        }
      }

      const recorder = new MediaRecorder(stream, options)
      mediaRecorderRef.current = recorder
      const chunks: Blob[] = []

      recorder.ondataavailable = (e) => {
        if (e.data && e.data.size > 0) chunks.push(e.data)
      }

      recorder.onstop = () => {
        const mime = recorder.mimeType || 'audio/webm'
        const blob = new Blob(chunks, { type: mime })
        const reader = new FileReader()
        reader.onloadend = () => {
          if (typeof reader.result === 'string') {
            setAudios([reader.result])
          }
        }
        reader.readAsDataURL(blob)
      }

      recorder.start(500)
      setIsRecording(true)

      let sec = 0
      timerRef.current = setInterval(() => {
        sec += 1
        setRecordingSeconds(sec)
        if (sec >= 20) {
          stopRecording()
        }
      }, 1000)
    } catch (err: any) {
      setRecordError(err.message || 'Không thể truy cập microphone')
      setIsRecording(false)
    }
  }, [stopRecording])

  const cleanMessages = useMemo(() => messages.filter((m) => m.trim()), [messages])

  // Pre-triage chạy ngay khi gõ — KHÔNG gửi đi đâu cả
  const triage = useMemo(
    () => preTriage([description, ...cleanMessages]),
    [description, cleanMessages]
  )

  // Ước lượng dung lượng payload (JSON bytes + chi phí mã hóa)
  const payloadDraft = useMemo<ReportPayload>(
    () => ({
      v: 1,
      messages: cleanMessages,
      images,
      audios,
      contact: contact.trim() || undefined,
      description,
      submitted_at: new Date().toISOString(),
      pre_triage: {
        level: triage.level,
        confidence: triage.confidence,
        keywords: triage.matchedKeywords,
      },
    }),
    [cleanMessages, images, audios, contact, description, triage]
  )

  const estimatedBytes = useMemo(
    () => new TextEncoder().encode(JSON.stringify(payloadDraft)).length + CRYPTO_OVERHEAD,
    [payloadDraft]
  )
  const usage = Math.min(100, Math.round((estimatedBytes / COVER_CAPACITY_BYTES) * 100))
  const overCapacity = estimatedBytes > COVER_CAPACITY_BYTES
  const canSubmit =
    (cleanMessages.length > 0 || images.length > 0 || audios.length > 0 || description.trim().length > 0) &&
    !overCapacity

  // Nén ảnh ngay khi chọn: ≤720px, JPEG 0.7
  const onDrop = useCallback(async (acceptedFiles: File[]) => {
    setCompressing(true)
    try {
      for (const file of acceptedFiles) {
        if (!file.type.startsWith('image/')) continue
        const compressed = await compressImage(file, 720, 0.7)
        setImages((prev) => [...prev, compressed])
      }
    } finally {
      setCompressing(false)
    }
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'image/*': ['.png', '.jpg', '.jpeg'] },
    maxFiles: 6,
    multiple: true,
  })

  const handleSubmit = async () => {
    if (!canSubmit) return
    await onSubmit({ ...payloadDraft, submitted_at: new Date().toISOString() })
  }

  const meterColor =
    usage > 90 ? 'bg-red-500' : usage > 70 ? 'bg-orange-400' : 'bg-blue-500'

  return (
    <div className="space-y-5">
      {/* Pre-triage badge */}
      <div className="flex items-center justify-between bg-white rounded-lg border border-gray-200 px-4 py-3">
        <div className="flex items-center gap-2 text-sm text-gray-600">
          <Cpu size={16} className="text-blue-500" />
          Đánh giá sơ bộ (trên máy bạn):
        </div>
        {triage.level ? (
          <span className={`text-xs font-semibold px-3 py-1 rounded-full border ${LEVEL_META[triage.level].color}`}>
            {LEVEL_META[triage.level].label}
          </span>
        ) : (
          <span className="text-xs text-gray-400 px-3 py-1 border border-gray-200 rounded-full">
            Chưa rõ — nhà trường sẽ phân tích sau
          </span>
        )}
      </div>

      {/* Messages */}
      <div className="bg-white rounded-lg shadow-md p-6">
        <h3 className="font-semibold text-gray-800 mb-4">💬 Tin nhắn / mô tả sự việc</h3>
        <div className="space-y-3">
          {messages.map((msg, index) => (
            <div key={index} className="flex gap-2">
              <textarea
                value={msg}
                onChange={(e) => {
                  const next = [...messages]
                  next[index] = e.target.value
                  setMessages(next)
                }}
                placeholder={
                  index === 0
                    ? 'Kể lại điều bạn chứng minh/nhận được: tin nhắn đe dọa, lời nói…'
                    : 'Thêm nội dung khác…'
                }
                className="flex-1 p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
                rows={3}
              />
              {messages.length > 1 && (
                <button
                  onClick={() => setMessages(messages.filter((_, i) => i !== index))}
                  className="p-2 text-red-500 hover:bg-red-50 rounded-lg transition"
                  aria-label="Xóa tin nhắn"
                >
                  <X size={20} />
                </button>
              )}
            </div>
          ))}
          <button
            onClick={() => setMessages([...messages, ''])}
            className="text-sm text-blue-600 hover:underline"
          >
            + Thêm nội dung khác
          </button>
        </div>
      </div>

      {/* Images */}
      <div className="bg-white rounded-lg shadow-md p-6">
        <h3 className="font-semibold text-gray-800 mb-4">📎 Ảnh chụp màn hình / bằng chứng</h3>
        <div
          {...getRootProps()}
          className={`border-2 border-dashed rounded-lg p-6 text-center cursor-pointer transition ${
            isDragActive ? 'border-blue-500 bg-blue-50' : 'border-gray-300 hover:border-gray-400'
          }`}
        >
          <input {...getInputProps()} />
          <Upload className="w-10 h-10 mx-auto mb-2 text-gray-400" />
          <p className="text-sm text-gray-600">
            {compressing ? 'Đang nén ảnh…' : 'Kéo thả ảnh vào đây, hoặc bấm để chọn'}
          </p>
          <p className="text-xs text-gray-400 mt-1">
            Tối đa 6 ảnh — tự nén về ≤720px trước khi mã hóa
          </p>
        </div>

        <AnimatePresence>
          {images.length > 0 && (
            <motion.div
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: 'auto' }}
              exit={{ opacity: 0, height: 0 }}
              className="mt-4 grid grid-cols-3 gap-2"
            >
              {images.map((src, index) => (
                <div key={index} className="relative group">
                  {/* eslint-disable-next-line @next/next/no-img-element */}
                  <img src={src} alt={`Bằng chứng ${index + 1}`} className="w-full h-24 object-cover rounded" />
                  <button
                    onClick={() => setImages(images.filter((_, i) => i !== index))}
                    className="absolute -top-2 -right-2 bg-red-500 text-white rounded-full p-1 opacity-90"
                    aria-label="Xóa ảnh"
                  >
                    <X size={14} />
                  </button>
                </div>
              ))}
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {/* Voice Evidence (P1-2 — Ghi âm bằng chứng) */}
      <div className="bg-white rounded-lg shadow-md p-6">
        <h3 className="font-semibold text-gray-800 mb-2 flex items-center gap-2">
          <Volume2 size={18} className="text-blue-600" />
          Ghi âm lời kể / bằng chứng âm thanh (Tối đa 20 giây)
        </h3>
        <p className="text-xs text-gray-500 mb-4">
          Âm thanh được nén chuẩn giọng nói (16kbps) và mã hóa AES-256 nhúng thẳng vào ảnh cover cùng các bằng chứng khác.
        </p>

        {recordError && (
          <div className="mb-3 p-3 bg-red-50 border border-red-200 text-red-700 text-xs rounded-lg flex items-center gap-2">
            <AlertCircle size={15} />
            {recordError}
          </div>
        )}

        {audios.length === 0 ? (
          <div>
            {!isRecording ? (
              <button
                type="button"
                onClick={startRecording}
                className="flex items-center gap-2 px-4 py-2.5 bg-red-50 hover:bg-red-100 text-red-700 border border-red-200 rounded-lg text-sm font-medium transition"
              >
                <Mic size={18} className="text-red-600" />
                Bắt đầu ghi âm lời nói
              </button>
            ) : (
              <div className="flex items-center gap-3">
                <button
                  type="button"
                  onClick={stopRecording}
                  className="flex items-center gap-2 px-4 py-2.5 bg-red-600 hover:bg-red-700 text-white rounded-lg text-sm font-medium animate-pulse transition shadow-sm"
                >
                  <Square size={18} />
                  Dừng ghi âm ({recordingSeconds}s / 20s)
                </button>
                <span className="text-xs text-red-600 font-mono">
                  Microphone đang bật... Tự dừng khi hết 20 giây
                </span>
              </div>
            )}
          </div>
        ) : (
          <div className="space-y-2 p-3 bg-slate-50 border border-slate-200 rounded-lg">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-slate-600 flex items-center gap-1.5">
                <span className="w-2 h-2 rounded-full bg-green-500" />
                Đã ghi 1 đoạn âm thanh ({recordingSeconds || 20}s)
              </span>
              <button
                type="button"
                onClick={() => setAudios([])}
                className="text-xs text-red-600 hover:underline flex items-center gap-1"
              >
                <Trash2 size={13} />
                Xóa bản ghi âm
              </button>
            </div>
            <audio controls src={audios[0]} className="w-full h-9 mt-1" />
          </div>
        )}
      </div>

      {/* Optional Contact (P1-1 — Ô liên hệ tự nguyện) */}
      <div className="bg-white rounded-lg shadow-md p-6">
        <div className="flex items-start gap-3 mb-3">
          <HeartHandshake className="text-blue-600 mt-0.5 shrink-0" size={20} />
          <div>
            <h3 className="font-semibold text-gray-800">
              Nếu bạn MUỐN được liên hệ hỗ trợ — điền cách liên lạc (Không bắt buộc)
            </h3>
            <p className="text-xs text-gray-500 mt-0.5">
              Để trống nếu muốn ẩn danh 100%. Nếu điền, thông tin này cũng được mã hóa client-side trước khi rời máy, chỉ Ban giám hiệu giải mã mới thấy.
            </p>
          </div>
        </div>
        <input
          type="text"
          value={contact}
          onChange={(e) => setContact(e.target.value)}
          placeholder="Ví dụ: Em muốn nhờ cô Mai (GVCN 10A1) hỗ trợ, hoặc Zalo: 0912... (được mã hóa)"
          className="w-full p-3 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500 focus:border-transparent"
        />
      </div>

      {/* Capacity meter */}
      <div className="bg-white rounded-lg shadow-md p-6">
        <div className="flex items-center justify-between mb-2">
          <div className="flex items-center gap-2 text-sm font-medium text-gray-700">
            <Gauge size={16} className="text-blue-500" />
            Dung lượng ẩn trong ảnh
          </div>
          <span className={`text-xs font-mono ${overCapacity ? 'text-red-600' : 'text-gray-500'}`}>
            {(estimatedBytes / 1024).toFixed(0)}KB / {(COVER_CAPACITY_BYTES / 1024).toFixed(0)}KB
          </span>
        </div>
        <div className="h-3 bg-gray-100 rounded-full overflow-hidden">
          <motion.div
            className={`h-full rounded-full ${meterColor}`}
            animate={{ width: `${usage}%` }}
            transition={{ type: 'spring', stiffness: 120, damping: 20 }}
          />
        </div>
        {overCapacity ? (
          <p className="text-xs text-red-600 mt-2">
            ⚠️ Nội dung vượt dung lượng ảnh chứa được. Hãy bớt ảnh hoặc tin nhắn.
          </p>
        ) : usage > 70 ? (
          <p className="text-xs text-orange-500 mt-2">Gần đầy — nên bớt bớt ảnh nếu được.</p>
        ) : (
          <p className="text-xs text-gray-400 mt-2">Còn trống nhiều — an toàn.</p>
        )}
      </div>

      {/* Anonymous notice */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 flex items-start gap-3">
        <Lock size={18} className="text-blue-600 mt-0.5 shrink-0" />
        <div className="text-sm text-blue-800">
          <p className="font-semibold">Báo cáo 100% ẩn danh</p>
          <p>
            Nội dung được mã hóa AES-256 ngay trên máy bạn rồi giấu vào một ảnh bài
            tập bình thường. Máy chủ <strong>không thể đọc</strong> — chỉ giáo viên
            có mã của trường mới mở được.
          </p>
        </div>
      </div>

      {/* Submit */}
      <motion.button
        onClick={handleSubmit}
        disabled={!canSubmit || isSubmitting}
        whileHover={canSubmit && !isSubmitting ? { scale: 1.01 } : {}}
        className={`w-full py-4 rounded-lg font-semibold text-white flex items-center justify-center gap-2 transition ${
          canSubmit && !isSubmitting
            ? 'bg-blue-600 hover:bg-blue-700'
            : 'bg-gray-400 cursor-not-allowed'
        }`}
      >
        {isSubmitting ? (
          <>
            <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin" />
            Đang mã hóa & giấu tin trên máy bạn…
          </>
        ) : (
          <>
            <Send size={20} />
            Mã hóa & gửi báo cáo an toàn
          </>
        )}
      </motion.button>

      {images.length > 0 && (
        <p className="text-xs text-gray-400 flex items-center gap-1 justify-center">
          <ImageIcon size={12} /> {images.length} ảnh đã nén sẵn trong bộ nhớ máy bạn
        </p>
      )}
    </div>
  )
}
