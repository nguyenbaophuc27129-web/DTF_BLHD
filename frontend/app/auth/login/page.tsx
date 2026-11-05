'use client'

import React, { useState } from 'react'
import { useRouter } from 'next/navigation'
import Link from 'next/link'
import { useAuthStore } from '@/store/useAuthStore'

export default function LoginPage() {
  const router = useRouter()
  const { login, isLoading } = useAuthStore()

  const [email, setEmail] = useState('bgh@duongvanthi.edu.vn')
  const [password, setPassword] = useState('Bgh@2026')
  const [error, setError] = useState('')

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    const res = await login(email, password)
    if (res.success) {
      router.push('/admin/dashboard')
    } else {
      setError(res.error || 'Đăng nhập không thành công. Vui lòng thử lại.')
    }
  }

  const fillQuick = (em: string, pw: string) => {
    setEmail(em)
    setPassword(pw)
    setError('')
  }

  return (
    <div className="min-h-screen bg-[#f3f5fa] flex flex-col justify-center items-center p-4 font-sans text-[#101828]">
      <div className="max-w-md w-full bg-white rounded-2xl shadow-xl border border-[#e1e6f0] p-8">
        {/* Header */}
        <div className="text-center mb-6">
          <div className="w-12 h-12 bg-[#2b50c8] text-white rounded-xl mx-auto flex items-center justify-center font-bold text-lg mb-3 shadow">
            STG
          </div>
          <h1 className="text-xl font-bold tracking-tight">Cổng Quản Trị STEG-SHIELD 3.0</h1>
          <p className="text-xs text-[#5b6b85] mt-1">Hệ thống Tiếp nhận & Cảnh báo sớm An toàn Học đường</p>
          <span className="inline-block mt-2 px-2.5 py-0.5 rounded-full text-[11px] font-semibold bg-[#e8eeff] text-[#2b50c8]">
            THPT Dương Văn Thì · RBAC & Zero-Knowledge
          </span>
        </div>

        {/* Error Alert */}
        {error && (
          <div className="mb-4 p-3 rounded-lg bg-red-50 border border-red-200 text-red-600 text-xs font-semibold">
            ⚠️ {error}
          </div>
        )}

        {/* Form */}
        <form onSubmit={handleLogin} className="space-y-4">
          <div>
            <label className="block text-xs font-bold text-[#5b6b85] uppercase tracking-wider mb-1">
              Email công vụ / Tài khoản
            </label>
            <input
              type="email"
              required
              value={email}
              onChange={e => setEmail(e.target.value)}
              placeholder="ten.gv@duongvanthi.edu.vn"
              className="w-full px-3.5 py-2.5 text-sm border border-[#e1e6f0] rounded-xl focus:ring-2 focus:ring-[#2b50c8] focus:border-[#2b50c8] outline-none transition"
            />
          </div>

          <div>
            <div className="flex justify-between items-center mb-1">
              <label className="block text-xs font-bold text-[#5b6b85] uppercase tracking-wider">
                Mật khẩu đăng nhập
              </label>
            </div>
            <input
              type="password"
              required
              value={password}
              onChange={e => setPassword(e.target.value)}
              placeholder="••••••••"
              className="w-full px-3.5 py-2.5 text-sm border border-[#e1e6f0] rounded-xl focus:ring-2 focus:ring-[#2b50c8] focus:border-[#2b50c8] outline-none transition"
            />
          </div>

          <button
            type="submit"
            disabled={isLoading}
            className="w-full bg-[#2b50c8] hover:bg-[#203ea8] text-white py-2.5 rounded-xl font-semibold text-sm shadow transition disabled:opacity-50"
          >
            {isLoading ? 'Đang xác thực thông tin...' : 'Đăng Nhập Dashboard'}
          </button>
        </form>

        {/* Demo Fast Account Selector */}
        <div className="mt-6 pt-5 border-t border-[#e1e6f0]">
          <p className="text-[11px] font-bold text-[#5b6b85] uppercase mb-2">
            Chọn nhanh tài khoản kiểm thử (Ban Giám khảo):
          </p>
          <div className="flex flex-col gap-1.5 text-xs">
            <button
              type="button"
              onClick={() => fillQuick('bgh@duongvanthi.edu.vn', 'Bgh@2026')}
              className="text-left px-3 py-1.5 rounded-lg border border-[#e1e6f0] hover:bg-blue-50 hover:border-[#2b50c8] transition flex justify-between"
            >
              <span><b>Ban Giám Hiệu:</b> bgh@duongvanthi.edu.vn</span>
              <span className="text-[#2b50c8] font-mono">Bgh@2026</span>
            </button>
            <button
              type="button"
              onClick={() => fillQuick('gv10a1@duongvanthi.edu.vn', 'Gvcn@2026')}
              className="text-left px-3 py-1.5 rounded-lg border border-[#e1e6f0] hover:bg-blue-50 hover:border-[#2b50c8] transition flex justify-between"
            >
              <span><b>GVCN 10A1:</b> gv10a1@duongvanthi.edu.vn</span>
              <span className="text-[#2b50c8] font-mono">Gvcn@2026</span>
            </button>
            <button
              type="button"
              onClick={() => fillQuick('admin@stegshield.edu.vn', 'Admin@2026')}
              className="text-left px-3 py-1.5 rounded-lg border border-[#e1e6f0] hover:bg-blue-50 hover:border-[#2b50c8] transition flex justify-between"
            >
              <span><b>Super Admin:</b> admin@stegshield.edu.vn</span>
              <span className="text-[#2b50c8] font-mono">Admin@2026</span>
            </button>
          </div>
        </div>

        <div className="mt-6 text-center text-xs text-[#5b6b85] flex justify-between">
          <Link href="/auth/register" className="text-[#2b50c8] hover:underline font-medium">
            Đăng ký tài khoản giáo viên mới →
          </Link>
          <Link href="/" className="text-[#5b6b85] hover:underline">
            ← Về Cổng học sinh
          </Link>
        </div>
      </div>
    </div>
  )
}
