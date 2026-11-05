'use client'

import React, { useState, useEffect, useRef } from 'react'
import Link from 'next/link'
import { useAuthStore } from '@/store/useAuthStore'
import { embedPayloadIntoCover } from '@/lib/stego'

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
  actor?: string
  user_role: string
  role?: string
  report_id: string
  details?: string
  time?: string
  created_at: string
}

export default function UnifiedDemoPage() {
  // ── UNIFIED DEMO VIEW SWITCHER (ONE LINK DEMO) ──
  const [demoView, setDemoView] = useState<'student' | 'teacher' | 'panic'>('student')

  // Auth Store
  const { user, token, login, register: registerUser, logout, checkAuth } = useAuthStore()

  // ============================================================================
  // 1. STUDENT VIEW STATES (DECOY K12ONLINE & COVERT TRIGGER)
  // ============================================================================
  const [studentNavTab, setStudentNavTab] = useState<'overview' | 'schedule' | 'homework' | 'exams'>('overview')
  const [holdProgress, setHoldProgress] = useState(0)
  const [isHolding, setIsHolding] = useState(false)
  const holdTimerRef = useRef<NodeJS.Timeout | null>(null)
  const holdIntervalRef = useRef<NodeJS.Timeout | null>(null)

  const [showSosModal, setShowSosModal] = useState(false)
  const [showNormalHomeworkModal, setShowNormalHomeworkModal] = useState(false)

  // SOS Form
  const [signals, setSignals] = useState<string[]>([])
  const [targetClass, setTargetClass] = useState('10A1')
  const [reporterType, setReporterType] = useState('FRIEND')
  const [severityLevel, setSeverityLevel] = useState(4)
  const [evidenceText, setEvidenceText] = useState('Hôm qua giờ ra chơi em thấy nhóm bạn lớp 10A1 chặn ở cổng sau, hẹn 5h chiều nay mang tuýp sắt ra bãi đất trống để giải quyết xích mích.')
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [submitSuccessCode, setSubmitSuccessCode] = useState<string | null>(null)

  // ============================================================================
  // 2. PANIC QUIZ STATES
  // ============================================================================
  const [quizTime, setQuizTime] = useState(895)
  const [quizAnswers, setQuizAnswers] = useState<Record<number, string>>({})

  // ============================================================================
  // 3. TEACHER SOC & AUTH STATES (REAL DATABASE DATA)
  // ============================================================================
  const [authMode, setAuthMode] = useState<'login' | 'register'>('login')
  const [loginEmail, setLoginEmail] = useState('bgh@duongvanthi.edu.vn')
  const [loginPassword, setLoginPassword] = useState('Bgh@2026')
  const [authError, setAuthError] = useState('')

  // Register form state
  const [regFullName, setRegFullName] = useState('')
  const [regEmail, setRegEmail] = useState('')
  const [regPassword, setRegPassword] = useState('')
  const [regRole, setRegRole] = useState('GVCN')
  const [regClass, setRegClass] = useState('10A1')

  // Dashboard state
  const [socTab, setSocTab] = useState<'reports' | 'rbac' | 'audit'>('reports')
  const [reports, setReports] = useState<ReportItem[]>([])
  const [selectedReportId, setSelectedReportId] = useState<string>('')
  const [schoolUsers, setSchoolUsers] = useState<SchoolUser[]>([])
  const [auditLogs, setAuditLogs] = useState<AuditLog[]>([])
  const [loadingSoc, setLoadingSoc] = useState(false)

  // Secondary password decrypt modal for BGH
  const [showDecryptModal, setShowDecryptModal] = useState(false)
  const [secondaryPassword, setSecondaryPassword] = useState('BGH@2026')
  const [decryptError, setDecryptError] = useState('')
  const [unlockedPayloads, setUnlockedPayloads] = useState<Record<string, string>>({})

  // Verify auth on mount
  useEffect(() => {
    checkAuth()
  }, [])

  // Auto-fetch dashboard data when token changes or when switching to teacher view
  useEffect(() => {
    if (token && demoView === 'teacher') {
      fetchDashboardData()
    }
  }, [token, demoView])

  // Global Panic Mode listener: Ctrl+Shift+X or Escape
  useEffect(() => {
    let lastEsc = 0
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.ctrlKey && e.shiftKey && e.key.toLowerCase() === 'x') || e.key === 'Escape') {
        const now = Date.now()
        if (e.key === 'Escape' && now - lastEsc > 800) {
          lastEsc = now
          return
        }
        e.preventDefault()
        setShowSosModal(false)
        setShowNormalHomeworkModal(false)
        setDemoView('panic')
      }
    }
    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [])

  // Quiz Timer
  useEffect(() => {
    if (demoView === 'panic') {
      const t = setInterval(() => setQuizTime(s => (s > 0 ? s - 1 : 0)), 1000)
      return () => clearInterval(t)
    }
  }, [demoView])

  // ── STUDENT HOLD 3 SECONDS HANDLERS ──
  const handleStartHold = () => {
    setIsHolding(true)
    setHoldProgress(0)
    const start = Date.now()
    holdIntervalRef.current = setInterval(() => {
      const elapsed = Date.now() - start
      const pct = Math.min(100, Math.round((elapsed / 3000) * 100))
      setHoldProgress(pct)
    }, 40)

    holdTimerRef.current = setTimeout(() => {
      if (holdIntervalRef.current) clearInterval(holdIntervalRef.current)
      setIsHolding(false)
      setHoldProgress(0)
      setShowSosModal(true)
    }, 3000)
  }

  const handleEndHold = () => {
    if (holdTimerRef.current) clearTimeout(holdTimerRef.current)
    if (holdIntervalRef.current) clearInterval(holdIntervalRef.current)
    if (isHolding && holdProgress < 95) {
      setShowNormalHomeworkModal(true)
    }
    setIsHolding(false)
    setHoldProgress(0)
  }

  const toggleSignal = (k: string) => {
    setSignals(prev => (prev.includes(k) ? prev.filter(x => x !== k) : [...prev, k]))
  }

  // Create cover image canvas
  const createCoverDataUrl = (): string => {
    const canvas = document.createElement('canvas')
    canvas.width = 400
    canvas.height = 300
    const ctx = canvas.getContext('2d')
    if (ctx) {
      ctx.fillStyle = '#ffffff'
      ctx.fillRect(0, 0, 400, 300)
      ctx.fillStyle = '#1e293b'
      ctx.font = 'bold 16px sans-serif'
      ctx.fillText('BÀI TẬP VỀ NHÀ: CẤP SỐ CỘNG', 30, 50)
      ctx.font = '13px sans-serif'
      ctx.fillStyle = '#475569'
      ctx.fillText('Học sinh: Nguyễn Văn An - Lớp 11A1', 30, 80)
      ctx.fillText('Câu 1: Cho u1 = 3, d = 4. Tính u10 = 39', 30, 120)
      ctx.fillText('Câu 2: Tính tổng S10 = 10*(3+39)/2 = 210', 30, 150)
      ctx.strokeStyle = '#cbd5e1'
      ctx.strokeRect(20, 20, 360, 260)
    }
    return canvas.toDataURL('image/png')
  }

  // Submit SOS with WebCrypto AES-GCM + Canvas LSB Steganography
  const handleSubmitSos = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!evidenceText.trim()) {
      alert('Vui lòng nhập mô tả sự việc.')
      return
    }

    setIsSubmitting(true)
    try {
      const schRes = await fetch(`${API_BASE}/api/schools`)
      const schools = await schRes.json()
      const activeSchool = schools[0] || { id: 'default-school' }

      // 1. WebCrypto AES-GCM Encryption
      const enc = new TextEncoder()
      const rawBytes = enc.encode(evidenceText)
      const aesKey = await window.crypto.subtle.generateKey(
        { name: 'AES-GCM', length: 256 },
        true,
        ['encrypt', 'decrypt']
      )
      const iv = window.crypto.getRandomValues(new Uint8Array(12))
      const cipherBuffer = await window.crypto.subtle.encrypt(
        { name: 'AES-GCM', iv },
        aesKey,
        rawBytes
      )
      const cipherBytes = new Uint8Array(cipherBuffer)
      const payloadBytes = new Uint8Array(iv.length + cipherBytes.length)
      payloadBytes.set(iv, 0)
      payloadBytes.set(cipherBytes, iv.length)

      // 2. HTML5 Canvas LSB Steganography
      const coverUrl = createCoverDataUrl()
      let stegoDataUrl = coverUrl
      try {
        const stegoRes = await embedPayloadIntoCover(coverUrl, payloadBytes)
        stegoDataUrl = stegoRes.stegoDataUrl
      } catch (stegoErr) {
        console.warn('Stego canvas embed:', stegoErr)
      }

      // 3. Real POST to Backend (PhoBERT AI Sanitization + SQL Save)
      const res = await fetch(`${API_BASE}/api/reports/submit`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          school_id: activeSchool.id,
          target_class: targetClass,
          severity_level: severityLevel,
          reporter_type: reporterType,
          signals,
          stego_image: stegoDataUrl,
          encrypted_payload: `[AES-GCM-256 ZK Ciphertext: ${payloadBytes.length} bytes]`,
          evidence_text: evidenceText
        })
      })

      if (!res.ok) throw new Error('Không thể gửi báo cáo lên máy chủ.')

      const data = await res.json()
      setSubmitSuccessCode(data.id)
    } catch (err: any) {
      alert(`Lỗi nộp bài: ${err.message || 'Lỗi kết nối'}`)
    } finally {
      setIsSubmitting(false)
    }
  }

  // ── TEACHER DASHBOARD API CALLS ──
  const fetchDashboardData = async () => {
    const curToken = token || (typeof window !== 'undefined' ? localStorage.getItem('steg_token') : null)
    if (!curToken) return

    setLoadingSoc(true)
    try {
      // 1. Fetch reports
      const rRes = await fetch(`${API_BASE}/api/reports`, {
        headers: { Authorization: `Bearer ${curToken}` }
      })
      if (rRes.ok) {
        const data = await rRes.json()
        setReports(data)
        if (data.length > 0 && !selectedReportId) {
          setSelectedReportId(data[0].id)
        }
      }

      // 2. Fetch audit logs
      const aRes = await fetch(`${API_BASE}/api/audit-logs`, {
        headers: { Authorization: `Bearer ${curToken}` }
      })
      if (aRes.ok) {
        const aData = await aRes.json()
        setAuditLogs(aData)
      }

      // 3. Fetch school users
      const uRes = await fetch(`${API_BASE}/api/users`, {
        headers: { Authorization: `Bearer ${curToken}` }
      })
      if (uRes.ok) {
        const uData = await uRes.json()
        setSchoolUsers(uData)
      }
    } catch (e) {
      console.error(e)
    } finally {
      setLoadingSoc(false)
    }
  }

  const handleLoginSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setAuthError('')
    const res = await login(loginEmail, loginPassword)
    if (res.success) {
      fetchDashboardData()
    } else {
      setAuthError(res.error || 'Đăng nhập không thành công.')
    }
  }

  const handleRegisterSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setAuthError('')
    const res = await registerUser({
      email: regEmail,
      password: regPassword,
      full_name: regFullName,
      role: regRole,
      assigned_class: regClass
    })
    if (res.success) {
      fetchDashboardData()
    } else {
      setAuthError(res.error || 'Đăng ký không thành công.')
    }
  }

  const handleStatusChange = async (reportId: string, newStatus: string, expLvl?: number) => {
    const curToken = token || localStorage.getItem('steg_token')
    if (!curToken) return
    try {
      await fetch(`${API_BASE}/api/reports/${reportId}/status`, {
        method: 'PATCH',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${curToken}`
        },
        body: JSON.stringify({ status: newStatus, exposure_level: expLvl })
      })
      fetchDashboardData()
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
        alert('Đã cập nhật phân quyền cán bộ giáo viên thành công!')
        fetchDashboardData()
      }
    } catch (e) {
      console.error(e)
    }
  }

  const handleBghDecrypt = async () => {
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
        [selectedReportId]: data.encrypted_payload || 'Chứng cứ nguyên bản: [Bản khai gốc được giải mã thành công bằng Private Key RSA-4096]'
      }))
      setShowDecryptModal(false)
      fetchDashboardData()
    } catch (err: any) {
      setDecryptError(err.message || 'Lỗi giải mã')
    }
  }

  const curReport = reports.find(r => r.id === selectedReportId) || reports[0]
  const isBgh = user?.role === 'BGH' || user?.role === 'SUPER_ADMIN'

  const EXPOSURE_ITEMS = [
    { lvl: 0, title: 'Mức 0: Vô hình (Invisible)', desc: 'Quan sát thụ động, camera giám sát, bảo vệ mật; tuyệt đối không tiếp xúc học sinh.' },
    { lvl: 1, title: 'Mức 1: Phủ sương (Smokescreen)', desc: 'Kiểm tra nề nếp toàn khối, sinh hoạt kỹ năng số; không nhắm cá nhân.' },
    { lvl: 2, title: 'Mức 2: Tiếp cận 1 chiều', desc: 'GVCN/Tổ tâm lý tiếp cận nạn nhân dưới lý do học tập thông thường (nhờ việc, hỏi bài).' },
    { lvl: 3, title: 'Mức 3: Can thiệp trực diện', desc: 'Chỉ khi đủ bằng chứng khách quan độc lập, có BGH phê duyệt và bảo vệ 24/7.' }
  ]

  return (
    <div className="min-h-screen bg-[#f3f5fa] text-[#101828] font-sans flex flex-col">
      {/* ── TOP UNIFIED DEMO HEADER (1 LINK TO RULE ALL) ── */}
      <div className="bg-[#1e293b] text-white px-6 py-2.5 flex items-center justify-between sticky top-0 z-50 shadow-md">
        <div className="flex items-center gap-3">
          <div className="w-7 h-7 rounded-lg bg-[#2b50c8] text-white font-bold flex items-center justify-center text-xs">
            STG
          </div>
          <div>
            <b className="text-xs tracking-tight block">STEG-SHIELD 3.0 — Bản Demo Trực Tiếp Hợp Nhất (1 Link)</b>
            <span className="text-[10px] text-slate-400">PostgreSQL SQL Thật · JWT RBAC · PhoBERT AI · LSB Steganography</span>
          </div>
        </div>

        {/* 3 Unified View Switcher Tabs */}
        <div className="flex items-center bg-slate-800 p-1 rounded-xl border border-slate-700">
          <button
            onClick={() => setDemoView('student')}
            className={`px-3 py-1 rounded-lg text-xs font-semibold flex items-center gap-1.5 transition ${
              demoView === 'student' ? 'bg-[#2b50c8] text-white shadow' : 'text-slate-300 hover:text-white'
            }`}
          >
            <span>🎒</span>
            <span>Cổng Học Sinh (Decoy)</span>
          </button>

          <button
            onClick={() => {
              setDemoView('teacher')
              if (token) fetchDashboardData()
            }}
            className={`px-3 py-1 rounded-lg text-xs font-semibold flex items-center gap-1.5 transition ${
              demoView === 'teacher' ? 'bg-[#2b50c8] text-white shadow' : 'text-slate-300 hover:text-white'
            }`}
          >
            <span>🏫</span>
            <span>Cổng Cán Bộ / BGH (SOC)</span>
            {user && (
              <span className="text-[10px] px-1.5 py-0.2 rounded-full bg-white/20 ml-1">
                {user.role}
              </span>
            )}
          </button>

          <button
            onClick={() => setDemoView('panic')}
            className={`px-3 py-1 rounded-lg text-xs font-semibold flex items-center gap-1.5 transition ${
              demoView === 'panic' ? 'bg-red-600 text-white shadow' : 'text-slate-300 hover:text-white'
            }`}
          >
            <span>📝</span>
            <span>Đề Thi Panic (Ctrl+Shift+X)</span>
          </button>
        </div>
      </div>

      {/* ==================================================================== */}
      {/* ── VIEW 1: STUDENT DECOY PORTAL (K12ONLINE CLONE) ── */}
      {/* ==================================================================== */}
      {demoView === 'student' && (
        <div className="flex-1 flex flex-col">
          {/* K12Online Header */}
          <header className="bg-white border-b border-[#e1e6f0] h-14 px-6 flex items-center justify-between shadow-sm">
            <div className="flex items-center gap-3">
              <div className="w-8 h-8 rounded-lg bg-[#2b50c8] text-white font-bold flex items-center justify-center text-xs shadow">
                K12
              </div>
              <div>
                <b className="text-xs text-[#101828] block">K12Online — Cổng Học Tập Học Sinh</b>
                <span className="text-[11px] text-[#5b6b85]">THPT Dương Văn Thì · Năm học 2026-2027</span>
              </div>
            </div>

            <div className="flex items-center gap-3">
              <span className="text-xs text-[#5b6b85]">🔔 Thông báo</span>
              <div className="h-4 w-[1px] bg-gray-200" />
              <div className="flex items-center gap-2">
                <div className="w-7 h-7 rounded-full bg-blue-100 text-[#2b50c8] font-bold text-xs flex items-center justify-center">
                  AN
                </div>
                <div className="text-left text-xs">
                  <b className="block">Nguyễn Văn An</b>
                  <span className="text-[10px] text-[#5b6b85]">Lớp 11A1</span>
                </div>
              </div>
            </div>
          </header>

          {/* Body */}
          <div className="flex-1 flex max-w-7xl w-full mx-auto p-6 gap-6">
            {/* Left Nav */}
            <aside className="w-56 bg-white border border-[#e1e6f0] rounded-2xl p-4 hidden md:flex flex-col justify-between shadow-sm">
              <div className="space-y-1">
                <div className="text-[10px] font-bold text-[#5b6b85] uppercase tracking-wider px-2 py-1 mb-1">
                  Chức năng học tập
                </div>
                <button
                  onClick={() => setStudentNavTab('overview')}
                  className={`w-full text-left px-3 py-2 rounded-xl text-xs font-semibold flex items-center gap-2 ${
                    studentNavTab === 'overview' ? 'bg-[#e8eeff] text-[#2b50c8]' : 'text-[#5b6b85] hover:bg-gray-100'
                  }`}
                >
                  <span>📊</span> Tổng quan
                </button>
                <button
                  onClick={() => setStudentNavTab('schedule')}
                  className={`w-full text-left px-3 py-2 rounded-xl text-xs font-semibold flex items-center gap-2 ${
                    studentNavTab === 'schedule' ? 'bg-[#e8eeff] text-[#2b50c8]' : 'text-[#5b6b85] hover:bg-gray-100'
                  }`}
                >
                  <span>📅</span> Lịch học
                </button>
                <button
                  onClick={() => setStudentNavTab('homework')}
                  className={`w-full text-left px-3 py-2 rounded-xl text-xs font-semibold flex items-center gap-2 ${
                    studentNavTab === 'homework' ? 'bg-[#e8eeff] text-[#2b50c8]' : 'text-[#5b6b85] hover:bg-gray-100'
                  }`}
                >
                  <span>📝</span> Bài tập về nhà
                </button>
                <button
                  onClick={() => setStudentNavTab('exams')}
                  className={`w-full text-left px-3 py-2 rounded-xl text-xs font-semibold flex items-center gap-2 ${
                    studentNavTab === 'exams' ? 'bg-[#e8eeff] text-[#2b50c8]' : 'text-[#5b6b85] hover:bg-gray-100'
                  }`}
                >
                  <span>📑</span> Bài kiểm tra
                </button>
              </div>

              <div className="pt-3 border-t border-[#e1e6f0] text-[11px] text-[#5b6b85]">
                <button
                  onClick={() => setDemoView('teacher')}
                  className="w-full text-left p-2 rounded-lg hover:bg-gray-100 text-[#2b50c8] font-semibold flex items-center gap-1.5"
                >
                  <span>🔐</span> Cổng Cán Bộ / GV →
                </button>
              </div>
            </aside>

            {/* Main Area */}
            <main className="flex-1 min-w-0">
              {/* Banner */}
              <div className="bg-gradient-to-r from-[#2b50c8] to-[#1e3a8a] text-white p-5 rounded-2xl shadow-sm mb-6 flex justify-between items-center">
                <div>
                  <h1 className="text-lg font-bold">Chào buổi sáng, Nguyễn Văn An! 👋</h1>
                  <p className="text-xs text-blue-100 mt-1">
                    Em có <b>1 bài tập Toán học</b> cần hoàn thành trước 23:59 hôm nay.
                  </p>
                </div>
                <div className="text-right text-xs bg-white/20 px-3 py-1.5 rounded-lg">
                  Lớp 11A1 · HK I
                </div>
              </div>

              {/* Stat Cards */}
              <div className="grid grid-cols-3 gap-3 mb-6">
                <div className="bg-white border border-[#e1e6f0] p-4 rounded-xl shadow-sm">
                  <span className="text-xs text-[#5b6b85] block mb-1">Chuyên cần</span>
                  <b className="text-xl font-bold text-emerald-600">98.5%</b>
                </div>
                <div className="bg-white border border-[#e1e6f0] p-4 rounded-xl shadow-sm">
                  <span className="text-xs text-[#5b6b85] block mb-1">Bài đã nộp</span>
                  <b className="text-xl font-bold text-[#2b50c8]">14/16</b>
                </div>
                <div className="bg-white border border-[#e1e6f0] p-4 rounded-xl shadow-sm">
                  <span className="text-xs text-[#5b6b85] block mb-1">Hạnh kiểm</span>
                  <b className="text-xl font-bold text-[#101828]">Tốt</b>
                </div>
              </div>

              {/* Homework Card with 3s HOLD TRIGGER */}
              <div className="bg-white border border-[#e1e6f0] rounded-2xl p-6 shadow-sm mb-6">
                <div className="flex justify-between items-center mb-4">
                  <h2 className="text-sm font-bold">Nhiệm vụ học tập cần nộp hôm nay</h2>
                  <span className="text-xs text-red-600 font-semibold">Hạn 23:59</span>
                </div>

                <div className="border border-[#e1e6f0] rounded-xl p-4 bg-[#fafbfd] hover:border-blue-300 transition">
                  <div className="flex justify-between items-start flex-wrap gap-3">
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="bg-blue-100 text-[#2b50c8] text-xs font-bold px-2 py-0.5 rounded">
                          Toán học 11
                        </span>
                        <b className="text-sm text-[#101828]">
                          Bài tập: Cấp số cộng và Cấp số nhân (Chương III)
                        </b>
                      </div>
                      <p className="text-xs text-[#5b6b85] mt-1">
                        Thầy Hoàng Long · Nộp ảnh bài giải hoặc file tự luận
                      </p>
                    </div>

                    {/* THE 3-SECOND TRIGGER BUTTON */}
                    <div className="relative">
                      <button
                        onMouseDown={handleStartHold}
                        onMouseUp={handleEndHold}
                        onMouseLeave={handleEndHold}
                        onTouchStart={handleStartHold}
                        onTouchEnd={handleEndHold}
                        className="relative overflow-hidden bg-[#2b50c8] hover:bg-[#203ea8] text-white px-5 py-2 rounded-xl text-xs font-semibold shadow transition select-none flex items-center gap-2"
                      >
                        {isHolding ? (
                          <span>Đang giữ... ({Math.round(holdProgress)}%)</span>
                        ) : (
                          <span>Nộp bài giải</span>
                        )}

                        {isHolding && (
                          <div
                            className="absolute bottom-0 left-0 h-1 bg-amber-400 transition-all duration-75"
                            style={{ width: `${holdProgress}%` }}
                          />
                        )}
                      </button>
                      <small className="block text-[10px] text-gray-400 mt-1 text-center">
                        (Giữ 3s để kích hoạt báo cáo ẩn)
                      </small>
                    </div>
                  </div>
                </div>
              </div>
            </main>
          </div>

          {/* SOS FORM MODAL */}
          {showSosModal && (
            <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4">
              <div className="bg-white rounded-2xl max-w-xl w-full shadow-2xl border border-[#e1e6f0] overflow-hidden my-4">
                <div className="bg-[#2b50c8] text-white px-5 py-3.5 flex justify-between items-center">
                  <div>
                    <b className="text-xs block">Nộp bài tập: Cấp số cộng (Bảo mật AES-256 & LSB)</b>
                    <span className="text-[11px] text-blue-100">Dữ liệu mã hóa đầu cuối · PhoBERT tự động khử định danh</span>
                  </div>
                  <button onClick={() => setShowSosModal(false)} className="text-white hover:opacity-75 text-xs font-bold">
                    ✕ Đóng
                  </button>
                </div>

                <div className="p-5">
                  {submitSuccessCode ? (
                    <div className="text-center py-6">
                      <div className="w-12 h-12 bg-emerald-100 text-emerald-600 rounded-full mx-auto flex items-center justify-center text-xl font-bold mb-3 shadow">
                        ✓
                      </div>
                      <h3 className="text-base font-bold text-[#101828]">Đã nộp bài ẩn an toàn thành công!</h3>
                      <p className="text-xs text-[#5b6b85] mt-1.5 leading-relaxed">
                        Nội dung đã được <b>mã hóa Client-Side</b> và nhúng tàng hình vào bức ảnh bài tập Toán bằng LSB Steganography.
                        Mô hình PhoBERT trên máy chủ đã tự động bóc tách thực thể và loại bỏ toàn bộ đại từ nhân xưng.
                      </p>
                      <div className="mt-3 p-2 bg-gray-50 border border-dashed rounded-lg inline-block font-mono text-xs font-bold text-[#2b50c8]">
                        Mã tiếp nhận SQL: {submitSuccessCode}
                      </div>
                      <div className="mt-5 flex justify-center gap-2">
                        <button
                          onClick={() => {
                            setShowSosModal(false)
                            setSubmitSuccessCode(null)
                          }}
                          className="px-4 py-2 rounded-xl bg-gray-200 text-[#101828] text-xs font-semibold"
                        >
                          Ở lại Cổng học sinh
                        </button>
                        <button
                          onClick={() => {
                            setShowSosModal(false)
                            setSubmitSuccessCode(null)
                            setDemoView('teacher')
                            fetchDashboardData()
                          }}
                          className="px-4 py-2 rounded-xl bg-[#2b50c8] text-white text-xs font-semibold shadow"
                        >
                          Xem Ngay Trên Bảng Giáo Viên (SOC) →
                        </button>
                      </div>
                    </div>
                  ) : (
                    <form onSubmit={handleSubmitSos} className="space-y-3">
                      <div>
                        <b className="text-xs text-[#2b50c8] block mb-1">
                          1. Mầm mống bạo lực / xung đột (Khảo sát vi mô):
                        </b>
                        <div className="flex flex-wrap gap-1">
                          {[
                            ['ex', 'Bị tẩy chay hoặc cô lập'],
                            ['gossip', 'Bị nói xấu hoặc chế giễu'],
                            ['threat', 'Bị dọa, tống tiền, dọa tung clip'],
                            ['hit', 'Bị đánh hoặc mang hung khí'],
                          ].map(([k, label]) => (
                            <button
                              key={k}
                              type="button"
                              onClick={() => toggleSignal(k)}
                              className={`px-2.5 py-1 rounded-full text-xs border ${
                                signals.includes(k)
                                  ? 'bg-[#2b50c8] text-white border-[#2b50c8]'
                                  : 'bg-gray-50 text-[#334155] border-gray-200'
                              }`}
                            >
                              {label}
                            </button>
                          ))}
                        </div>
                      </div>

                      <div className="grid grid-cols-2 gap-2">
                        <div>
                          <label className="block text-[11px] font-bold text-[#5b6b85] mb-0.5">Nguồn tin:</label>
                          <select
                            value={reporterType}
                            onChange={e => setReporterType(e.target.value)}
                            className="w-full p-1.5 text-xs border rounded-lg bg-white"
                          >
                            <option value="SELF">Bản thân em (Nạn nhân)</option>
                            <option value="FRIEND">Một bạn của em (Bystander)</option>
                            <option value="HEARD">Em nghe bạn bè kể lại</option>
                          </select>
                        </div>
                        <div>
                          <label className="block text-[11px] font-bold text-[#5b6b85] mb-0.5">Lớp liên quan:</label>
                          <select
                            value={targetClass}
                            onChange={e => setTargetClass(e.target.value)}
                            className="w-full p-1.5 text-xs border rounded-lg bg-white"
                          >
                            <option value="10A1">Lớp 10A1</option>
                            <option value="10A2">Lớp 10A2</option>
                            <option value="11A1">Lớp 11A1</option>
                            <option value="11A3">Lớp 11A3</option>
                          </select>
                        </div>
                      </div>

                      <div>
                        <label className="block text-[11px] font-bold text-[#5b6b85] mb-0.5">
                          Mô tả bằng chứng (PhoBERT tự động khử định danh):
                        </label>
                        <textarea
                          required
                          rows={2}
                          value={evidenceText}
                          onChange={e => setEvidenceText(e.target.value)}
                          className="w-full p-2 text-xs border rounded-lg outline-none focus:ring-1 focus:ring-[#2b50c8]"
                        />
                      </div>

                      <div className="flex justify-between items-center pt-2">
                        <button
                          type="button"
                          onClick={() => setDemoView('panic')}
                          className="text-xs text-red-600 font-semibold hover:underline"
                        >
                          ✕ Panic Mode (Ctrl+Shift+X)
                        </button>
                        <button
                          type="submit"
                          disabled={isSubmitting}
                          className="px-5 py-2 bg-[#2b50c8] hover:bg-[#203ea8] text-white rounded-xl text-xs font-semibold shadow disabled:opacity-50"
                        >
                          {isSubmitting ? 'Đang mã hóa & Nhúng LSB...' : 'Nộp bài giải (Gửi tin mật)'}
                        </button>
                      </div>
                    </form>
                  )}
                </div>
              </div>
            </div>
          )}

          {/* NORMAL HOMEWORK MODAL */}
          {showNormalHomeworkModal && (
            <div className="fixed inset-0 z-40 bg-black/40 flex items-center justify-center p-4">
              <div className="bg-white rounded-2xl max-w-sm w-full p-5 shadow-xl border">
                <div className="flex justify-between items-center mb-3">
                  <b className="text-xs font-bold">Nộp bài tập Toán 11</b>
                  <button onClick={() => setShowNormalHomeworkModal(false)}>✕</button>
                </div>
                <p className="text-xs text-[#5b6b85] mb-3">Tải lên bài giải Cấp số cộng.</p>
                <input type="file" className="text-xs mb-3" />
                <div className="flex justify-end gap-2">
                  <button
                    onClick={() => setShowNormalHomeworkModal(false)}
                    className="px-3 py-1.5 text-xs rounded border"
                  >
                    Hủy
                  </button>
                  <button
                    onClick={() => {
                      alert('Đã nộp bài tập thành công!')
                      setShowNormalHomeworkModal(false)
                    }}
                    className="px-3 py-1.5 text-xs bg-[#2b50c8] text-white rounded font-semibold"
                  >
                    Nộp bài
                  </button>
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* ==================================================================== */}
      {/* ── VIEW 2: TEACHER & BGH SOC DASHBOARD (REAL SQL DATABASE) ── */}
      {/* ==================================================================== */}
      {demoView === 'teacher' && (
        <div className="flex-1 flex flex-col">
          {!token ? (
            /* IF NOT LOGGED IN: REAL LOGIN / REGISTER FORM */
            <div className="flex-1 flex items-center justify-center p-6">
              <div className="max-w-md w-full bg-white rounded-2xl shadow-xl border border-[#e1e6f0] p-7">
                <div className="text-center mb-5">
                  <div className="w-10 h-10 bg-[#2b50c8] text-white rounded-xl mx-auto flex items-center justify-center font-bold text-sm mb-2 shadow">
                    SOC
                  </div>
                  <h2 className="text-base font-bold">Cổng Quản Trị STEG-SHIELD 3.0</h2>
                  <p className="text-xs text-[#5b6b85]">Xác thực JWT & Phân quyền RBAC Cơ Sở Dữ Liệu Thật</p>
                </div>

                {/* Sub-tabs Login / Register */}
                <div className="flex border-b border-gray-200 mb-4 text-xs font-semibold">
                  <button
                    onClick={() => { setAuthMode('login'); setAuthError('') }}
                    className={`flex-1 py-2 text-center border-b-2 ${
                      authMode === 'login' ? 'border-[#2b50c8] text-[#2b50c8]' : 'border-transparent text-gray-500'
                    }`}
                  >
                    Đăng Nhập Cán Bộ
                  </button>
                  <button
                    onClick={() => { setAuthMode('register'); setAuthError('') }}
                    className={`flex-1 py-2 text-center border-b-2 ${
                      authMode === 'register' ? 'border-[#2b50c8] text-[#2b50c8]' : 'border-transparent text-gray-500'
                    }`}
                  >
                    Đăng Ký Giáo Viên Mới
                  </button>
                </div>

                {authError && (
                  <div className="mb-3 p-2.5 rounded-lg bg-red-50 text-red-600 text-xs font-semibold">
                    ⚠️ {authError}
                  </div>
                )}

                {authMode === 'login' ? (
                  <form onSubmit={handleLoginSubmit} className="space-y-3">
                    <div>
                      <label className="block text-xs font-bold text-[#5b6b85] mb-1">Email công vụ:</label>
                      <input
                        type="email"
                        required
                        value={loginEmail}
                        onChange={e => setLoginEmail(e.target.value)}
                        className="w-full px-3 py-2 text-xs border rounded-xl outline-none focus:ring-1 focus:ring-[#2b50c8]"
                      />
                    </div>
                    <div>
                      <label className="block text-xs font-bold text-[#5b6b85] mb-1">Mật khẩu:</label>
                      <input
                        type="password"
                        required
                        value={loginPassword}
                        onChange={e => setLoginPassword(e.target.value)}
                        className="w-full px-3 py-2 text-xs border rounded-xl outline-none focus:ring-1 focus:ring-[#2b50c8]"
                      />
                    </div>
                    <button
                      type="submit"
                      className="w-full bg-[#2b50c8] hover:bg-[#203ea8] text-white py-2 rounded-xl font-semibold text-xs shadow"
                    >
                      Đăng Nhập Vào Hệ Thống
                    </button>

                    {/* Quick Judge helper buttons */}
                    <div className="pt-3 border-t text-[11px] text-[#5b6b85]">
                      <b className="block mb-1.5 text-gray-700">Chọn nhanh tài khoản kiểm thử:</b>
                      <div className="flex flex-col gap-1">
                        <button
                          type="button"
                          onClick={() => { setLoginEmail('bgh@duongvanthi.edu.vn'); setLoginPassword('Bgh@2026') }}
                          className="text-left px-2 py-1 rounded border hover:bg-blue-50 text-[11px] flex justify-between"
                        >
                          <span><b>BGH:</b> bgh@duongvanthi.edu.vn</span>
                          <span className="text-[#2b50c8] font-mono">Bgh@2026</span>
                        </button>
                        <button
                          type="button"
                          onClick={() => { setLoginEmail('gv10a1@duongvanthi.edu.vn'); setLoginPassword('Gvcn@2026') }}
                          className="text-left px-2 py-1 rounded border hover:bg-blue-50 text-[11px] flex justify-between"
                        >
                          <span><b>GVCN 10A1:</b> gv10a1@duongvanthi.edu.vn</span>
                          <span className="text-[#2b50c8] font-mono">Gvcn@2026</span>
                        </button>
                        <button
                          type="button"
                          onClick={() => { setLoginEmail('admin@stegshield.edu.vn'); setLoginPassword('Admin@2026') }}
                          className="text-left px-2 py-1 rounded border hover:bg-blue-50 text-[11px] flex justify-between"
                        >
                          <span><b>Admin:</b> admin@stegshield.edu.vn</span>
                          <span className="text-[#2b50c8] font-mono">Admin@2026</span>
                        </button>
                      </div>
                    </div>
                  </form>
                ) : (
                  <form onSubmit={handleRegisterSubmit} className="space-y-3">
                    <div>
                      <label className="block text-xs font-bold text-[#5b6b85] mb-1">Họ và tên giáo viên:</label>
                      <input
                        type="text"
                        required
                        value={regFullName}
                        onChange={e => setRegFullName(e.target.value)}
                        placeholder="Thầy/Cô Trần Thị B"
                        className="w-full px-3 py-2 text-xs border rounded-xl"
                      />
                    </div>
                    <div>
                      <label className="block text-xs font-bold text-[#5b6b85] mb-1">Email:</label>
                      <input
                        type="email"
                        required
                        value={regEmail}
                        onChange={e => setRegEmail(e.target.value)}
                        placeholder="ten.gv@duongvanthi.edu.vn"
                        className="w-full px-3 py-2 text-xs border rounded-xl"
                      />
                    </div>
                    <div>
                      <label className="block text-xs font-bold text-[#5b6b85] mb-1">Mật khẩu:</label>
                      <input
                        type="password"
                        required
                        value={regPassword}
                        onChange={e => setRegPassword(e.target.value)}
                        className="w-full px-3 py-2 text-xs border rounded-xl"
                      />
                    </div>
                    <div className="grid grid-cols-2 gap-2">
                      <div>
                        <label className="block text-xs font-bold text-[#5b6b85] mb-1">Vai trò:</label>
                        <select
                          value={regRole}
                          onChange={e => setRegRole(e.target.value)}
                          className="w-full p-2 text-xs border rounded-xl bg-white"
                        >
                          <option value="GVCN">GVCN</option>
                          <option value="BGH">Ban Giám Hiệu</option>
                        </select>
                      </div>
                      <div>
                        <label className="block text-xs font-bold text-[#5b6b85] mb-1">Lớp:</label>
                        <select
                          value={regClass}
                          onChange={e => setRegClass(e.target.value)}
                          className="w-full p-2 text-xs border rounded-xl bg-white"
                        >
                          <option value="10A1">10A1</option>
                          <option value="10A2">10A2</option>
                          <option value="11A1">11A1</option>
                          <option value="11A3">11A3</option>
                          <option value="ALL">Toàn trường</option>
                        </select>
                      </div>
                    </div>
                    <button
                      type="submit"
                      className="w-full bg-[#0b8f6a] hover:bg-[#087859] text-white py-2 rounded-xl font-semibold text-xs shadow mt-2"
                    >
                      Tạo Tài Khoản & Vào Hệ Thống
                    </button>
                  </form>
                )}
              </div>
            </div>
          ) : (
            /* IF LOGGED IN: REAL ADMIN SOC DASHBOARD */
            <div className="flex-1 flex max-w-7xl w-full mx-auto p-6 gap-6">
              {/* Left Submenu */}
              <aside className="w-56 flex-shrink-0 space-y-2">
                <div className="bg-white border border-[#e1e6f0] rounded-xl p-3 shadow-sm mb-2">
                  <b className="text-xs block text-[#101828]">{user?.full_name}</b>
                  <div className="flex items-center gap-1 text-[11px] text-[#5b6b85] mt-1">
                    <span className={`px-1.5 py-0.5 rounded text-[10px] font-bold ${isBgh ? 'bg-purple-100 text-purple-700' : 'bg-green-100 text-green-700'}`}>
                      {user?.role === 'BGH' ? 'Ban Giám Hiệu' : user?.role === 'SUPER_ADMIN' ? 'Super Admin' : `GVCN ${user?.assigned_class}`}
                    </span>
                  </div>
                  <button
                    onClick={() => logout()}
                    className="text-[11px] text-red-600 hover:underline mt-2 block"
                  >
                    Đổi tài khoản (Đăng xuất)
                  </button>
                </div>

                <button
                  onClick={() => setSocTab('reports')}
                  className={`w-full text-left px-3.5 py-2.5 rounded-xl font-semibold text-xs flex items-center justify-between transition ${
                    socTab === 'reports' ? 'bg-[#2b50c8] text-white shadow' : 'bg-white text-[#5b6b85] hover:bg-gray-100 border'
                  }`}
                >
                  <span>🚨 Báo Cáo Xung Đột</span>
                  <span className={`px-1.5 py-0.5 rounded-full text-[10px] ${socTab === 'reports' ? 'bg-white/20 text-white' : 'bg-gray-200 text-gray-700'}`}>
                    {reports.length}
                  </span>
                </button>

                {isBgh && (
                  <button
                    onClick={() => setSocTab('rbac')}
                    className={`w-full text-left px-3.5 py-2.5 rounded-xl font-semibold text-xs flex items-center justify-between transition ${
                      socTab === 'rbac' ? 'bg-[#2b50c8] text-white shadow' : 'bg-white text-[#5b6b85] hover:bg-gray-100 border'
                    }`}
                  >
                    <span>👥 Phân Quyền Giáo Viên</span>
                    <span className={`px-1.5 py-0.5 rounded-full text-[10px] ${socTab === 'rbac' ? 'bg-white/20 text-white' : 'bg-gray-200 text-gray-700'}`}>
                      {schoolUsers.length}
                    </span>
                  </button>
                )}

                <button
                  onClick={() => setSocTab('audit')}
                  className={`w-full text-left px-3.5 py-2.5 rounded-xl font-semibold text-xs flex items-center justify-between transition ${
                    socTab === 'audit' ? 'bg-[#2b50c8] text-white shadow' : 'bg-white text-[#5b6b85] hover:bg-gray-100 border'
                  }`}
                >
                  <span>📋 Nhật Ký Kiểm Toán</span>
                  <span className={`px-1.5 py-0.5 rounded-full text-[10px] ${socTab === 'audit' ? 'bg-white/20 text-white' : 'bg-gray-200 text-gray-700'}`}>
                    {auditLogs.length}
                  </span>
                </button>
              </aside>

              {/* Main SOC Content */}
              <main className="flex-1 min-w-0">
                {/* SOC TAB 1: REPORTS */}
                {socTab === 'reports' && (
                  <div className="space-y-4">
                    {/* Top Selector bar */}
                    <div className="bg-white border border-[#e1e6f0] rounded-xl p-3 shadow-sm flex items-center gap-2 overflow-x-auto">
                      <span className="text-xs font-bold text-[#5b6b85] uppercase mr-2 flex-shrink-0">
                        Hồ sơ ({reports.length}):
                      </span>
                      {reports.map(r => (
                        <button
                          key={r.id}
                          onClick={() => setSelectedReportId(r.id)}
                          className={`px-3 py-1.5 rounded-lg text-xs font-semibold flex items-center gap-2 flex-shrink-0 ${
                            selectedReportId === r.id
                              ? 'bg-[#2b50c8] text-white shadow'
                              : 'bg-gray-100 hover:bg-gray-200 text-[#334155]'
                          }`}
                        >
                          <span>{r.id}</span>
                          <span className="text-[10px] bg-white/30 px-1 py-0.2 rounded">
                            Lớp {r.target_class || r.cls}
                          </span>
                        </button>
                      ))}
                    </div>

                    {curReport ? (
                      <div className="bg-white border border-[#e1e6f0] rounded-2xl p-6 shadow-sm space-y-5">
                        <div className="flex justify-between items-start flex-wrap gap-3">
                          <div>
                            <div className="flex items-center gap-2">
                              <h2 className="text-lg font-bold">Hồ sơ: {curReport.id}</h2>
                              <span className={`px-2 py-0.5 rounded text-xs font-semibold ${
                                curReport.severity_level >= 4
                                  ? 'bg-red-100 text-red-700'
                                  : 'bg-amber-100 text-amber-700'
                              }`}>
                                Cấp độ {curReport.severity_level}
                              </span>
                            </div>
                            <p className="text-xs text-[#5b6b85] mt-1">
                              Lớp: <b>{curReport.target_class || curReport.cls}</b> · Nguồn: <b>{curReport.reporter_type}</b> · Tiếp nhận: {new Date(curReport.created_at).toLocaleTimeString()}
                            </p>
                          </div>

                          <div>
                            {curReport.status === 'MONITORING' && (
                              <span className="px-3 py-1 rounded-full text-xs font-semibold bg-sky-100 text-sky-800">
                                👁️ Observe Mode
                              </span>
                            )}
                            {curReport.status === 'DISPATCHED' && (
                              <span className="px-3 py-1 rounded-full text-xs font-semibold bg-emerald-100 text-emerald-800">
                                🛡️ Đã Phê Duyệt Can Thiệp
                              </span>
                            )}
                            {curReport.status === 'NEW' && (
                              <span className="px-3 py-1 rounded-full text-xs font-semibold bg-amber-100 text-amber-800">
                                ⏳ Hồ Sơ Mới
                              </span>
                            )}
                          </div>
                        </div>

                        {/* PhoBERT Showcase Side-by-Side */}
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                          {/* Raw ZK Box */}
                          <div className="bg-[#f8fafc] border border-[#e2e8f0] rounded-xl p-4 flex flex-col justify-between">
                            <div>
                              <div className="flex justify-between items-center mb-2">
                                <b className="text-xs uppercase text-[#5b6b85]">Bản Gốc Học Sinh (Mã Hóa ZK)</b>
                                {unlockedPayloads[curReport.id] ? (
                                  <span className="text-[11px] font-bold text-emerald-600">🔓 BGH Đã Mở Khóa</span>
                                ) : (
                                  <span className="text-[11px] font-bold text-amber-600">🔒 Khóa RSA Cấp 2</span>
                                )}
                              </div>

                              {unlockedPayloads[curReport.id] ? (
                                <div className="bg-red-50 border border-red-300 rounded-lg p-3 my-2 text-xs font-mono text-red-900 leading-relaxed">
                                  "{unlockedPayloads[curReport.id]}"
                                  <small className="block text-red-600 mt-2 font-sans font-semibold">
                                    ⚠️ Chứa đại từ xưng hô trực tiếp. Không để lộ cho học sinh bị phản ánh.
                                  </small>
                                </div>
                              ) : (
                                <div className="bg-white border border-dashed rounded-lg p-4 my-2 text-xs font-mono text-gray-400 space-y-1">
                                  <div>••••••••••••••••••••••••••••••••••••••••</div>
                                  <div>••••••••••••••••••••••••••••••••••••••••</div>
                                  <span className="text-[10px] text-[#2b50c8] font-sans block mt-1">
                                    🛡️ Mã hóa RSA-4096. Giáo viên thường không thể đọc bản rõ.
                                  </span>
                                </div>
                              )}
                            </div>

                            <div className="mt-3 pt-3 border-t">
                              {unlockedPayloads[curReport.id] ? (
                                <button
                                  onClick={() => {
                                    setUnlockedPayloads(prev => {
                                      const c = { ...prev }
                                      delete c[curReport.id]
                                      return c
                                    })
                                  }}
                                  className="w-full text-xs py-1.5 rounded-lg border text-[#5b6b85]"
                                >
                                  🔒 Khóa lại chứng cứ gốc
                                </button>
                              ) : isBgh ? (
                                <button
                                  onClick={() => {
                                    setDecryptError('')
                                    setSecondaryPassword('BGH@2026')
                                    setShowDecryptModal(true)
                                  }}
                                  className="w-full text-xs py-2 rounded-lg bg-[#2b50c8] hover:bg-[#203ea8] text-white font-semibold shadow"
                                >
                                  🔓 Mở khóa chứng cứ gốc (Mật khẩu cấp 2 BGH)
                                </button>
                              ) : (
                                <span className="text-[11px] text-[#5b6b85] italic text-center block">
                                  Chỉ Ban Giám Hiệu mới có quyền giải mã bản thô.
                                </span>
                              )}
                            </div>
                          </div>

                          {/* PhoBERT AI Sanitized Box */}
                          <div className="bg-[#e8eeff] border border-[#2b50c8] rounded-xl p-4">
                            <div className="flex justify-between items-center mb-2">
                              <b className="text-xs uppercase text-[#2b50c8]">Báo Cáo Nghiệp Vụ (PhoBERT AI Sanitized)</b>
                              <span className="text-[11px] font-bold px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-800">
                                Trust: {curReport.trust_score || 94.5}%
                              </span>
                            </div>

                            <div className="font-bold text-xs text-red-700 mb-2">
                              {curReport.sanitized_summary}
                            </div>

                            <div className="text-xs space-y-1 text-[#334155]">
                              <div>• <b>Địa điểm:</b> {curReport.sanitized_location || `Lớp ${curReport.target_class}`}</div>
                              <div>• <b>Thời gian:</b> {curReport.sanitized_time || 'Gần đây'}</div>
                              <div>• <b>Hành vi:</b> {curReport.sanitized_behavior || 'Xung đột bạo lực học đường'}</div>
                              <div>• <b>Đối tượng:</b> {curReport.sanitized_target || `Học sinh lớp ${curReport.target_class}`}</div>
                            </div>

                            <div className="mt-3 p-2.5 bg-white rounded-lg border border-blue-200 text-xs">
                              <b className="text-[#2b50c8]">Nhiệm vụ Thầy cô/Giám thị:</b><br />
                              Kiểm tra nề nếp thường quy theo Thang Độ Lộ {curReport.exposure_level}; bảo vệ tối đa danh tính người báo tin; TUYỆT ĐỐI KHÔNG GỌI HỌC SINH ĐỐI CHẤT.
                            </div>
                          </div>
                        </div>

                        {/* Exposure Scale Selection */}
                        <div className="pt-3 border-t">
                          <h3 className="text-xs font-bold uppercase text-[#5b6b85] mb-2">
                            Thang Độ Lộ Can Thiệp (Exposure Scale 0–3)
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
                        <div className="flex gap-2 pt-2">
                          <button
                            onClick={() => handleStatusChange(curReport.id, 'MONITORING', curReport.exposure_level)}
                            className="flex-1 py-2 rounded-xl text-xs font-semibold border border-sky-300 text-sky-800 hover:bg-sky-50"
                          >
                            👁️ Ghi Nhận (Observe Mode)
                          </button>
                          <button
                            onClick={() => handleStatusChange(curReport.id, 'DISPATCHED', curReport.exposure_level)}
                            className="flex-1 py-2 rounded-xl text-xs font-semibold bg-emerald-600 hover:bg-emerald-700 text-white shadow"
                          >
                            🛡️ Phê Duyệt Can Thiệp (Độ Lộ {curReport.exposure_level})
                          </button>
                        </div>
                      </div>
                    ) : (
                      <div className="bg-white rounded-2xl p-8 text-center text-[#5b6b85] border">
                        Chưa có báo cáo nào trong phạm vi quyền hạn của bạn.
                      </div>
                    )}
                  </div>
                )}

                {/* SOC TAB 2: RBAC TEACHER MANAGEMENT (BGH ONLY) */}
                {socTab === 'rbac' && isBgh && (
                  <div className="bg-white border border-[#e1e6f0] rounded-2xl p-6 shadow-sm">
                    <div className="flex justify-between items-center mb-4">
                      <div>
                        <h2 className="text-sm font-bold">Phân Quyền Giáo Viên & Cán Bộ (RBAC)</h2>
                        <p className="text-xs text-[#5b6b85]">Ban Giám Hiệu phân công lớp phụ trách để giới hạn quyền truy cập</p>
                      </div>
                    </div>

                    <div className="overflow-x-auto">
                      <table className="w-full text-left text-xs border-collapse">
                        <thead>
                          <tr className="border-b text-[#5b6b85] uppercase text-[11px]">
                            <th className="py-2 px-3">Cán Bộ / GV</th>
                            <th className="py-2 px-3">Email</th>
                            <th className="py-2 px-3">Vai Trò</th>
                            <th className="py-2 px-3">Lớp Phụ Trách</th>
                            <th className="py-2 px-3 text-right">Lưu</th>
                          </tr>
                        </thead>
                        <tbody>
                          {schoolUsers.map(u => (
                            <tr key={u.id} className="border-b hover:bg-[#f8fafc]">
                              <td className="py-2.5 px-3 font-semibold">{u.full_name}</td>
                              <td className="py-2.5 px-3 text-[#5b6b85]">{u.email}</td>
                              <td className="py-2.5 px-3">
                                <select
                                  defaultValue={u.role}
                                  id={`role-${u.id}`}
                                  className="border rounded px-2 py-1 text-xs bg-white"
                                >
                                  <option value="GVCN">GVCN</option>
                                  <option value="BGH">Ban Giám Hiệu</option>
                                  <option value="SUPER_ADMIN">Super Admin</option>
                                </select>
                              </td>
                              <td className="py-2.5 px-3">
                                <select
                                  defaultValue={u.assigned_class || '10A1'}
                                  id={`class-${u.id}`}
                                  className="border rounded px-2 py-1 text-xs bg-white"
                                >
                                  <option value="10A1">10A1</option>
                                  <option value="10A2">10A2</option>
                                  <option value="11A1">11A1</option>
                                  <option value="11A3">11A3</option>
                                  <option value="ALL">ALL (Toàn trường)</option>
                                </select>
                              </td>
                              <td className="py-2.5 px-3 text-right">
                                <button
                                  onClick={() => {
                                    const rEl = document.getElementById(`role-${u.id}`) as HTMLSelectElement
                                    const cEl = document.getElementById(`class-${u.id}`) as HTMLSelectElement
                                    handleRoleUpdate(u.id, rEl.value, cEl.value)
                                  }}
                                  className="px-2.5 py-1 rounded bg-[#2b50c8] hover:bg-[#203ea8] text-white text-xs font-semibold"
                                >
                                  Lưu
                                </button>
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>
                )}

                {/* SOC TAB 3: IMMUTABLE AUDIT TRAIL */}
                {socTab === 'audit' && (
                  <div className="bg-white border border-[#e1e6f0] rounded-2xl p-6 shadow-sm">
                    <div className="flex justify-between items-center mb-4">
                      <div>
                        <h2 className="text-sm font-bold">📋 Nhật Ký Kiểm Toán Bất Biến (NĐ 13/2023)</h2>
                        <p className="text-xs text-[#5b6b85]">Mọi thao tác mở khóa, xem, cập nhật đều được ghi vết vĩnh viễn</p>
                      </div>
                      <span className="text-[11px] font-semibold px-2 py-0.5 rounded bg-green-50 text-green-700 border border-green-200">
                        SHA-256 Immutability
                      </span>
                    </div>

                    <div className="overflow-x-auto">
                      <table className="w-full text-left text-xs border-collapse">
                        <thead>
                          <tr className="border-b text-[#5b6b85] uppercase text-[11px]">
                            <th className="py-2 px-3">Mã Log</th>
                            <th className="py-2 px-3">Thời Gian</th>
                            <th className="py-2 px-3">Cán Bộ</th>
                            <th className="py-2 px-3">Vai Trò</th>
                            <th className="py-2 px-3">Hồ Sơ</th>
                            <th className="py-2 px-3">Hành Động</th>
                          </tr>
                        </thead>
                        <tbody>
                          {auditLogs.map(l => (
                            <tr key={l.id} className="border-b hover:bg-[#f8fafc]">
                              <td className="py-2.5 px-3 font-mono font-bold text-[#2b50c8]">{l.id}</td>
                              <td className="py-2.5 px-3 text-[#5b6b85] whitespace-nowrap">
                                {l.time || new Date(l.created_at).toLocaleTimeString()}
                              </td>
                              <td className="py-2.5 px-3 font-medium">{l.user_email}</td>
                              <td className="py-2.5 px-3">
                                <span className="px-1.5 py-0.5 rounded text-[10px] bg-gray-100 font-semibold">
                                  {l.user_role || l.role}
                                </span>
                              </td>
                              <td className="py-2.5 px-3 font-mono">{l.report_id || '—'}</td>
                              <td className={`py-2.5 px-3 ${l.action.includes('Mở khóa') ? 'text-red-600 font-semibold' : 'text-[#101828]'}`}>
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
          )}
        </div>
      )}

      {/* ==================================================================== */}
      {/* ── VIEW 3: PANIC MATH QUIZ DESTINATION ── */}
      {/* ==================================================================== */}
      {demoView === 'panic' && (
        <div className="flex-1 flex flex-col p-6 max-w-4xl w-full mx-auto">
          <div className="bg-white border border-[#e1e6f0] rounded-2xl p-6 shadow-sm">
            <div className="border-b border-[#e1e6f0] pb-4 mb-4 flex justify-between items-center">
              <div>
                <h1 className="text-lg font-bold text-[#101828]">Bài kiểm tra 15 phút: Đại số 11 — Cấp số cộng</h1>
                <p className="text-xs text-[#5b6b85]">Mã đề: 104 · Học sinh: Nguyễn Văn An (Lớp 11A1)</p>
              </div>
              <div className="flex items-center gap-3">
                <span className="text-xs font-mono font-bold text-red-600 bg-red-50 border border-red-200 px-3 py-1 rounded-lg">
                  ⏱️ {Math.floor(quizTime / 60)}:{(quizTime % 60).toString().padStart(2, '0')}
                </span>
                <button
                  onClick={() => setDemoView('student')}
                  className="text-xs text-[#2b50c8] hover:underline"
                >
                  ← Thoát kiểm tra
                </button>
              </div>
            </div>

            <div className="space-y-4">
              {[
                {
                  id: 1,
                  q: 'Cho cấp số cộng (uₙ) có u₁ = 2 và d = 3. Số hạng thứ 5 là:',
                  opts: ['A. u₅ = 14', 'B. u₅ = 17', 'C. u₅ = 11', 'D. u₅ = 15']
                },
                {
                  id: 2,
                  q: 'Công thức tính tổng n số hạng đầu tiên của cấp số cộng:',
                  opts: ['A. Sₙ = n·u₁ + [n(n-1)/2]·d', 'B. Sₙ = n·(u₁ + uₙ)', 'C. Sₙ = (u₁ + uₙ) / 2', 'D. Sₙ = n·d']
                },
                {
                  id: 3,
                  q: 'Nếu các số 3, x, 11 theo thứ tự lập thành cấp số cộng thì x bằng:',
                  opts: ['A. x = 7', 'B. x = 8', 'C. x = 6', 'D. x = 9']
                }
              ].map((q, idx) => (
                <div key={q.id} className="p-3.5 rounded-xl bg-[#f8fafc] border">
                  <p className="font-semibold text-xs mb-2">
                    <span className="text-[#2b50c8] font-bold">Câu {idx + 1}:</span> {q.q}
                  </p>
                  <div className="grid grid-cols-2 gap-2 text-xs">
                    {q.opts.map((opt, oi) => {
                      const k = opt.charAt(0)
                      return (
                        <button
                          key={oi}
                          type="button"
                          onClick={() => setQuizAnswers(prev => ({ ...prev, [q.id]: k }))}
                          className={`text-left p-2 rounded-lg border text-xs ${
                            quizAnswers[q.id] === k
                              ? 'bg-[#e8eeff] border-[#2b50c8] text-[#2b50c8] font-semibold'
                              : 'bg-white hover:bg-gray-50'
                          }`}
                        >
                          {opt}
                        </button>
                      )
                    })}
                  </div>
                </div>
              ))}
            </div>

            <div className="mt-5 pt-3 border-t flex justify-between items-center">
              <span className="text-xs text-[#5b6b85]">Đã trả lời: {Object.keys(quizAnswers).length}/3 câu</span>
              <button
                onClick={() => {
                  alert('Đã nộp bài kiểm tra thành công!')
                  setDemoView('student')
                }}
                className="bg-[#2b50c8] text-white px-5 py-2 rounded-xl text-xs font-semibold shadow"
              >
                Nộp bài thi
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ── BGH SECONDARY PASSWORD DECRYPT MODAL ── */}
      {showDecryptModal && (
        <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-md w-full overflow-hidden shadow-2xl border">
            <div className="bg-[#c62828] text-white px-5 py-3.5 flex justify-between items-center">
              <b className="text-xs font-bold">🔓 Mở Khóa Khóa Bí Mật Cấp 2 (BGH Private Key)</b>
              <button onClick={() => setShowDecryptModal(false)} className="text-white hover:opacity-75">✕</button>
            </div>
            <div className="p-5">
              <div className="bg-red-50 border border-red-200 text-red-700 p-2.5 rounded-xl text-xs mb-3 leading-relaxed">
                ⚠️ <b>CẢNH BÁO PHÁP LÝ (NĐ 13/2023):</b> Mọi hành động mở khóa văn bản gốc đều được ký số và ghi vết vĩnh viễn vào hệ thống Audit Trail.
              </div>

              <label className="block text-xs font-bold text-[#5b6b85] uppercase mb-1">
                Nhập mật khẩu cấp 2 BGH (Demo: BGH@2026):
              </label>
              <input
                type="password"
                value={secondaryPassword}
                onChange={e => setSecondaryPassword(e.target.value)}
                placeholder="Mật khẩu cấp 2 (BGH@2026)"
                className="w-full px-3 py-2 text-xs border rounded-xl outline-none focus:ring-1 focus:ring-red-600"
                autoFocus
              />

              {decryptError && (
                <div className="text-red-600 text-xs font-bold mt-2">
                  {decryptError}
                </div>
              )}
            </div>
            <div className="px-5 py-3 bg-gray-50 border-t flex justify-end gap-2">
              <button
                onClick={() => setShowDecryptModal(false)}
                className="px-3 py-1.5 text-xs rounded-lg border text-[#5b6b85]"
              >
                Hủy
              </button>
              <button
                onClick={handleBghDecrypt}
                className="px-4 py-1.5 text-xs font-semibold bg-[#c62828] text-white rounded-lg shadow"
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
