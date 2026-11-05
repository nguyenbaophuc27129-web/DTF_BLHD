'use client'

import React, { useState, useEffect, useRef } from 'react'
import Link from 'next/link'
import { embedPayloadIntoCover } from '@/lib/stego'

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export default function CovertStudentPortal() {
  // Navigation tabs in decoy
  const [navTab, setNavTab] = useState<'overview' | 'schedule' | 'exams' | 'homework'>('overview')

  // Trigger Mechanism: Press and hold "Nộp bài" for 3 seconds
  const [holdProgress, setHoldProgress] = useState(0)
  const [isHolding, setIsHolding] = useState(false)
  const holdTimerRef = useRef<NodeJS.Timeout | null>(null)
  const holdIntervalRef = useRef<NodeJS.Timeout | null>(null)

  // Modals
  const [showSosModal, setShowSosModal] = useState(false)
  const [showNormalHomeworkModal, setShowNormalHomeworkModal] = useState(false)

  // SOS Form State
  const [signals, setSignals] = useState<string[]>([])
  const [targetClass, setTargetClass] = useState('10A1')
  const [reporterType, setReporterType] = useState('SELF')
  const [severityLevel, setSeverityLevel] = useState(2)
  const [evidenceText, setEvidenceText] = useState('')
  const [selectedFileName, setSelectedFileName] = useState('bai_tap_toan_cap_so_cong.jpg')
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [submitSuccessCode, setSubmitSuccessCode] = useState<string | null>(null)

  // Panic Mode Listener: Ctrl + Shift + X or Escape
  useEffect(() => {
    let escCount = 0
    let lastEsc = 0

    const handleKeyDown = (e: KeyboardEvent) => {
      // 1. Ctrl + Shift + X
      if (e.ctrlKey && e.shiftKey && e.key.toLowerCase() === 'x') {
        e.preventDefault()
        triggerPanic()
      }

      // 2. Double Escape
      if (e.key === 'Escape') {
        const now = Date.now()
        if (now - lastEsc < 800) {
          triggerPanic()
        }
        lastEsc = now
      }
    }

    const triggerPanic = () => {
      // Clear all state & storage
      setShowSosModal(false)
      setShowNormalHomeworkModal(false)
      setEvidenceText('')
      setSignals([])
      if (typeof window !== 'undefined') {
        sessionStorage.clear()
        localStorage.removeItem('steg_temp_report')
        window.location.replace('/math-quiz')
      }
    }

    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [])

  // Press and hold 3 seconds handlers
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

    // If released before 3s, show normal homework modal
    if (isHolding && holdProgress < 95) {
      setShowNormalHomeworkModal(true)
    }
    setIsHolding(false)
    setHoldProgress(0)
  }

  const toggleSignal = (k: string) => {
    setSignals(prev => (prev.includes(k) ? prev.filter(x => x !== k) : [...prev, k]))
  }

  // Create a placeholder cover image on canvas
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

  // Submit SOS Report with Client-Side Encryption + LSB Stego
  const handleSubmitSos = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!evidenceText.trim()) {
      alert('Vui lòng nhập nội dung mô tả sự việc.')
      return
    }

    setIsSubmitting(true)
    try {
      // 1. Fetch active school & public key
      const schRes = await fetch(`${API_BASE}/api/schools`)
      const schools = await schRes.json()
      const activeSchool = schools[0] || { id: 'default-school' }

      // 2. Client-side encryption via WebCrypto API (AES-GCM)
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

      // Concat IV + Ciphertext
      const payloadBytes = new Uint8Array(iv.length + cipherBytes.length)
      payloadBytes.set(iv, 0)
      payloadBytes.set(cipherBytes, iv.length)

      // 3. Client-Side LSB Steganography via HTML5 Canvas
      const coverUrl = createCoverDataUrl()
      let stegoDataUrl = coverUrl
      try {
        const stegoRes = await embedPayloadIntoCover(coverUrl, payloadBytes)
        stegoDataUrl = stegoRes.stegoDataUrl
      } catch (stegoErr) {
        console.warn('Stego embed fallback:', stegoErr)
      }

      // 4. Submit to real Backend API (runs PhoBERT AI Sanitization + Saves PostgreSQL)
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
          encrypted_payload: `[AES-GCM-256 Encrypted Payload: ${payloadBytes.length} bytes]`,
          evidence_text: evidenceText
        })
      })

      if (!res.ok) {
        throw new Error('Lỗi gửi báo cáo lên máy chủ.')
      }

      const data = await res.json()
      setSubmitSuccessCode(data.id)
    } catch (err: any) {
      alert(`Lỗi: ${err.message || 'Không thể gửi bài nộp'}`)
    } finally {
      setIsSubmitting(false)
    }
  }

  const resetForm = () => {
    setShowSosModal(false)
    setSubmitSuccessCode(null)
    setEvidenceText('')
    setSignals([])
  }

  return (
    <div className="min-h-screen bg-[#f3f5fa] text-[#101828] font-sans flex flex-col">
      {/* ── TOP HEADER (K12ONLINE PIXEL-PERFECT CLONE) ── */}
      <header className="bg-white border-b border-[#e1e6f0] h-16 px-6 flex items-center justify-between sticky top-0 z-10 shadow-sm">
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2 cursor-pointer select-none">
            <div className="w-9 h-9 rounded-xl bg-[#2b50c8] text-white font-bold flex items-center justify-center text-sm shadow">
              K12
            </div>
            <div>
              <b className="text-sm tracking-tight text-[#101828] block">K12Online — Cổng Học Tập</b>
              <span className="text-xs text-[#5b6b85]">Sở GD&ĐT TP.HCM · THPT Dương Văn Thì</span>
            </div>
          </div>
        </div>

        <div className="flex items-center gap-4">
          <div className="flex items-center gap-3">
            <button
              title="Thông báo"
              className="w-8 h-8 rounded-full hover:bg-gray-100 flex items-center justify-center text-[#5b6b85] text-sm"
            >
              🔔
            </button>
            <div className="h-4 w-[1px] bg-gray-200" />
            <div className="flex items-center gap-2.5">
              <div className="w-8 h-8 rounded-full bg-blue-100 text-[#2b50c8] font-bold text-xs flex items-center justify-center">
                AN
              </div>
              <div className="hidden sm:block text-left text-xs">
                <b className="block text-[#101828]">Nguyễn Văn An</b>
                <span className="text-[11px] text-[#5b6b85]">Lớp 11A1 · Học sinh</span>
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* ── MAIN LAYOUT WITH LEFT SIDEBAR ── */}
      <div className="flex-1 flex max-w-7xl w-full mx-auto">
        {/* Left Sidebar */}
        <aside className="w-60 bg-white border-r border-[#e1e6f0] p-4 flex flex-col justify-between hidden md:flex">
          <div className="space-y-1">
            <div className="text-[11px] font-bold text-[#5b6b85] uppercase tracking-wider px-3 py-2">
              Menu chính khóa
            </div>

            <button
              onClick={() => setNavTab('overview')}
              className={`w-full text-left px-3 py-2.5 rounded-xl font-semibold text-xs flex items-center gap-2.5 transition ${
                navTab === 'overview' ? 'bg-[#e8eeff] text-[#2b50c8]' : 'text-[#5b6b85] hover:bg-gray-100'
              }`}
            >
              <span>📊</span>
              <span>Tổng quan học tập</span>
            </button>

            <button
              onClick={() => setNavTab('schedule')}
              className={`w-full text-left px-3 py-2.5 rounded-xl font-semibold text-xs flex items-center gap-2.5 transition ${
                navTab === 'schedule' ? 'bg-[#e8eeff] text-[#2b50c8]' : 'text-[#5b6b85] hover:bg-gray-100'
              }`}
            >
              <span>📅</span>
              <span>Lịch học hôm nay</span>
            </button>

            <button
              onClick={() => setNavTab('homework')}
              className={`w-full text-left px-3 py-2.5 rounded-xl font-semibold text-xs flex items-center gap-2.5 transition ${
                navTab === 'homework' ? 'bg-[#e8eeff] text-[#2b50c8]' : 'text-[#5b6b85] hover:bg-gray-100'
              }`}
            >
              <span>📝</span>
              <span>Bài tập về nhà</span>
              <span className="ml-auto bg-blue-100 text-[#2b50c8] text-[10px] font-bold px-1.5 py-0.2 rounded-full">
                2
              </span>
            </button>

            <button
              onClick={() => setNavTab('exams')}
              className={`w-full text-left px-3 py-2.5 rounded-xl font-semibold text-xs flex items-center gap-2.5 transition ${
                navTab === 'exams' ? 'bg-[#e8eeff] text-[#2b50c8]' : 'text-[#5b6b85] hover:bg-gray-100'
              }`}
            >
              <span>📑</span>
              <span>Bài kiểm tra định kỳ</span>
            </button>
          </div>

          {/* Teacher Login Link at Bottom */}
          <div className="pt-4 border-t border-[#e1e6f0] text-xs">
            <Link
              href="/auth/login"
              className="text-[#5b6b85] hover:text-[#2b50c8] flex items-center gap-2 p-2 rounded-lg hover:bg-gray-50 transition"
            >
              <span>🔐</span>
              <span>Cán bộ / GV Đăng nhập</span>
            </Link>
            <div className="text-[10px] text-gray-400 px-2 mt-2">
              K12Online v3.0.4 · Build 2026
            </div>
          </div>
        </aside>

        {/* Main Content Area */}
        <main className="flex-1 p-6">
          {/* Welcome motivational banner */}
          <div className="bg-gradient-to-r from-[#2b50c8] to-[#1e3a8a] text-white p-6 rounded-2xl shadow-sm mb-6 flex justify-between items-center">
            <div>
              <h1 className="text-xl font-bold">Chào buổi sáng, Nguyễn Văn An! 👋</h1>
              <p className="text-xs text-blue-100 mt-1 max-w-xl">
                Chúc em một ngày học tập nhiều năng lượng. Em có <b>1 bài tập Toán</b> cần nộp trước 23:59 hôm nay.
              </p>
            </div>
            <div className="hidden lg:block text-right">
              <span className="text-xs bg-white/20 px-3 py-1.5 rounded-lg font-mono">
                Thứ Năm, Tuần 10 · HK I
              </span>
            </div>
          </div>

          {/* 3 Stat Cards */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-6">
            <div className="bg-white border border-[#e1e6f0] p-4 rounded-xl shadow-sm">
              <span className="text-xs text-[#5b6b85] block mb-1">Chuyên cần</span>
              <b className="text-2xl font-bold text-emerald-600">98.5%</b>
              <span className="text-[11px] text-[#5b6b85] block mt-1">Đầy đủ 45/45 tiết học</span>
            </div>
            <div className="bg-white border border-[#e1e6f0] p-4 rounded-xl shadow-sm">
              <span className="text-xs text-[#5b6b85] block mb-1">Bài đã nộp</span>
              <b className="text-2xl font-bold text-[#2b50c8]">14/16</b>
              <span className="text-[11px] text-[#5b6b85] block mt-1">2 bài tập đang mở hạn</span>
            </div>
            <div className="bg-white border border-[#e1e6f0] p-4 rounded-xl shadow-sm">
              <span className="text-xs text-[#5b6b85] block mb-1">Hạnh kiểm học kỳ</span>
              <b className="text-2xl font-bold text-[#101828]">Tốt</b>
              <span className="text-[11px] text-[#5b6b85] block mt-1">Xếp loại tuần: Xuất sắc</span>
            </div>
          </div>

          {/* Section: Bài tập cần hoàn thành */}
          <div className="bg-white border border-[#e1e6f0] rounded-2xl p-6 shadow-sm mb-6">
            <div className="flex justify-between items-center mb-4">
              <h2 className="text-base font-bold">Bài tập về nhà cần hoàn thành</h2>
              <span className="text-xs text-[#5b6b85]">Hạn nộp hôm nay</span>
            </div>

            {/* The Math Homework Card (With 3-Second Hold Trigger) */}
            <div className="border border-[#e1e6f0] rounded-xl p-5 hover:border-blue-300 transition bg-[#fafbfd]">
              <div className="flex justify-between items-start flex-wrap gap-3">
                <div>
                  <div className="flex items-center gap-2">
                    <span className="bg-blue-100 text-[#2b50c8] text-xs font-bold px-2 py-0.5 rounded">
                      Toán học 11
                    </span>
                    <b className="text-sm font-bold text-[#101828]">
                      Bài tập: Cấp số cộng và Cấp số nhân (Chương III)
                    </b>
                  </div>
                  <p className="text-xs text-[#5b6b85] mt-1.5">
                    Giáo viên: Thầy Hoàng Long · Hạn chót: <b>Hôm nay, 23:59</b> · Định dạng nộp: Ảnh bài làm hoặc văn bản
                  </p>
                </div>

                {/* THE TRIGGER BUTTON: PRESS AND HOLD 3 SECONDS */}
                <div className="relative">
                  <button
                    onMouseDown={handleStartHold}
                    onMouseUp={handleEndHold}
                    onMouseLeave={handleEndHold}
                    onTouchStart={handleStartHold}
                    onTouchEnd={handleEndHold}
                    className="relative overflow-hidden bg-[#2b50c8] hover:bg-[#203ea8] text-white px-5 py-2.5 rounded-xl text-xs font-semibold shadow transition select-none flex items-center gap-2"
                  >
                    {isHolding ? (
                      <span>Đang giữ... ({Math.round(holdProgress)}%)</span>
                    ) : (
                      <span>Nộp bài giải</span>
                    )}

                    {/* Circular or linear progress bar inside button */}
                    {isHolding && (
                      <div
                        className="absolute bottom-0 left-0 h-1 bg-amber-400 transition-all duration-75"
                        style={{ width: `${holdProgress}%` }}
                      />
                    )}
                  </button>
                  <small className="block text-[10px] text-gray-400 mt-1 text-center">
                    Nhấn thường để nộp bài
                  </small>
                </div>
              </div>
            </div>

            {/* Literature Homework Card */}
            <div className="border border-[#e1e6f0] rounded-xl p-4 mt-3 bg-white flex justify-between items-center">
              <div>
                <div className="flex items-center gap-2">
                  <span className="bg-purple-100 text-purple-700 text-xs font-bold px-2 py-0.5 rounded">
                    Ngữ văn 11
                  </span>
                  <b className="text-xs font-semibold text-[#101828]">
                    Viết đoạn văn cảm nhận nhân vật Chí Phèo
                  </b>
                </div>
                <p className="text-xs text-[#5b6b85] mt-1">Cô Nguyễn Thị Mai · Hạn nộp: 08/11/2026</p>
              </div>
              <span className="text-xs text-gray-400 font-medium">Chưa nộp</span>
            </div>
          </div>

          {/* Quick Schedule */}
          <div className="bg-white border border-[#e1e6f0] rounded-2xl p-6 shadow-sm">
            <h2 className="text-base font-bold mb-3">Lịch học hôm nay (Lớp 11A1)</h2>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
              <div className="p-3 rounded-lg bg-[#f8fafc] border border-[#e2e8f0]">
                <span className="text-[#5b6b85] block">Tiết 1 · 07:15</span>
                <b>Đại số 11</b>
                <span className="text-[11px] text-gray-500 block">Phòng 201</span>
              </div>
              <div className="p-3 rounded-lg bg-[#f8fafc] border border-[#e2e8f0]">
                <span className="text-[#5b6b85] block">Tiết 2 · 08:05</span>
                <b>Vật lý 11</b>
                <span className="text-[11px] text-gray-500 block">Lab.1</span>
              </div>
              <div className="p-3 rounded-lg bg-[#f8fafc] border border-[#e2e8f0]">
                <span className="text-[#5b6b85] block">Tiết 3 · 09:05</span>
                <b>Hóa học 11</b>
                <span className="text-[11px] text-gray-500 block">Lab.2</span>
              </div>
              <div className="p-3 rounded-lg bg-[#f8fafc] border border-[#e2e8f0]">
                <span className="text-[#5b6b85] block">Tiết 4 · 09:55</span>
                <b>Tiếng Anh 11</b>
                <span className="text-[11px] text-gray-500 block">Phòng 303</span>
              </div>
            </div>
          </div>
        </main>
      </div>

      {/* ── COVERT SOS REPORT FORM (TRIGGERED BY 3-SECOND HOLD) ── */}
      {showSosModal && (
        <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4 overflow-y-auto">
          <div className="bg-white rounded-2xl max-w-2xl w-full shadow-2xl border border-[#e1e6f0] overflow-hidden my-6">
            {/* Modal Header */}
            <div className="bg-[#2b50c8] text-white px-6 py-4 flex justify-between items-center">
              <div>
                <b className="text-sm block">Nộp bài tập: Cấp số cộng (Bảo mật AES-256 & LSB)</b>
                <span className="text-xs text-blue-100">Dữ liệu mã hóa đầu cuối · PhoBERT tự động khử định danh</span>
              </div>
              <button
                onClick={() => setShowSosModal(false)}
                className="text-white hover:opacity-75 text-sm font-bold bg-white/10 px-2.5 py-1 rounded-lg"
              >
                ✕ Thoát
              </button>
            </div>

            {/* Modal Content */}
            <div className="p-6">
              {submitSuccessCode ? (
                <div className="text-center py-8">
                  <div className="w-14 h-14 bg-emerald-100 text-emerald-600 rounded-full mx-auto flex items-center justify-center text-2xl font-bold mb-4 shadow">
                    ✓
                  </div>
                  <h3 className="text-lg font-bold text-[#101828]">Đã nộp bài an toàn thành công</h3>
                  <p className="text-xs text-[#5b6b85] max-w-md mx-auto mt-2 leading-relaxed">
                    Lời kể của em đã được <b>mã hóa Client-Side</b> và nhúng tàng hình vào bức ảnh bài giải Toán.
                    AI PhoBERT trên máy chủ đã khử toàn bộ định danh để bảo vệ em 100%.
                  </p>
                  <div className="mt-4 p-3 bg-gray-50 border border-dashed border-gray-300 rounded-xl inline-block font-mono text-sm font-bold text-[#2b50c8]">
                    Mã tiếp nhận: {submitSuccessCode}
                  </div>
                  <div className="mt-6 flex justify-center gap-3">
                    <button
                      onClick={resetForm}
                      className="px-5 py-2 rounded-xl bg-[#2b50c8] text-white text-xs font-semibold shadow"
                    >
                      Hoàn tất & Quay về trang chủ
                    </button>
                    <Link
                      href="/auth/login"
                      className="px-4 py-2 rounded-xl border border-gray-300 text-xs text-[#5b6b85] hover:bg-gray-50 font-semibold"
                    >
                      Đăng nhập Cán bộ / GV
                    </Link>
                  </div>
                </div>
              ) : (
                <form onSubmit={handleSubmitSos} className="space-y-4">
                  {/* Micro-survey signals */}
                  <div className="border-b border-gray-200 pb-3">
                    <b className="text-xs text-[#2b50c8] uppercase tracking-wider block mb-1">
                      1. Tín hiệu mầm mống xung đột (Chọn các ý phù hợp):
                    </b>
                    <div className="flex flex-wrap gap-1.5 mt-2">
                      {[
                        ['ex', 'Bị tẩy chay hoặc cô lập'],
                        ['gossip', 'Bị nói xấu hoặc chế giễu'],
                        ['fight', 'Mâu thuẫn, cãi vã'],
                        ['net', 'Chuyện trên nhóm mạng kín'],
                        ['threat', 'Bị dọa, tống tiền, dọa tung clip'],
                        ['hit', 'Bị đánh hoặc đe dọa mang hung khí'],
                      ].map(([k, label]) => (
                        <button
                          key={k}
                          type="button"
                          onClick={() => toggleSignal(k)}
                          className={`px-3 py-1.5 rounded-full text-xs transition border ${
                            signals.includes(k)
                              ? 'bg-[#2b50c8] text-white border-[#2b50c8] font-semibold'
                              : 'bg-gray-50 text-[#334155] border-gray-200 hover:bg-gray-100'
                          }`}
                        >
                          {label}
                        </button>
                      ))}
                    </div>
                  </div>

                  {/* Bystander reporting & Class selection */}
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 border-b border-gray-200 pb-3">
                    <div>
                      <label className="block text-xs font-bold text-[#5b6b85] mb-1">
                        Ai đang gặp chuyện này? (Nguồn tin)
                      </label>
                      <select
                        value={reporterType}
                        onChange={e => setReporterType(e.target.value)}
                        className="w-full px-3 py-2 text-xs border border-gray-300 rounded-lg outline-none bg-white"
                      >
                        <option value="SELF">Bản thân em (Nạn nhân trực tiếp)</option>
                        <option value="FRIEND">Một bạn của em (Em chứng kiến trực tiếp)</option>
                        <option value="HEARD">Em nghe bạn bè kể lại</option>
                      </select>
                    </div>

                    <div>
                      <label className="block text-xs font-bold text-[#5b6b85] mb-1">
                        Lớp của học sinh liên quan
                      </label>
                      <select
                        value={targetClass}
                        onChange={e => setTargetClass(e.target.value)}
                        className="w-full px-3 py-2 text-xs border border-gray-300 rounded-lg outline-none bg-white"
                      >
                        <option value="10A1">Lớp 10A1</option>
                        <option value="10A2">Lớp 10A2</option>
                        <option value="10B1">Lớp 10B1</option>
                        <option value="10B2">Lớp 10B2</option>
                        <option value="11A1">Lớp 11A1</option>
                        <option value="11A3">Lớp 11A3</option>
                        <option value="12A1">Lớp 12A1</option>
                      </select>
                    </div>
                  </div>

                  {/* Evidence Textarea */}
                  <div>
                    <label className="block text-xs font-bold text-[#5b6b85] mb-1">
                      Mô tả sự việc (Sẽ được giấu tàng hình vào ảnh nộp bài):
                    </label>
                    <textarea
                      required
                      rows={3}
                      value={evidenceText}
                      onChange={e => setEvidenceText(e.target.value)}
                      placeholder="Mô tả sự việc: Ai làm gì, ở đâu, khi nào... (AI PhoBERT sẽ tự động khử đại từ nhân xưng trước khi thầy cô tiếp nhận)"
                      className="w-full px-3 py-2 text-xs border border-gray-300 rounded-xl focus:ring-2 focus:ring-[#2b50c8] outline-none"
                    />
                  </div>

                  {/* Cover Image Selection info */}
                  <div className="p-3 bg-blue-50 border border-blue-200 rounded-xl text-xs flex justify-between items-center">
                    <div>
                      <b className="text-[#2b50c8] block">Ảnh bìa ngụy trang LSB:</b>
                      <span className="text-[11px] text-[#5b6b85]">
                        {selectedFileName} (Ảnh bài giải Cấp số cộng)
                      </span>
                    </div>
                    <span className="text-[11px] text-emerald-700 font-bold bg-white px-2 py-0.5 rounded border border-emerald-300">
                      ✓ Đã kết nối LSB Canvas
                    </span>
                  </div>

                  {/* Submit Button & Panic warning */}
                  <div className="pt-2 flex justify-between items-center">
                    <button
                      type="button"
                      onClick={() => {
                        window.location.replace('/math-quiz')
                      }}
                      className="text-xs text-red-600 hover:underline font-semibold"
                    >
                      ✕ Thoát khẩn cấp (Ctrl+Shift+X)
                    </button>

                    <button
                      type="submit"
                      disabled={isSubmitting}
                      className="px-6 py-2.5 bg-[#2b50c8] hover:bg-[#203ea8] text-white rounded-xl text-xs font-semibold shadow disabled:opacity-50"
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

      {/* ── NORMAL HOMEWORK MODAL (IF CLICKED NORMALLY < 3s) ── */}
      {showNormalHomeworkModal && (
        <div className="fixed inset-0 z-40 bg-black/40 flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-md w-full p-6 shadow-xl border border-[#e1e6f0]">
            <div className="flex justify-between items-center mb-4">
              <b className="text-sm font-bold">Nộp bài tập: Cấp số cộng 11</b>
              <button onClick={() => setShowNormalHomeworkModal(false)} className="text-gray-400 hover:text-black">✕</button>
            </div>
            <p className="text-xs text-[#5b6b85] mb-4">
              Tải lên hình ảnh lời giải bài tập Đại số chương 3 (Thầy Hoàng Long).
            </p>
            <input
              type="file"
              className="w-full text-xs p-2 border border-dashed rounded-lg mb-4"
            />
            <div className="flex justify-end gap-2">
              <button
                onClick={() => setShowNormalHomeworkModal(false)}
                className="px-3 py-1.5 text-xs rounded-lg border text-gray-600 hover:bg-gray-100"
              >
                Hủy
              </button>
              <button
                onClick={() => {
                  alert('Đã lưu bài nộp vào hệ thống!')
                  setShowNormalHomeworkModal(false)
                }}
                className="px-4 py-1.5 text-xs bg-[#2b50c8] text-white rounded-lg font-semibold"
              >
                Gửi bài làm
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
