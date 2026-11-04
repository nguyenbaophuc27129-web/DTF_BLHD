/**
 * STEG-SHIELD — Trang /verify CÔNG KHAI
 *
 * "Chứng minh tồn tại mà không lộ nội dung" (zero-knowledge existence proof):
 * người nộp (hoặc giám khảo) dán mã SHA-256 trên biên nhận → hệ thống xác nhận
 * báo cáo đã nộp + còn nguyên vẹn, nhưng KHÔNG THỂ hiển thị nội dung vì
 * máy chủ không lưu nội dung — chỉ mã bảo mật trường mới giải mã được.
 */
'use client'

import { useState } from 'react'
import Link from 'next/link'
import { motion } from 'framer-motion'
import {
  ShieldCheck, ShieldQuestion, Loader2, Fingerprint, Lock, ArrowLeft,
} from 'lucide-react'
import { api, VerifyResponse } from '@/lib/api'

export default function VerifyPage() {
  const [hashInput, setHashInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<VerifyResponse | null>(null)
  const [error, setError] = useState<string | null>(null)

  const handleVerify = async (e: React.FormEvent) => {
    e.preventDefault()
    const hex = hashInput.trim().toLowerCase()
    setResult(null)
    setError(null)
    if (hex.length !== 64 || /[^0-9a-f]/.test(hex)) {
      setError('Mã tra cứu phải là SHA-256 hex dài 64 ký tự (như trên biên nhận).')
      return
    }
    setLoading(true)
    try {
      setResult(await api.verifyByHash(hex))
    } catch (err: any) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-slate-100 flex items-center justify-center p-6">
      <div className="max-w-lg w-full space-y-5">
        <Link href="/" className="inline-flex items-center gap-1.5 text-sm text-slate-500 hover:text-slate-700">
          <ArrowLeft size={15} /> Về trang chủ
        </Link>

        <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-8">
          <div className="flex items-center gap-3 mb-1">
            <span className="p-2.5 bg-blue-50 rounded-xl text-blue-600">
              <Fingerprint size={26} />
            </span>
            <h1 className="text-xl font-bold text-slate-800">Tra cứu báo cáo</h1>
          </div>
          <p className="text-sm text-slate-500 mb-6">
            Dán mã SHA-256 in trên màn hình biên nhận sau khi bạn gửi báo cáo.
          </p>

          <form onSubmit={handleVerify} className="space-y-3">
            <input
              value={hashInput}
              onChange={(e) => setHashInput(e.target.value)}
              placeholder="Ví dụ: 9f86d081884c7d65…"
              className="w-full px-4 py-3 border border-slate-300 rounded-xl font-mono text-sm focus:ring-2 focus:ring-blue-500 outline-none"
              spellCheck={false}
            />
            <button
              type="submit"
              disabled={loading}
              className="w-full py-3 bg-blue-600 hover:bg-blue-700 text-white font-semibold rounded-xl disabled:opacity-50 flex items-center justify-center gap-2"
            >
              {loading ? <Loader2 size={17} className="animate-spin" /> : <ShieldCheck size={17} />}
              {loading ? 'Đang tra cứu…' : 'Tra cứu'}
            </button>
          </form>

          {error && (
            <p className="mt-4 text-sm text-red-600 bg-red-50 border border-red-200 rounded-lg px-4 py-3">{error}</p>
          )}

          {result && (
            <motion.div
              initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }}
              className={`mt-5 rounded-xl border p-4 space-y-2 ${
                result.exists
                  ? 'bg-green-50 border-green-200'
                  : 'bg-slate-50 border-slate-200'
              }`}
            >
              <p className={`flex items-center gap-2 font-semibold text-sm ${
                result.exists ? 'text-green-700' : 'text-slate-600'
              }`}>
                {result.exists ? <ShieldCheck size={17} /> : <ShieldQuestion size={17} />}
                {result.exists ? 'Báo cáo ĐÃ có trong hệ thống' : 'Chưa tìm thấy báo cáo'}
              </p>
              {result.exists && (
                <p className="text-sm text-slate-600 space-y-1">
                  {result.submitted_at && (
                    <span className="block">Thời điểm nộp: <b>{new Date(result.submitted_at).toLocaleString('vi-VN')}</b></span>
                  )}
                  {result.school_name && (
                    <span className="block">Đơn vị tiếp nhận: {result.school_name}</span>
                  )}
                </p>
              )}
              <p className="text-xs text-slate-500">{result.message}</p>
            </motion.div>
          )}

          <div className="mt-6 pt-5 border-t border-slate-100 flex items-start gap-2.5 text-xs text-slate-400">
            <Lock size={15} className="mt-0.5 shrink-0" />
            <p>
              Vì sao không xem được nội dung? Vì máy chủ <b>không lưu nội dung</b> —
              bằng chứng được mã hóa AES-256 và giấu trong ảnh ngay trên máy người gửi
              (zero-knowledge). Chỉ người nắm mã bảo mật trường mới giải mã được.
              Mã này chỉ chứng minh: báo cáo tồn tại, đúng thời điểm, không bị sửa.
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}
