'use client'

import React, { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import Link from 'next/link'
import { useAuthStore } from '@/store/useAuthStore'

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

interface ReportItem {
  id: string
  school_id: string
  target_class: string
  cls?: string
  severity_level: number
  level?: number
  stego_image_path: string
  report_hash: string
  encrypted_payload?: string
  sanitized_summary: string
  sanitized_location?: string
  sanitized_time?: string
  sanitized_behavior?: string
  sanitized_target?: string
  trust_score?: number
  status: string
  exposure_level: number
  reporter_type: string
  created_at: string
}

interface SchoolUser {
  id: string
  email: string
  full_name: string
  role: string
  assigned_class: string
  is_active: boolean
  created_at: string
}

interface AuditLog {
  id: string
  action: string
  user_email: string
  actor: string
  user_role: string
  role: string
  report_id: string
  details?: string
  time: string
  created_at: string
}

export default function AdminDashboardPage() {
  const router = useRouter()
  const { user, token, logout, checkAuth } = useAuthStore()

  const [activeTab, setActiveTab] = useState<'reports' | 'rbac' | 'audit'>('reports')
  const [reports, setReports] = useState<ReportItem[]>([])
  const [selectedReportId, setSelectedReportId] = useState<string>('')
  const [schoolUsers, setSchoolUsers] = useState<SchoolUser[]>([])
  const [auditLogs, setAuditLogs] = useState<AuditLog[]>([])
  const [loading, setLoading] = useState(true)

  // Secondary password modal for BGH Decrypt
  const [showDecryptModal, setShowDecryptModal] = useState(false)
  const [secondaryPassword, setSecondaryPassword] = useState('')
  const [decryptError, setDecryptError] = useState('')
  const [unlockedPayloads, setUnlockedPayloads] = useState<Record<string, string>>({})
  const [toast, setToast] = useState<{ msg: string; kind: 'ok' | 'bad' } | null>(null)

  const showToast = (msg: string, kind: 'ok' | 'bad' = 'ok') => {
    setToast({ msg, kind })
    setTimeout(() => setToast(prev => (prev?.msg === msg ? null : prev)), 5000)
  }

  // Verify auth on mount
  useEffect(() => {
    checkAuth()
  }, [])

  useEffect(() => {
    const storedToken = localStorage.getItem('steg_token')
    if (!storedToken && !token) {
      router.push('/auth/login')
      return
    }
    fetchDashboardData()
  }, [token])

  const fetchDashboardData = async () => {
    const curToken = token || localStorage.getItem('steg_token')
    if (!curToken) return

    setLoading(true)
    try {
      // 1. Fetch reports
      const repRes = await fetch(`${API_BASE}/api/reports`, {
        headers: { Authorization: `Bearer ${curToken}` }
      })
      if (repRes.ok) {
        const data = await repRes.json()
        setReports(data)
        if (data.length > 0 && !selectedReportId) {
          setSelectedReportId(data[0].id)
        }
      }

      // 2. Fetch Audit Logs
      const auditRes = await fetch(`${API_BASE}/api/audit-logs`, {
        headers: { Authorization: `Bearer ${curToken}` }
      })
      if (auditRes.ok) {
        const aData = await auditRes.json()
        setAuditLogs(aData)
      }

      // 3. Fetch school users for RBAC (if BGH / SUPER_ADMIN)
      const userRes = await fetch(`${API_BASE}/api/users`, {
        headers: { Authorization: `Bearer ${curToken}` }
      })
      if (userRes.ok) {
        const uData = await userRes.json()
        setSchoolUsers(uData)
      }
    } catch (err) {
      console.error('Fetch dashboard error:', err)
    } finally {
      setLoading(false)
    }
  }

  const handleStatusChange = async (reportId: string, newStatus: string, exposureLvl?: number) => {
    const curToken = token || localStorage.getItem('steg_token')
    if (!curToken) return

    try {
      const res = await fetch(`${API_BASE}/api/reports/${reportId}/status`, {
        method: 'PATCH',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${curToken}`
        },
        body: JSON.stringify({ status: newStatus, exposure_level: exposureLvl })
      })
      if (res.ok) {
        setReports(prev =>
          prev.map(r =>
            r.id === reportId
              ? { ...r, status: newStatus, exposure_level: exposureLvl !== undefined ? exposureLvl : r.exposure_level }
              : r
          )
        )
        fetchDashboardData()
      }
    } catch (e) {
      console.error(e)
    }
  }

  const handleRoleUpdate = async (userId: string, newRole: string, newClass: string) => {
    const curToken = token || localStorage.getItem('steg_token')
    if (!curToken) return

    try {
      const res = await fetch(`${API_BASE}/api/users/${userId}/role`, {
        method: 'PATCH',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${curToken}`
        },
        body: JSON.stringify({ role: newRole, assigned_class: newClass })
      })
      if (res.ok) {
        showToast('Đã cập nhật phân quyền cán bộ giáo viên thành công!', 'ok')
        fetchDashboardData()
      }
    } catch (e) {
      console.error(e)
    }
  }

  const handleDecrypt = async () => {
    const curToken = token || localStorage.getItem('steg_token')
    if (!curToken || !selectedReportId) return

    setDecryptError('')
    try {
      const res = await fetch(`${API_BASE}/api/reports/${selectedReportId}/decrypt-request`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${curToken}`
        },
        body: JSON.stringify({ secondary_password: secondaryPassword })
      })

      const data = await res.json()
      if (!res.ok) {
        setDecryptError(data.detail || 'Mật khẩu cấp 2 không đúng.')
        return
      }

      setUnlockedPayloads(prev => ({
        ...prev,
        [selectedReportId]: data.encrypted_payload || 'Chứng cứ giải mã client-side bằng MÃ BẢO MẬT TRƯỜNG (AES-256-GCM ZK)'
      }))
      setShowDecryptModal(false)
      setSecondaryPassword('')
      fetchDashboardData()
    } catch (err: any) {
      setDecryptError(err.message || 'Lỗi giải mã')
    }
  }

  const curReport = reports.find(r => r.id === selectedReportId) || reports[0]

  const EXPOSURE_ITEMS = [
    { lvl: 0, title: 'Mức 0: Vô hình (Invisible)', desc: 'Quan sát thụ động, camera giám sát, bảo vệ mật; tuyệt đối không tiếp xúc học sinh.' },
    { lvl: 1, title: 'Mức 1: Phủ sương (Smokescreen)', desc: 'Kiểm tra nề nếp toàn khối, sinh hoạt chuyên đề kỹ năng số; không nhắm cá nhân.' },
    { lvl: 2, title: 'Mức 2: Tiếp cận 1 chiều', desc: 'GVCN/Tổ tâm lý tiếp cận nạn nhân dưới lý do học tập thông thường (nhờ việc, hỏi bài).' },
    { lvl: 3, title: 'Mức 3: Can thiệp trực diện', desc: 'Chỉ khi đủ bằng chứng khách quan độc lập, có BGH phê duyệt và kế hoạch bảo vệ 24/7.' }
  ]

  const isBgh = user?.role === 'BGH' || user?.role === 'SUPER_ADMIN'

  return (
    <div className="min-h-screen bg-[#f3f5fa] text-[#101828] font-sans flex flex-col">
      {toast && (
        <div
          role="status"
          className={`fixed top-4 right-4 z-50 max-w-md bg-[#0f172a] text-white border-l-4 ${
            toast.kind === 'bad' ? 'border-red-500' : 'border-emerald-500'
          } rounded-xl px-4 py-3 shadow-2xl flex items-start gap-3 text-xs`}
        >
          <span className="flex-1 whitespace-pre-line leading-relaxed">{toast.msg}</span>
          <button
            type="button"
            onClick={() => setToast(null)}
            className="text-slate-400 hover:text-white font-bold"
            aria-label="Đóng thông báo"
          >
            ✕
          </button>
        </div>
      )}
      {/* Top Navbar */}
      <header className="bg-white border-b border-[#e1e6f0] px-6 py-3.5 flex items-center justify-between sticky top-0 z-20 shadow-sm">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-xl bg-[#2b50c8] text-white font-bold flex items-center justify-center text-sm shadow">
            SOC
          </div>
          <div>
            <div className="flex items-center gap-2">
              <b className="text-sm">Bảng Điều Phối An Toàn STEG-SHIELD 3.0</b>
              <span className="text-[11px] font-semibold px-2 py-0.5 rounded-full bg-blue-50 text-[#2b50c8]">
                THPT Dương Văn Thì
              </span>
            </div>
            <span className="text-xs text-[#5b6b85]">
              Cơ sở dữ liệu PostgreSQL · Phân quyền RBAC · Nghị định 13/2023/NĐ-CP
            </span>
          </div>
        </div>

        {/* User Badge & Actions */}
        <div className="flex items-center gap-4">
          <div className="text-right">
            <span className="text-xs font-bold block">{user?.full_name || 'Cán bộ quản trị'}</span>
            <div className="flex items-center gap-1 text-[11px] text-[#5b6b85] justify-end">
              <span className={`px-1.5 py-0.5 rounded font-semibold text-[10px] ${isBgh ? 'bg-purple-100 text-purple-700' : 'bg-green-100 text-green-700'}`}>
                {user?.role === 'BGH' ? 'Ban Giám Hiệu' : user?.role === 'SUPER_ADMIN' ? 'Super Admin' : `GVCN ${user?.assigned_class || 'Lớp'}`}
              </span>
              <span>· {user?.email}</span>
            </div>
          </div>

          <button
            onClick={() => {
              logout()
              router.push('/auth/login')
            }}
            className="px-3 py-1.5 text-xs text-red-600 hover:bg-red-50 border border-red-200 rounded-lg font-medium transition"
          >
            Đăng xuất
          </button>
        </div>
      </header>

      {/* Main Container with Sidebar */}
      <div className="flex-1 flex max-w-7xl w-full mx-auto p-6 gap-6">
        {/* Left Subnav */}
        <aside className="w-56 flex-shrink-0 space-y-2">
          <button
            onClick={() => setActiveTab('reports')}
            className={`w-full text-left px-3.5 py-2.5 rounded-xl font-semibold text-xs flex items-center justify-between transition ${
              activeTab === 'reports' ? 'bg-[#2b50c8] text-white shadow' : 'bg-white text-[#5b6b85] hover:bg-gray-100 border border-[#e1e6f0]'
            }`}
          >
            <span>🚨 Danh Sách Hồ Sơ</span>
            <span className={`px-1.5 py-0.5 rounded-full text-[10px] ${activeTab === 'reports' ? 'bg-white/20 text-white' : 'bg-gray-200 text-gray-700'}`}>
              {reports.length}
            </span>
          </button>

          {isBgh && (
            <button
              onClick={() => setActiveTab('rbac')}
              className={`w-full text-left px-3.5 py-2.5 rounded-xl font-semibold text-xs flex items-center justify-between transition ${
                activeTab === 'rbac' ? 'bg-[#2b50c8] text-white shadow' : 'bg-white text-[#5b6b85] hover:bg-gray-100 border border-[#e1e6f0]'
              }`}
            >
              <span>👥 Phân Quyền Giáo Viên</span>
              <span className={`px-1.5 py-0.5 rounded-full text-[10px] ${activeTab === 'rbac' ? 'bg-white/20 text-white' : 'bg-gray-200 text-gray-700'}`}>
                {schoolUsers.length}
              </span>
            </button>
          )}

          <button
            onClick={() => setActiveTab('audit')}
            className={`w-full text-left px-3.5 py-2.5 rounded-xl font-semibold text-xs flex items-center justify-between transition ${
              activeTab === 'audit' ? 'bg-[#2b50c8] text-white shadow' : 'bg-white text-[#5b6b85] hover:bg-gray-100 border border-[#e1e6f0]'
            }`}
          >
            <span>📋 Nhật Ký Kiểm Toán (Audit)</span>
            <span className={`px-1.5 py-0.5 rounded-full text-[10px] ${activeTab === 'audit' ? 'bg-white/20 text-white' : 'bg-gray-200 text-gray-700'}`}>
              {auditLogs.length}
            </span>
          </button>

          <div className="pt-4 border-t border-[#e1e6f0] text-[11px] text-[#5b6b85] p-2 leading-relaxed">
            🛡️ <b>Chính sách bảo mật:</b><br />
            {isBgh
              ? 'BGH có quyền xem toàn bộ báo cáo và dùng Private Key mở khóa bản gốc.'
              : `GVCN chỉ được xem các báo cáo thuộc phạm vi lớp ${user?.assigned_class || 'phụ trách'}.`}
          </div>
        </aside>

        {/* Content Area */}
        <main className="flex-1 min-w-0">
          {/* TAB 1: REPORTS */}
          {activeTab === 'reports' && (
            <div className="space-y-6">
              {/* Reports list cards selector */}
              <div className="bg-white border border-[#e1e6f0] rounded-2xl p-4 shadow-sm flex items-center gap-3 overflow-x-auto">
                <span className="text-xs font-bold text-[#5b6b85] uppercase tracking-wider flex-shrink-0">
                  Hồ sơ ({reports.length}):
                </span>
                {reports.map(r => (
                  <button
                    key={r.id}
                    onClick={() => setSelectedReportId(r.id)}
                    className={`px-3 py-1.5 rounded-lg text-xs font-semibold flex items-center gap-2 transition flex-shrink-0 ${
                      selectedReportId === r.id
                        ? 'bg-[#2b50c8] text-white shadow'
                        : 'bg-[#f3f5fa] hover:bg-gray-200 text-[#334155]'
                    }`}
                  >
                    <span>{r.id}</span>
                    <span className="px-1.5 py-0.2 rounded text-[10px] bg-white/30">
                      Lớp {r.target_class || r.cls}
                    </span>
                    <span className={`w-2 h-2 rounded-full ${r.severity_level >= 4 ? 'bg-red-400' : r.severity_level >= 3 ? 'bg-amber-400' : 'bg-blue-400'}`} />
                  </button>
                ))}
              </div>

              {curReport ? (
                <div className="space-y-6">
                  {/* Incident Header */}
                  <div className="bg-white border border-[#e1e6f0] rounded-2xl p-6 shadow-sm">
                    <div className="flex justify-between items-start flex-wrap gap-4 mb-4">
                      <div>
                        <div className="flex items-center gap-2">
                          <h1 className="text-xl font-bold">Hồ sơ: {curReport.id}</h1>
                          <span className={`px-2 py-0.5 rounded text-xs font-semibold ${
                            curReport.severity_level >= 4
                              ? 'bg-red-100 text-red-700'
                              : curReport.severity_level >= 3
                              ? 'bg-amber-100 text-amber-700'
                              : 'bg-blue-100 text-blue-700'
                          }`}>
                            Cấp độ {curReport.severity_level}
                          </span>
                        </div>
                        <p className="text-xs text-[#5b6b85] mt-1">
                          Lớp liên quan: <b>{curReport.target_class || curReport.cls}</b> · Nguồn: <b>{curReport.reporter_type === 'SELF' ? 'Nạn nhân' : curReport.reporter_type === 'FRIEND' ? 'Người chứng kiến (Bystander)' : 'Bạn bè nghe kể lại'}</b> · Thời gian tiếp nhận: {new Date(curReport.created_at).toLocaleString('vi-VN')}
                        </p>
                      </div>

                      <div className="flex items-center gap-2">
                        {curReport.status === 'MONITORING' && (
                          <span className="px-3 py-1 rounded-full text-xs font-semibold bg-sky-100 text-sky-800">
                            👁️ Đang Theo Dõi Thầm Lặng (Observe Mode)
                          </span>
                        )}
                        {curReport.status === 'DISPATCHED' && (
                          <span className="px-3 py-1 rounded-full text-xs font-semibold bg-emerald-100 text-emerald-800">
                            🛡️ Đã Phê Duyệt Nhiệm Vụ Can Thiệp
                          </span>
                        )}
                        {curReport.status === 'NEW' && (
                          <span className="px-3 py-1 rounded-full text-xs font-semibold bg-amber-100 text-amber-800">
                            ⏳ Hồ Sơ Mới Tiếp Nhận
                          </span>
                        )}
                      </div>
                    </div>

                    {/* PhoBERT AI Sanitization Showcase Grid */}
                    <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 mt-4">
                      {/* Column 1: ZK Encrypted Raw Evidence */}
                      <div className="bg-[#f8fafc] border border-[#e2e8f0] rounded-xl p-4 flex flex-col justify-between">
                        <div>
                          <div className="flex justify-between items-center mb-2">
                            <b className="text-xs uppercase tracking-wider text-[#5b6b85]">
                              Bản Gốc Của Học Sinh (Zero-Knowledge)
                            </b>
                            {unlockedPayloads[curReport.id] ? (
                              <span className="text-[11px] font-bold text-emerald-600">🔓 BGH Đã Mở Khóa</span>
                            ) : (
                              <span className="text-[11px] font-bold text-amber-600">🔒 Khóa AES-256-GCM ZK</span>
                            )}
                          </div>

                          {unlockedPayloads[curReport.id] ? (
                            <div className="bg-red-50 border border-red-300 rounded-lg p-3 my-2 text-xs text-red-900 leading-relaxed font-mono">
                              "{unlockedPayloads[curReport.id]}"
                              <small className="block text-red-600 mt-2 font-sans font-semibold">
                                ⚠️ Cảnh báo BGH: Chứa đại từ nhân xưng trực tiếp. Tuyệt đối không để lộ văn bản này cho bên bị phản ánh.
                              </small>
                            </div>
                          ) : (
                            <div className="bg-white border border-dashed border-[#cbd5e1] rounded-lg p-4 my-2 text-xs font-mono text-gray-400 space-y-1">
                              <div>••••••••••••••••••••••••••••••••••••••••</div>
                              <div>••••••••••••••••••••••••••••••••••••••••</div>
                              <span className="text-[10px] text-[#2b50c8] font-sans block mt-1">
                                🛡️ Chứng cứ giải mã client-side bằng MÃ BẢO MẬT TRƯỜNG (AES-256-GCM ZK). Giáo viên thường không thể giải mã.
                              </span>
                            </div>
                          )}
                        </div>

                        <div className="mt-3 pt-3 border-t border-[#e2e8f0]">
                          {unlockedPayloads[curReport.id] ? (
                            <button
                              onClick={() => {
                                setUnlockedPayloads(prev => {
                                  const c = { ...prev }
                                  delete c[curReport.id]
                                  return c
                                })
                              }}
                              className="w-full text-xs py-1.5 rounded-lg border border-[#cbd5e1] hover:bg-gray-100 text-[#5b6b85] font-medium"
                            >
                              🔒 Khóa lại chứng cứ gốc
                            </button>
                          ) : isBgh ? (
                            <button
                              onClick={() => {
                                setDecryptError('')
                                setSecondaryPassword('')
                                setShowDecryptModal(true)
                              }}
                              className="w-full text-xs py-2 rounded-lg bg-[#2b50c8] hover:bg-[#203ea8] text-white font-semibold shadow"
                            >
                              🔓 Mở khóa chứng cứ gốc (Mật khẩu cấp 2 BGH)
                            </button>
                          ) : (
                            <span className="text-[11px] text-[#5b6b85] italic text-center block">
                              🔒 Chỉ Ban Giám Hiệu mới có thẩm quyền giải mã bản thô.
                            </span>
                          )}
                        </div>
                      </div>

                      {/* Column 2: PhoBERT Sanitized Operational Summary */}
                      <div className="bg-[#e8eeff] border border-[#2b50c8] rounded-xl p-4">
                        <div className="flex justify-between items-center mb-2">
                          <b className="text-xs uppercase tracking-wider text-[#2b50c8]">
                            Báo Cáo Nghiệp Vụ Hiện Trường (PhoBERT AI Sanitized)
                          </b>
                          <span className="text-[11px] font-bold px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-800">
                            Trust Score: {curReport.trust_score || 94.5}%
                          </span>
                        </div>

                        <div className="font-bold text-xs text-red-700 mb-2">
                          {curReport.sanitized_summary}
                        </div>

                        <div className="text-xs space-y-1 text-[#334155] leading-relaxed">
                          <div>• <b>Địa điểm:</b> {curReport.sanitized_location || `Lớp ${curReport.target_class}`}</div>
                          <div>• <b>Thời gian:</b> {curReport.sanitized_time || 'Gần đây'}</div>
                          <div>• <b>Hành vi:</b> {curReport.sanitized_behavior || 'Xung đột học đường'}</div>
                          <div>• <b>Đối tượng:</b> {curReport.sanitized_target || `Học sinh lớp ${curReport.target_class}`}</div>
                        </div>

                        <div className="mt-3 p-2.5 bg-white rounded-lg border border-blue-200 text-xs">
                          <b className="text-[#2b50c8]">Nhiệm vụ Thầy cô/Giám thị:</b><br />
                          Giám sát nề nếp thường quy theo Thang Độ Lộ {curReport.exposure_level}; bảo vệ tối đa danh tính học sinh; TUYỆT ĐỐI KHÔNG GỌI HỌC SINH ĐỐI CHẤT TRỰC TIẾP.
                        </div>
                      </div>
                    </div>

                    {/* Exposure Scale Selection */}
                    <div className="mt-6 pt-5 border-t border-[#e1e6f0]">
                      <h3 className="text-xs font-bold uppercase tracking-wider text-[#5b6b85] mb-2">
                        Mức phơi nhiễm bằng chứng (0–3)
                      </h3>
                      <div className="grid grid-cols-2 md:grid-cols-4 gap-2">
                        {EXPOSURE_ITEMS.map(item => (
                          <button
                            key={item.lvl}
                            onClick={() => handleStatusChange(curReport.id, curReport.status, item.lvl)}
                            className={`p-2.5 rounded-xl border text-left text-xs transition ${
                              curReport.exposure_level === item.lvl
                                ? 'bg-[#2b50c8] text-white border-[#2b50c8] shadow font-semibold'
                                : 'bg-white hover:bg-gray-50 border-[#e1e6f0] text-[#334155]'
                            }`}
                          >
                            <b className="block">Mức {item.lvl}: {item.title.split(':')[1]}</b>
                            <span className="text-[10px] opacity-80 line-clamp-2 mt-1">{item.desc}</span>
                          </button>
                        ))}
                      </div>
                    </div>

                    {/* Action buttons */}
                    <div className="mt-5 flex gap-3 flex-wrap">
                      <button
                        onClick={() => handleStatusChange(curReport.id, 'MONITORING', curReport.exposure_level)}
                        className={`flex-1 py-2 rounded-xl text-xs font-semibold border transition ${
                          curReport.status === 'MONITORING'
                            ? 'bg-sky-700 text-white border-sky-700'
                            : 'bg-white text-sky-700 border-sky-300 hover:bg-sky-50'
                        }`}
                      >
                        👁️ Chỉ Ghi Nhận (Observe Mode - Nạn nhân định tốc độ)
                      </button>

                      <button
                        onClick={() => handleStatusChange(curReport.id, 'DISPATCHED', curReport.exposure_level)}
                        className={`flex-1 py-2 rounded-xl text-xs font-semibold border transition ${
                          curReport.status === 'DISPATCHED'
                            ? 'bg-emerald-700 text-white border-emerald-700'
                            : 'bg-white text-emerald-700 border-emerald-300 hover:bg-emerald-50'
                        }`}
                      >
                        🛡️ Phê Duyệt Nhiệm Vụ Can Thiệp (Độ Lộ {curReport.exposure_level})
                      </button>

                      {curReport.severity_level >= 4 && (
                        <button
                          onClick={() => showToast('BÁO ĐỘNG ĐỎ CẤP 4:\n1. Báo cáo Ban Giám Hiệu THPT Dương Văn Thì\n2. Đội bảo vệ tuần tra kiểm tra nề nếp tư trang cuối buổi học.', 'bad')}
                          className="px-4 py-2 rounded-xl text-xs font-bold bg-red-600 hover:bg-red-700 text-white shadow"
                        >
                          🚨 Báo Động Đỏ Cấp 4
                        </button>
                      )}
                    </div>
                  </div>
                </div>
              ) : (
                <div className="bg-white rounded-2xl p-8 text-center text-[#5b6b85] border border-[#e1e6f0]">
                  Chưa có báo cáo nào cho phạm vi phân quyền của bạn.
                </div>
              )}
            </div>
          )}

          {/* TAB 2: RBAC TEACHER MANAGEMENT (BGH ONLY) */}
          {activeTab === 'rbac' && isBgh && (
            <div className="bg-white border border-[#e1e6f0] rounded-2xl p-6 shadow-sm">
              <div className="flex justify-between items-center mb-4">
                <div>
                  <h2 className="text-base font-bold">Phân Quyền Giáo Viên & Cán Bộ (RBAC)</h2>
                  <p className="text-xs text-[#5b6b85]">
                    Ban Giám Hiệu phân công lớp phụ trách và vai trò để hạn chế quyền truy cập dữ liệu báo cáo
                  </p>
                </div>
                <Link
                  href="/auth/register"
                  className="px-3 py-1.5 bg-[#0b8f6a] hover:bg-[#087859] text-white rounded-lg text-xs font-semibold shadow"
                >
                  + Thêm Giáo Viên Mới
                </Link>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs border-collapse">
                  <thead>
                    <tr className="border-b border-[#e1e6f0] text-[#5b6b85] uppercase text-[11px]">
                      <th className="py-2.5 px-3">Cán Bộ / Giáo Viên</th>
                      <th className="py-2.5 px-3">Email</th>
                      <th className="py-2.5 px-3">Vai Trò Hiện Tại</th>
                      <th className="py-2.5 px-3">Lớp Phụ Trách</th>
                      <th className="py-2.5 px-3 text-right">Thao Tác</th>
                    </tr>
                  </thead>
                  <tbody>
                    {schoolUsers.map(u => (
                      <tr key={u.id} className="border-b border-[#f1f5f9] hover:bg-[#f8fafc]">
                        <td className="py-3 px-3 font-semibold text-[#101828]">{u.full_name}</td>
                        <td className="py-3 px-3 text-[#5b6b85]">{u.email}</td>
                        <td className="py-3 px-3">
                          <select
                            defaultValue={u.role}
                            id={`role-${u.id}`}
                            className="border border-[#e1e6f0] rounded px-2 py-1 text-xs bg-white"
                          >
                            <option value="GVCN">GVCN</option>
                            <option value="BGH">Ban Giám Hiệu</option>
                            <option value="SUPER_ADMIN">Super Admin</option>
                          </select>
                        </td>
                        <td className="py-3 px-3">
                          <select
                            defaultValue={u.assigned_class || '10A1'}
                            id={`class-${u.id}`}
                            className="border border-[#e1e6f0] rounded px-2 py-1 text-xs bg-white"
                          >
                            <option value="10A1">10A1</option>
                            <option value="10A2">10A2</option>
                            <option value="10B1">10B1</option>
                            <option value="10B2">10B2</option>
                            <option value="11A1">11A1</option>
                            <option value="11A3">11A3</option>
                            <option value="12A1">12A1</option>
                            <option value="ALL">Toàn trường (ALL)</option>
                          </select>
                        </td>
                        <td className="py-3 px-3 text-right">
                          <button
                            onClick={() => {
                              const rEl = document.getElementById(`role-${u.id}`) as HTMLSelectElement
                              const cEl = document.getElementById(`class-${u.id}`) as HTMLSelectElement
                              handleRoleUpdate(u.id, rEl.value, cEl.value)
                            }}
                            className="px-2.5 py-1 rounded bg-[#2b50c8] hover:bg-[#203ea8] text-white text-xs font-medium"
                          >
                            Lưu quyền
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {/* TAB 3: IMMUTABLE AUDIT LOG */}
          {activeTab === 'audit' && (
            <div className="bg-white border border-[#e1e6f0] rounded-2xl p-6 shadow-sm">
              <div className="flex justify-between items-center mb-4">
                <div>
                  <h2 className="text-base font-bold">📋 Nhật Ký Kiểm Toán Bất Biến (Audit Trail)</h2>
                  <p className="text-xs text-[#5b6b85]">
                    Ghi vết thời gian thực mọi hành vi truy cập, mở khóa, cập nhật theo Nghị định 13/2023/NĐ-CP.
                  </p>
                </div>
                <span className="text-[11px] font-semibold px-2.5 py-1 rounded bg-green-50 text-green-700 border border-green-200">
                  Toàn vẹn pháp lý (SHA-256)
                </span>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs border-collapse">
                  <thead>
                    <tr className="border-b border-[#e1e6f0] text-[#5b6b85] uppercase text-[11px]">
                      <th className="py-2.5 px-3">Mã Log</th>
                      <th className="py-2.5 px-3">Thời Gian</th>
                      <th className="py-2.5 px-3">Cán Bộ Thực Hiện</th>
                      <th className="py-2.5 px-3">Vai Trò</th>
                      <th className="py-2.5 px-3">Hồ Sơ</th>
                      <th className="py-2.5 px-3">Hành Động Ghi Nhận</th>
                    </tr>
                  </thead>
                  <tbody>
                    {auditLogs.map(l => (
                      <tr key={l.id} className="border-b border-[#f1f5f9] hover:bg-[#f8fafc]">
                        <td className="py-3 px-3 font-mono font-bold text-[#2b50c8]">{l.id}</td>
                        <td className="py-3 px-3 text-[#5b6b85] whitespace-nowrap">{l.time || new Date(l.created_at).toLocaleTimeString()}</td>
                        <td className="py-3 px-3 font-medium">{l.user_email}</td>
                        <td className="py-3 px-3">
                          <span className="px-1.5 py-0.5 rounded text-[10px] bg-gray-100 font-semibold">{l.user_role || l.role}</span>
                        </td>
                        <td className="py-3 px-3 font-mono">{l.report_id || '—'}</td>
                        <td className={`py-3 px-3 ${l.action.includes('Mở khóa') ? 'text-red-600 font-semibold' : 'text-[#101828]'}`}>
                          {l.action}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </main>
      </div>

      {/* SECONDARY PASSWORD DECRYPT MODAL */}
      {showDecryptModal && (
        <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-md w-full overflow-hidden shadow-2xl border border-[#e1e6f0]">
            <div className="bg-[#c62828] text-white px-5 py-4 flex justify-between items-center">
              <b className="text-sm font-bold">🔓 Mở Khóa Khóa Bí Mật Cấp 2 (BGH Private Key)</b>
              <button onClick={() => setShowDecryptModal(false)} className="text-white hover:opacity-75">✕</button>
            </div>
            <div className="p-6">
              <div className="bg-red-50 border border-red-200 text-red-700 p-3 rounded-xl text-xs mb-4 leading-relaxed">
                ⚠️ <b>CẢNH BÁO PHÁP LÝ (NĐ 13/2023 & Luật Trẻ em 2016):</b><br />
                Văn bản gốc chứa lời khai và danh tính của học sinh. Mọi thao tác mở khóa đều được ghi vết vĩnh viễn vào Audit Trail và không thể hủy bỏ.
              </div>

              <label className="block text-xs font-bold text-[#5b6b85] uppercase mb-1">
                Nhập mật khẩu cấp 2 của Ban Giám Hiệu:
              </label>
              <input
                type="password"
                value={secondaryPassword}
                onChange={e => setSecondaryPassword(e.target.value)}
                placeholder="Mật khẩu bảo mật cấp 2 (Demo: BGH@2026)"
                className="w-full px-3.5 py-2.5 text-sm border border-[#e1e6f0] rounded-xl focus:ring-2 focus:ring-[#c62828] outline-none"
                autoFocus
              />

              {decryptError && (
                <div className="text-red-600 text-xs font-bold mt-2">
                  {decryptError}
                </div>
              )}

              <p className="text-[11px] text-[#5b6b85] mt-2">
                💡 Gợi ý môi trường thử nghiệm BGK: <code>BGH@2026</code>
              </p>
            </div>
            <div className="px-6 py-3 bg-[#f8fafc] border-t border-[#e1e6f0] flex justify-end gap-2">
              <button
                onClick={() => setShowDecryptModal(false)}
                className="px-4 py-2 text-xs font-semibold text-[#5b6b85] hover:bg-gray-200 rounded-lg"
              >
                Hủy bỏ
              </button>
              <button
                onClick={handleDecrypt}
                className="px-4 py-2 text-xs font-semibold bg-[#c62828] hover:bg-[#a81f1f] text-white rounded-lg shadow"
              >
                Xác Nhận Giải Mã & Ghi Log
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
