'use client'

import React, { useState } from 'react'
import { useRouter } from 'next/navigation'
import Link from 'next/link'
import { useAuthStore } from '@/store/useAuthStore'

export default function RegisterPage() {
  const router = useRouter()
  const { register, isLoading } = useAuthStore()

  const [fullName, setFullName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [assignedClass, setAssignedClass] = useState('10A2')
  const [role, setRole] = useState('GVCN')
  const [error, setError] = useState('')

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    if (password.length < 6) {
      setError('Mật khẩu tối thiểu 6 ký tự.')
      return
    }

    const res = await register({
      email,
      password,
      full_name: fullName,
      role,
      assigned_class: assignedClass
    })

    if (res.success) {
      router.push('/admin/dashboard')
    } else {
      setError(res.error || 'Đăng ký không thành công.')
    }
  }

  return (
    <div className="min-h-screen bg-[#f3f5fa] flex flex-col justify-center items-center p-4 font-sans text-[#101828]">
      <div className="max-w-md w-full bg-white rounded-2xl shadow-xl border border-[#e1e6f0] p-8">
        <div className="text-center mb-6">
          <div className="w-12 h-12 bg-[#0b8f6a] text-white rounded-xl mx-auto flex items-center justify-center font-bold text-lg mb-3 shadow">
            +GV
          </div>
          <h1 className="text-xl font-bold tracking-tight">Đăng Ký Tài Khoản Cán Bộ / GV</h1>
          <p className="text-xs text-[#5b6b85] mt-1">Cổng an toàn trường THPT Dương Văn Thì</p>
        </div>

        {error && (
          <div className="mb-4 p-3 rounded-lg bg-red-50 border border-red-200 text-red-600 text-xs font-semibold">
            ⚠️ {error}
          </div>
        )}

        <form onSubmit={handleRegister} className="space-y-3.5">
          <div>
            <label className="block text-xs font-bold text-[#5b6b85] uppercase tracking-wider mb-1">
              Họ và tên cán bộ / Thầy cô
            </label>
            <input
              type="text"
              required
              value={fullName}
              onChange={e => setFullName(e.target.value)}
              placeholder="Thầy/Cô Nguyễn Văn A"
              className="w-full px-3.5 py-2.5 text-sm border border-[#e1e6f0] rounded-xl focus:ring-2 focus:ring-[#0b8f6a] outline-none transition"
            />
          </div>

          <div>
            <label className="block text-xs font-bold text-[#5b6b85] uppercase tracking-wider mb-1">
              Email công vụ (Edu)
            </label>
            <input
              type="email"
              required
              value={email}
              onChange={e => setEmail(e.target.value)}
              placeholder="nguyenvana@duongvanthi.edu.vn"
              className="w-full px-3.5 py-2.5 text-sm border border-[#e1e6f0] rounded-xl focus:ring-2 focus:ring-[#0b8f6a] outline-none transition"
            />
          </div>

          <div>
            <label className="block text-xs font-bold text-[#5b6b85] uppercase tracking-wider mb-1">
              Mật khẩu khởi tạo
            </label>
            <input
              type="password"
              required
              value={password}
              onChange={e => setPassword(e.target.value)}
              placeholder="••••••••"
              className="w-full px-3.5 py-2.5 text-sm border border-[#e1e6f0] rounded-xl focus:ring-2 focus:ring-[#0b8f6a] outline-none transition"
            />
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-bold text-[#5b6b85] uppercase tracking-wider mb-1">
                Vai trò đề xuất
              </label>
              <select
                value={role}
                onChange={e => setRole(e.target.value)}
                className="w-full px-3 py-2 text-sm border border-[#e1e6f0] rounded-xl focus:ring-2 focus:ring-[#0b8f6a] outline-none bg-white"
              >
                <option value="GVCN">GV Chủ Nhiệm</option>
                <option value="BGH">Ban Giám Hiệu</option>
                <option value="TAM_LY">Tổ Tâm Lý</option>
              </select>
            </div>

            <div>
              <label className="block text-xs font-bold text-[#5b6b85] uppercase tracking-wider mb-1">
                Lớp phụ trách
              </label>
              <select
                value={assignedClass}
                onChange={e => setAssignedClass(e.target.value)}
                className="w-full px-3 py-2 text-sm border border-[#e1e6f0] rounded-xl focus:ring-2 focus:ring-[#0b8f6a] outline-none bg-white"
              >
                <option value="10A1">Lớp 10A1</option>
                <option value="10A2">Lớp 10A2</option>
                <option value="10B1">Lớp 10B1</option>
                <option value="11A1">Lớp 11A1</option>
                <option value="11A3">Lớp 11A3</option>
                <option value="12A1">Lớp 12A1</option>
                <option value="ALL">Toàn trường (BGH)</option>
              </select>
            </div>
          </div>

          <button
            type="submit"
            disabled={isLoading}
            className="w-full bg-[#0b8f6a] hover:bg-[#087859] text-white py-2.5 rounded-xl font-semibold text-sm shadow transition disabled:opacity-50 mt-2"
          >
            {isLoading ? 'Đang tạo tài khoản...' : 'Đăng Ký & Vào Hệ Thống'}
          </button>
        </form>

        <div className="mt-6 text-center text-xs text-[#5b6b85] flex justify-between">
          <Link href="/auth/login" className="text-[#0b8f6a] hover:underline font-medium">
            ← Đã có tài khoản? Đăng nhập
          </Link>
          <Link href="/" className="text-[#5b6b85] hover:underline">
            Về Cổng học sinh
          </Link>
        </div>
      </div>
    </div>
  )
}
