/**
 * STEG-SHIELD — SecretGate
 * Cổng nhập MÃ BẢO MẬT TRƯỜNG: phái sinh khóa AES + challenge ngay trên máy,
 * chỉ gửi challenge (SHA-256 của key) lên server đối chiếu bcrypt.
 * Server không biết mã → không ai vào được portal nếu không có mã.
 */
'use client'

import { useState } from 'react'
import { motion } from 'framer-motion'
import { KeyRound, ShieldCheck, Loader2 } from 'lucide-react'
import { deriveAesSecret } from '@/lib/crypto'
import { api, SchoolPublic } from '@/lib/api'

export interface GateSuccess {
  key: CryptoKey
  challenge: string
  school: SchoolPublic
}

interface SecretGateProps {
  slug: string
  onSuccess: (result: GateSuccess) => void
}

export default function SecretGate({ slug, onSuccess }: SecretGateProps) {
  const [code, setCode] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!code.trim() || busy) return
    setBusy(true)
    setError(null)
    try {
      const school = await api.getSchoolPublic(slug)
      const { key, challenge } = await deriveAesSecret(code.trim(), school.kdf_salt)
      await api.verifyChallenge(slug, challenge) // 403 nếu sai mã
      onSuccess({ key, challenge, school })
    } catch (err: any) {
      setError(err.message || 'Không xác minh được mã')
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="max-w-md mx-auto">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="bg-white rounded-2xl shadow-xl p-8"
      >
        <div className="text-center mb-6">
          <div className="inline-flex items-center justify-center w-16 h-16 bg-blue-100 rounded-full mb-4">
            <KeyRound className="text-blue-600" size={32} />
          </div>
          <h2 className="text-xl font-bold text-gray-800 mb-1">Nhập mã bảo mật</h2>
          <p className="text-sm text-gray-500">
            Mã do trường cấp (nhận trong tiết sinh hoạt lớp).
            <br />
            Mã của bạn <strong>không bao giờ</strong> được gửi đi — chỉ bản mã hóa
            của nó được dùng để kiểm tra.
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <input
            type="password"
            value={code}
            onChange={(e) => setCode(e.target.value)}
            placeholder="Nhập mã bảo mật của trường…"
            autoFocus
            autoComplete="off"
            className="w-full px-4 py-3 border border-gray-300 rounded-lg text-center tracking-widest
                       focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none"
          />

          {error && (
            <motion.p
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="text-sm text-red-600 bg-red-50 border border-red-200 rounded-lg px-3 py-2"
            >
              {error}
            </motion.p>
          )}

          <button
            type="submit"
            disabled={!code.trim() || busy}
            className={`w-full py-3 rounded-lg font-semibold text-white flex items-center justify-center gap-2 transition ${
              code.trim() && !busy
                ? 'bg-blue-600 hover:bg-blue-700'
                : 'bg-gray-300 cursor-not-allowed'
            }`}
          >
            {busy ? (
              <>
                <Loader2 size={18} className="animate-spin" />
                Đang kiểm tra mã…
              </>
            ) : (
              <>
                <ShieldCheck size={18} />
                Mở cổng báo cáo
              </>
            )}
          </button>
        </form>

        <p className="mt-4 text-xs text-gray-400 text-center">
          🔒 AES-256-GCM + PBKDF2 150.000 vòng — chạy trên máy bạn,
          không máy chủ nào giữ mã.
        </p>
      </motion.div>
    </div>
  )
}
