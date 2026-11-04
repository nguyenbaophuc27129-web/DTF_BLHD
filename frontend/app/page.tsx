/**
 * STEG-SHIELD 2.0 — MASTER SHOWCASE & INTERACTIVE DEMO PORTAL
 * Hackathon Finalist Presentation: Data for Life 2026 (Top 30)
 *
 * Tích hợp 3 Chế độ (3-in-1 Two-Faced Concept):
 *   View 1: 🎓 Cổng K12Online Ngụy trang (Dành cho Học sinh)
 *   View 2: 🔒 Form Báo cáo Ẩn (Disguised Assignment + Panic Mode + Ghi âm 20s)
 *   View 3: 🛡️ AI Teacher Dashboard (Quản trị An ninh Cyber-SaaS + School Heatmap + Kịch bản Can thiệp Trắng)
 */
'use client'

import { useState, useEffect, useRef, useCallback, useMemo } from 'react'
import Link from 'next/link'
import { motion, AnimatePresence } from 'framer-motion'
import {
  Shield, ShieldAlert, ShieldCheck, Lock, Unlock, Eye, EyeOff,
  AlertTriangle, Radio, Users, Flame, Volume2, Mic, Square, Trash2,
  HeartHandshake, Upload, CheckCircle2, ChevronRight, ArrowLeft,
  RefreshCw, Sparkles, BookOpen, Clock, Calendar, Bell, Search,
  GraduationCap, FileText, CheckCircle, X, ChevronDown, Laptop,
  Cpu, Phone, Layers, Play, Pause, AlertCircle, Send, Key,
  BarChart3, TrendingUp, UserCheck, MessageSquare, ArrowUpRight
} from 'lucide-react'

// ==========================================
// MOCK DATA: PHỤC VỤ TRÌNH DIỄN PITCHING
// ==========================================

const MOCK_ASSIGNMENTS = [
  {
    id: 'math-11',
    subject: 'Toán học 11',
    title: 'Bài tập Chương 3: Cấp số cộng và Cấp số nhân',
    teacher: 'Thầy Nguyễn Thành Long',
    due: 'Hôm nay, 23:59',
    status: 'urgent',
    progress: 0,
    type: 'Tự luận',
  },
  {
    id: 'lit-11',
    subject: 'Ngữ văn 11',
    title: 'Phân tích diễn biến tâm trạng nhân vật Chí Phèo',
    teacher: 'Cô Trần Thị Mai',
    due: 'Ngày mai, 17:00',
    status: 'pending',
    progress: 40,
    type: 'Tiểu luận',
  },
  {
    id: 'eng-11',
    subject: 'Tiếng Anh 11',
    title: 'Unit 4: Global Warming - Reading Comprehension',
    teacher: 'Thầy David Miller',
    due: '08/11/2026',
    status: 'pending',
    progress: 100,
    type: 'Trắc nghiệm',
  },
]

const MOCK_ANNOUNCEMENTS = [
  {
    title: 'Lịch thi giữa kỳ I năm học 2026 - 2027 toàn trường',
    time: '2 giờ trước',
    badge: 'Khẩn',
    isHot: true,
  },
  {
    title: 'Khảo sát sức khỏe học đường & an toàn tâm lý định kỳ',
    time: 'Hôm qua',
    badge: 'Mới',
    isHot: false,
  },
  {
    title: 'Phát động tuần lễ "Học sinh tử tế — Trường học hạnh phúc"',
    time: '3 ngày trước',
    badge: 'Hoạt động',
    isHot: false,
  },
]

const MOCK_HEATMAP = [
  { class: '10A1', grade: 'Khối 10', risk: 88, status: 'warning', white: 5, severe: 0, bystanders: 5, trend: '+40%', text: 'Tín hiệu cô lập, mỉa mai, bóc phốt tăng vọt trong 7 ngày qua' },
  { class: '10A2', grade: 'Khối 10', risk: 18, status: 'safe', white: 1, severe: 0, bystanders: 1, trend: '0%', text: 'Bình thường — mâu thuẫn lời nói nhỏ đã hòa giải' },
  { class: '10A3', grade: 'Khối 10', risk: 5, status: 'safe', white: 0, severe: 0, bystanders: 0, trend: '-10%', text: 'Không phát hiện tín hiệu rủi ro' },
  { class: '11A4', grade: 'Khối 11', risk: 65, status: 'watch', white: 3, severe: 1, bystanders: 3, trend: '+15%', text: 'Có tin nhắn đe dọa danh dự cần giáo viên theo dõi' },
  { class: '11B2', grade: 'Khối 11', risk: 12, status: 'safe', white: 1, severe: 0, bystanders: 1, trend: '0%', text: 'Bình thường' },
  { class: '12A1', grade: 'Khối 12', risk: 24, status: 'safe', white: 2, severe: 0, bystanders: 2, trend: '+5%', text: 'Áp lực ôn thi tốt nghiệp, không có bạo lực' },
]

const MOCK_INCIDENTS = [
  {
    id: 'INC-2026-8812',
    hash: 'a9f4c3...10be',
    class: '10A1',
    level: 3,
    levelLabel: 'Cấp 3 · Đe dọa danh dự',
    severity: 'high',
    submittedAt: '12 phút trước',
    slaRemaining: '23h 48m',
    isAnonymous: true,
    hasVoice: true,
    hasContact: true,
    preview: 'Nhóm bạn Nam dọa tan học chiều nay chặn cổng sau đánh em vì không cho chép bài...',
    fullText: 'Nhóm bạn Nam và Tuấn dọa tan học chiều nay lúc 4h30 chặn cổng sau đánh em vì em không cho chép bài kiểm tra Toán. Bọn nó còn nhắn tin dọa tống tiền 200k nếu không sẽ tung tin bêu xấu em lên group kín.',
    keyPhrases: ['chặn cổng sau đánh em', 'tống tiền 200k', 'tung tin bêu xấu'],
    violenceType: 'Tống tiền & Đe dọa thể xác',
    contact: 'Em muốn nhờ cô Mai GVCN 10A1 hỗ trợ kín, SĐT mẹ em: 0912.883.xxx',
    intervention: {
      title: 'Kịch bản can thiệp trắng độ lộ 0–1 (Bảo vệ tuyệt đối nạn nhân)',
      steps: [
        'Trích xuất camera hành lang và khu vực cổng sau lúc 16h30 dưới danh nghĩa "Kiểm tra trật tự nề nếp toàn trường định kỳ" để tình cờ phát hiện sự việc, tuyệt đối KHÔNG triệu tập học sinh tại lớp.',
        'Ban giám hiệu phối hợp GVCN mời riêng nhóm học sinh liên quan vào phòng tư vấn kín với lý do kiểm tra chuyên cần.',
        'Kích hoạt quy trình bảo vệ nạn nhân theo Nghị định 80/2017/NĐ-CP; thông báo phụ huynh hai bên với biên bản sự vụ khách quan.',
      ],
    },
  },
  {
    id: 'INC-2026-8790',
    hash: '7b2e11...44af',
    class: '10A1',
    level: 2,
    levelLabel: 'Cấp 2 · Tẩy chay đám đông',
    severity: 'medium',
    submittedAt: '45 phút trước',
    slaRemaining: '47h 15m',
    isAnonymous: true,
    hasVoice: false,
    hasContact: false,
    preview: 'Cả nhóm lập group chat riêng kích bạn A ra rồi chửi bới, cô lập không cho ai nói chuyện...',
    fullText: 'Cả nhóm bạn trong lớp lập một nhóm chat Facebook riêng tên "Anti A", kích bạn A ra khỏi nhóm học tập, sau đó lan truyền tin giả và đe dọa ai chơi với bạn A sẽ bị tẩy chay chung.',
    keyPhrases: ['lập nhóm chat riêng', 'cô lập', 'tẩy chay chung'],
    violenceType: 'Bạo lực tâm lý đám đông (Bạo lực trắng)',
    contact: null,
    intervention: {
      title: 'Kịch bản can thiệp bạo lực trắng (Độ lộ 0)',
      steps: [
        'GVCN tổ chức sinh hoạt chuyên đề lớp về "Văn hóa ứng xử trên không gian mạng và tình bạn học đường", không chỉ trích cá nhân.',
        'Tái cơ cấu lại các nhóm học tập và hoạt động ngoại khóa để phá vỡ cấu trúc cô lập.',
        'Theo dõi thầm lặng chỉ số tương tác trong 14 ngày tới.',
      ],
    },
  },
  {
    id: 'INC-2026-8742',
    hash: '5f91d0...92bc',
    class: '11A4',
    level: 4,
    levelLabel: 'Cấp 4 · Bạo lực vật lý',
    severity: 'critical',
    submittedAt: '3 giờ trước',
    slaRemaining: '20h 50m',
    isAnonymous: true,
    hasVoice: true,
    hasContact: true,
    preview: 'Có hẹn mang gậy sắt đánh nhau ở bãi đất trống gần trường lúc 5h chiều...',
    fullText: 'Em nghe được nhóm lớp 11A4 hẹn nhau mang tuýp sắt ra bãi đất trống sau trường lúc 5h chiều nay giải quyết mâu thuẫn.',
    keyPhrases: ['mang tuýp sắt', 'đánh nhau lúc 5h chiều', 'giải quyết mâu thuẫn'],
    violenceType: 'Bạo lực vật lý có hung khí',
    contact: 'Học sinh lớp 11A4 (Xin giấu tên)',
    intervention: {
      title: 'Kịch bản can thiệp khẩn cấp (Phối hợp lực lượng chức năng)',
      steps: [
        'Báo cáo ngay cho Hiệu trưởng và Đội bảo vệ trường tuần tra chốt chặn khu vực bãi đất trống từ 16h45.',
        'Liên hệ ngay Công an khu vực theo đường dây nóng khẩn cấp để ngăn chặn kịp thời.',
        'Mời phụ huynh học sinh có tên trong danh sách lên trường làm việc trước giờ tan học.',
      ],
    },
  },
]

export default function MasterShowcasePage() {
  // Navigation View State
  const [activeView, setActiveView] = useState<'decoy' | 'secret' | 'dashboard'>('decoy')

  // Secret Hold Trigger State (View 1 -> View 2)
  const [holdProgress, setHoldProgress] = useState(0)
  const [isHolding, setIsHolding] = useState(false)
  const holdIntervalRef = useRef<NodeJS.Timeout | null>(null)

  // Panic Mode State (View 2)
  const [isPanicActive, setIsPanicActive] = useState(false)

  // Secret Form State (View 2)
  const [reportText, setReportText] = useState('')
  const [isRecording, setIsRecording] = useState(false)
  const [recordSeconds, setRecordSeconds] = useState(0)
  const [hasVoiceRecorded, setHasVoiceRecorded] = useState(false)
  const [contactInfo, setContactInfo] = useState('')
  const [isSubmittingReport, setIsSubmittingReport] = useState(false)
  const [submitSuccess, setSubmitSuccess] = useState(false)
  const recordTimerRef = useRef<NodeJS.Timeout | null>(null)

  // Teacher Dashboard State (View 3)
  const [selectedIncident, setSelectedIncident] = useState<typeof MOCK_INCIDENTS[0] | null>(MOCK_INCIDENTS[0])
  const [heatmapFilter, setHeatmapFilter] = useState<string | null>(null)
  const [isPlayingAudio, setIsPlayingAudio] = useState(false)

  // ==========================================
  // LOGIC: PANIC MODE (Ctrl+Shift+X or 3-Finger Hold)
  // ==========================================
  const triggerPanic = useCallback(() => {
    setIsPanicActive((prev) => !prev)
  }, [])

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      const isPanicKey = e.ctrlKey && e.shiftKey && e.key.toLowerCase() === 'x'
      if (isPanicKey || e.key === 'F1') {
        e.preventDefault()
        triggerPanic()
      }
      // Demo shortcuts: Alt+1, Alt+2, Alt+3 to switch views
      if (e.altKey && e.key === '1') setActiveView('decoy')
      if (e.altKey && e.key === '2') setActiveView('secret')
      if (e.altKey && e.key === '3') setActiveView('dashboard')
    }
    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [triggerPanic])

  // ==========================================
  // LOGIC: 3-SECOND HOLD TRIGGER (VIEW 1)
  // ==========================================
  const startHold = () => {
    setIsHolding(true)
    let p = 0
    holdIntervalRef.current = setInterval(() => {
      p += 100 / 30 // 30 ticks = 3000ms
      setHoldProgress(p)
      if (p >= 100) {
        if (holdIntervalRef.current) clearInterval(holdIntervalRef.current)
        setIsHolding(false)
        setHoldProgress(0)
        setActiveView('secret')
      }
    }, 100)
  }

  const cancelHold = () => {
    setIsHolding(false)
    setHoldProgress(0)
    if (holdIntervalRef.current) {
      clearInterval(holdIntervalRef.current)
      holdIntervalRef.current = null
    }
  }

  // ==========================================
  // LOGIC: VOICE RECORDING (VIEW 2)
  // ==========================================
  const toggleRecording = () => {
    if (isRecording) {
      setIsRecording(false)
      if (recordTimerRef.current) clearInterval(recordTimerRef.current)
      setHasVoiceRecorded(true)
    } else {
      setIsRecording(true)
      setRecordSeconds(0)
      recordTimerRef.current = setInterval(() => {
        setRecordSeconds((s) => {
          if (s >= 19) {
            setIsRecording(false)
            if (recordTimerRef.current) clearInterval(recordTimerRef.current)
            setHasVoiceRecorded(true)
            return 20
          }
          return s + 1
        })
      }, 1000)
    }
  }

  // ==========================================
  // LOGIC: SUBMIT REPORT
  // ==========================================
  const handleMockSubmit = () => {
    setIsSubmittingReport(true)
    setTimeout(() => {
      setIsSubmittingReport(false)
      setSubmitSuccess(true)
      setTimeout(() => {
        setSubmitSuccess(false)
        setActiveView('dashboard')
      }, 1500)
    }, 1200)
  }

  return (
    <div className="min-h-screen bg-slate-900 font-sans text-slate-100 flex flex-col selection:bg-blue-600 selection:text-white">
      {/* ============================================================== */}
      {/* TOP FLOATING DEMO CONTROL TOOLBAR (PRESENTATION MODE)        */}
      {/* ============================================================== */}
      <nav className="sticky top-0 z-50 bg-slate-950/95 backdrop-blur-md border-b border-slate-800 px-4 py-2.5">
        <div className="max-w-7xl mx-auto flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-tr from-blue-600 to-indigo-500 flex items-center justify-center font-black text-white shadow-md">
              S2
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className="font-extrabold text-sm text-white tracking-wide">
                  STEG-SHIELD 2.0
                </span>
                <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-blue-500/20 text-blue-400 border border-blue-500/30 uppercase">
                  Data for Life 2026 Top 30
                </span>
              </div>
              <p className="text-[11px] text-slate-400">
                Two-Faced Architecture • Zero-Knowledge • PhoBERT XAI
              </p>
            </div>
          </div>

          {/* VIEW SWITCHER BUTTONS */}
          <div className="flex items-center gap-1.5 bg-slate-900 p-1 rounded-xl border border-slate-800">
            <button
              onClick={() => { setActiveView('decoy'); setIsPanicActive(false) }}
              className={`flex items-center gap-2 px-3.5 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                activeView === 'decoy'
                  ? 'bg-blue-600 text-white shadow-sm'
                  : 'text-slate-400 hover:text-white hover:bg-slate-800'
              }`}
            >
              <GraduationCap size={15} />
              <span>1. K12Online (Ngụy trang)</span>
            </button>

            <button
              onClick={() => { setActiveView('secret'); setIsPanicActive(false) }}
              className={`flex items-center gap-2 px-3.5 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                activeView === 'secret'
                  ? 'bg-amber-600 text-white shadow-sm'
                  : 'text-slate-400 hover:text-white hover:bg-slate-800'
              }`}
            >
              <Lock size={14} />
              <span>2. Form Báo Cáo Ẩn</span>
            </button>

            <button
              onClick={() => { setActiveView('dashboard'); setIsPanicActive(false) }}
              className={`flex items-center gap-2 px-3.5 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                activeView === 'dashboard'
                  ? 'bg-emerald-600 text-white shadow-sm'
                  : 'text-slate-400 hover:text-white hover:bg-slate-800'
              }`}
            >
              <ShieldAlert size={14} />
              <span>3. AI Teacher Dashboard</span>
            </button>
          </div>

          {/* QUICK ACTIONS */}
          <div className="flex items-center gap-2">
            <button
              onClick={triggerPanic}
              className={`px-3 py-1.5 rounded-lg text-xs font-bold transition flex items-center gap-1.5 border ${
                isPanicActive
                  ? 'bg-red-600 text-white border-red-500 animate-pulse'
                  : 'bg-red-500/10 text-red-400 border-red-500/30 hover:bg-red-500/20'
              }`}
              title="Phím tắt: Ctrl+Shift+X"
            >
              <AlertTriangle size={14} />
              {isPanicActive ? 'Đang Thoát Hiểm (Thoát)' : 'Thử Panic Mode'}
            </button>

            <Link
              href="/onboarding"
              className="text-xs text-slate-400 hover:text-white px-2.5 py-1.5 rounded-lg hover:bg-slate-800 transition flex items-center gap-1"
            >
              <span>Onboarding QR</span>
              <ArrowUpRight size={13} />
            </Link>
          </div>
        </div>
      </nav>

      {/* ============================================================== */}
      {/* PANIC MODE OVERLAY SCREEN (<0.1s INSTANT CAMOUFLAGE)           */}
      {/* ============================================================== */}
      <AnimatePresence>
        {isPanicActive && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.08 }}
            className="fixed inset-0 z-[100] bg-white text-slate-900 overflow-y-auto"
          >
            {/* Header K12Online thi cử giả */}
            <div className="bg-blue-700 text-white px-6 py-3.5 flex items-center justify-between shadow-md">
              <div className="flex items-center gap-3">
                <div className="w-9 h-9 bg-white text-blue-700 rounded-lg flex items-center justify-center font-black text-lg">
                  K12
                </div>
                <div>
                  <h2 className="font-bold text-sm tracking-wide">
                    HỆ THỐNG KIỂM TRA TRỰC TUYẾN — THPT DƯƠNG VĂN THÌ
                  </h2>
                  <p className="text-[11px] text-blue-100">
                    Bài kiểm tra 15 phút: Đại số & Giải tích 11 • Thời gian còn lại: 11:24
                  </p>
                </div>
              </div>
              <button
                onClick={() => setIsPanicActive(false)}
                className="text-xs bg-white/20 hover:bg-white/30 text-white px-3 py-1.5 rounded-lg transition"
              >
                Trở lại bài làm ✕
              </button>
            </div>

            <div className="max-w-4xl mx-auto px-6 py-8 space-y-6">
              <div className="p-4 bg-blue-50 border border-blue-200 rounded-xl text-blue-900 text-xs flex items-center justify-between">
                <span>Học sinh: <b>Nguyễn Văn An</b> (SBD: 11042) • Phòng thi: <b>Phòng trực tuyến 04</b></span>
                <span className="font-bold text-red-600 bg-white px-2.5 py-1 rounded-md border border-red-200">
                  Đang ghi nhận bài thi...
                </span>
              </div>

              {/* Fake Math Problems */}
              <div className="space-y-6">
                <div className="p-5 border border-slate-200 rounded-xl space-y-3 bg-slate-50/50">
                  <h4 className="font-bold text-sm text-slate-800">
                    Câu 1: Giải phương trình lượng giác: 2sin(2x) - 1 = 0 trên khoảng [0, 2π].
                  </h4>
                  <div className="space-y-2 text-xs text-slate-700">
                    <label className="flex items-center gap-2 p-2 rounded-lg bg-white border border-slate-200 cursor-pointer hover:bg-blue-50">
                      <input type="radio" name="q1" defaultChecked />
                      <span>A. x = π/12 + kπ hoặc x = 5π/12 + kπ</span>
                    </label>
                    <label className="flex items-center gap-2 p-2 rounded-lg bg-white border border-slate-200 cursor-pointer hover:bg-blue-50">
                      <input type="radio" name="q1" />
                      <span>B. x = π/6 + k2π hoặc x = 5π/6 + k2π</span>
                    </label>
                    <label className="flex items-center gap-2 p-2 rounded-lg bg-white border border-slate-200 cursor-pointer hover:bg-blue-50">
                      <input type="radio" name="q1" />
                      <span>C. x = ±π/3 + kπ</span>
                    </label>
                  </div>
                </div>

                <div className="p-5 border border-slate-200 rounded-xl space-y-3 bg-slate-50/50">
                  <h4 className="font-bold text-sm text-slate-800">
                    Câu 2: Cho cấp số cộng (uₙ) có u₁ = 3 và công sai d = 4. Tính số hạng thứ 10.
                  </h4>
                  <div className="space-y-2 text-xs text-slate-700">
                    <label className="flex items-center gap-2 p-2 rounded-lg bg-white border border-slate-200 cursor-pointer hover:bg-blue-50">
                      <input type="radio" name="q2" />
                      <span>A. u₁₀ = 43</span>
                    </label>
                    <label className="flex items-center gap-2 p-2 rounded-lg bg-white border border-slate-200 cursor-pointer hover:bg-blue-50">
                      <input type="radio" name="q2" defaultChecked />
                      <span>B. u₁₀ = 39</span>
                    </label>
                  </div>
                </div>
              </div>

              <div className="flex justify-end gap-3 pt-4 border-t border-slate-200">
                <button
                  onClick={() => setIsPanicActive(false)}
                  className="px-5 py-2.5 bg-blue-600 text-white rounded-lg text-xs font-bold hover:bg-blue-700"
                >
                  Nộp bài thi & Thoát
                </button>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* ============================================================== */}
      {/* MAIN VIEW CONTAINER                                            */}
      {/* ============================================================== */}
      <main className="flex-1 flex flex-col">
        {/* ============================================================ */}
        {/* VIEW 1: THE DECOY K12ONLINE PORTAL (TRANG NGỤY TRANG)        */}
        {/* ============================================================ */}
        {activeView === 'decoy' && (
          <div className="flex-1 bg-slate-50 text-slate-800">
            {/* K12Online Sub-header */}
            <header className="bg-white border-b border-slate-200 sticky top-[53px] z-20 shadow-xs">
              <div className="max-w-6xl mx-auto px-4 py-3 flex items-center justify-between">
                <div className="flex items-center gap-6">
                  <div className="flex items-center gap-2.5">
                    <div className="w-8 h-8 rounded-lg bg-blue-700 text-white flex items-center justify-center font-black text-sm">
                      K12
                    </div>
                    <div>
                      <h3 className="font-extrabold text-blue-900 text-sm tracking-tight leading-none">
                        K12Online
                      </h3>
                      <p className="text-[10px] text-slate-500 font-medium">
                        THPT Dương Văn Thì • Năm học 2026 - 2027
                      </p>
                    </div>
                  </div>

                  <nav className="hidden md:flex items-center gap-5 text-xs font-semibold text-slate-600">
                    <span className="text-blue-700 border-b-2 border-blue-700 pb-1 cursor-pointer">
                      Trang chủ
                    </span>
                    <span className="hover:text-blue-700 cursor-pointer">Khóa học của tôi</span>
                    <span className="hover:text-blue-700 cursor-pointer">Bài kiểm tra</span>
                    <span className="hover:text-blue-700 cursor-pointer">Thời khóa biểu</span>
                    <span className="hover:text-blue-700 cursor-pointer">Khảo sát ý kiến</span>
                  </nav>
                </div>

                <div className="flex items-center gap-3">
                  <button className="relative p-2 text-slate-500 hover:bg-slate-100 rounded-lg">
                    <Bell size={18} />
                    <span className="absolute top-1.5 right-1.5 w-2 h-2 rounded-full bg-red-500" />
                  </button>

                  <div className="flex items-center gap-2 pl-3 border-l border-slate-200">
                    <div className="w-8 h-8 rounded-full bg-gradient-to-tr from-blue-500 to-indigo-600 text-white font-bold text-xs flex items-center justify-center">
                      AN
                    </div>
                    <div className="hidden sm:block text-left">
                      <p className="text-xs font-bold text-slate-800 leading-tight">Nguyễn Văn An</p>
                      <p className="text-[10px] text-slate-500">Lớp 11A4 • Học sinh</p>
                    </div>
                  </div>
                </div>
              </div>
            </header>

            {/* Content Body */}
            <div className="max-w-6xl mx-auto px-4 py-8 space-y-8">
              {/* Welcome Card */}
              <div className="bg-gradient-to-r from-blue-700 via-blue-800 to-indigo-900 rounded-2xl p-6 text-white shadow-md flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
                <div>
                  <div className="inline-flex items-center gap-1.5 bg-blue-600/50 border border-blue-400/30 text-blue-100 px-2.5 py-0.5 rounded-full text-[11px] font-semibold mb-2">
                    <Sparkles size={12} /> Cổng Học Liệu Trực Tuyến Chính Thức
                  </div>
                  <h2 className="text-xl md:text-2xl font-black">
                    Chào buổi sáng, Nguyễn Văn An!
                  </h2>
                  <p className="text-xs text-blue-100/90 mt-1 max-w-xl leading-relaxed">
                    Hôm nay em có 2 bài tập cần nộp trước 23:59. Hãy hoàn thành đúng hạn để duy trì điểm chuyên cần nhé.
                  </p>
                </div>

                <div className="flex items-center gap-4 bg-white/10 backdrop-blur-xs p-3.5 rounded-xl border border-white/15 text-xs">
                  <div className="text-center px-3 border-r border-white/20">
                    <p className="text-[10px] text-blue-200">Chuyên cần</p>
                    <p className="text-base font-black">98.5%</p>
                  </div>
                  <div className="text-center px-3 border-r border-white/20">
                    <p className="text-[10px] text-blue-200">Bài đã nộp</p>
                    <p className="text-base font-black">14/16</p>
                  </div>
                  <div className="text-center px-3">
                    <p className="text-[10px] text-blue-200">Rèn luyện</p>
                    <p className="text-base font-black">Tốt</p>
                  </div>
                </div>
              </div>

              {/* Assignment & Announcements Grid */}
              <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                {/* Assignments List (Cột 2) */}
                <div className="lg:col-span-2 space-y-4">
                  <div className="flex items-center justify-between">
                    <h3 className="font-bold text-slate-800 text-sm flex items-center gap-2">
                      <BookOpen size={16} className="text-blue-600" /> Bài tập cần hoàn thành
                    </h3>
                    <span className="text-xs text-blue-600 font-semibold cursor-pointer hover:underline">
                      Xem tất cả (8)
                    </span>
                  </div>

                  <div className="space-y-3">
                    {MOCK_ASSIGNMENTS.map((item) => (
                      <div
                        key={item.id}
                        className="bg-white border border-slate-200 rounded-xl p-4 shadow-xs hover:border-blue-400 transition flex flex-col sm:flex-row sm:items-center justify-between gap-4"
                      >
                        <div className="space-y-1">
                          <div className="flex items-center gap-2">
                            <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-blue-50 text-blue-700 border border-blue-200">
                              {item.subject}
                            </span>
                            <span className="text-[10px] font-semibold text-slate-400">
                              {item.type}
                            </span>
                          </div>
                          <h4 className="font-bold text-sm text-slate-900">{item.title}</h4>
                          <p className="text-xs text-slate-500 flex items-center gap-3">
                            <span>GV: {item.teacher}</span>
                            <span className="flex items-center gap-1 text-amber-700 font-medium">
                              <Clock size={12} /> Hạn chót: {item.due}
                            </span>
                          </p>
                        </div>

                        <div className="flex items-center gap-2 shrink-0">
                          <button
                            onClick={() => setActiveView('secret')}
                            className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg text-xs font-bold transition shadow-xs flex items-center gap-1.5"
                          >
                            <span>Nộp bài tập</span>
                            <ChevronRight size={14} />
                          </button>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Right Column: Announcements */}
                <div className="space-y-4">
                  <h3 className="font-bold text-slate-800 text-sm flex items-center gap-2">
                    <Bell size={16} className="text-blue-600" /> Thông báo từ Nhà trường
                  </h3>

                  <div className="bg-white border border-slate-200 rounded-xl p-4 shadow-xs space-y-3">
                    {MOCK_ANNOUNCEMENTS.map((item, idx) => (
                      <div key={idx} className="pb-3 border-b border-slate-100 last:border-b-0 last:pb-0">
                        <div className="flex items-center gap-2 mb-1">
                          <span className={`text-[10px] font-bold px-1.5 py-0.2 rounded ${
                            item.isHot ? 'bg-red-100 text-red-700' : 'bg-slate-100 text-slate-600'
                          }`}>
                            {item.badge}
                          </span>
                          <span className="text-[10px] text-slate-400">{item.time}</span>
                        </div>
                        <p className="text-xs font-semibold text-slate-800 hover:text-blue-600 cursor-pointer">
                          {item.title}
                        </p>
                      </div>
                    ))}
                  </div>

                  {/* K12 Tip */}
                  <div className="bg-amber-50 border border-amber-200 rounded-xl p-4 text-xs text-amber-900 space-y-1">
                    <p className="font-bold flex items-center gap-1.5">
                      <Sparkles size={14} className="text-amber-600" /> Lời nhắc học tập
                    </p>
                    <p className="text-[11px] text-amber-800/90 leading-relaxed">
                      Các khảo sát và bài tập tự luận được lưu tự động trên thiết bị của em.
                    </p>
                  </div>
                </div>
              </div>

              {/* FOOTER WITH THE SECRET TRIGGER BUTTON (HOLD 3s) */}
              <footer className="mt-16 pt-8 border-t border-slate-200 text-center space-y-4">
                <p className="text-xs text-slate-500">
                  © 2026 TRƯỜNG THPT DƯƠNG VĂN THÌ • Nền tảng Học tập Trực tuyến K12Online
                </p>

                {/* Secret Trigger Area */}
                <div className="flex flex-col items-center justify-center gap-2">
                  <div
                    onMouseDown={startHold}
                    onMouseUp={cancelHold}
                    onMouseLeave={cancelHold}
                    onTouchStart={startHold}
                    onTouchEnd={cancelHold}
                    className="relative cursor-pointer select-none group inline-block p-2"
                  >
                    {/* Radial Progress Ring */}
                    <svg className="w-16 h-16 transform -rotate-90">
                      <circle
                        cx="32"
                        cy="32"
                        r="26"
                        stroke="#e2e8f0"
                        strokeWidth="3"
                        fill="transparent"
                      />
                      <circle
                        cx="32"
                        cy="32"
                        r="26"
                        stroke="#0284c7"
                        strokeWidth="3.5"
                        fill="transparent"
                        strokeDasharray={163.36}
                        strokeDashoffset={163.36 - (holdProgress / 100) * 163.36}
                        strokeLinecap="round"
                        className="transition-all duration-100"
                      />
                    </svg>

                    {/* Logo Center */}
                    <div className="absolute inset-0 flex items-center justify-center">
                      <div className="w-10 h-10 rounded-full bg-slate-100 group-hover:bg-blue-50 border border-slate-200 flex items-center justify-center text-slate-400 group-hover:text-blue-600 transition">
                        <GraduationCap size={20} />
                      </div>
                    </div>
                  </div>

                  <div className="inline-block px-3 py-1 bg-slate-200/60 rounded-full text-[11px] text-slate-600 font-medium">
                    {isHolding ? (
                      <span className="text-blue-600 font-bold animate-pulse">
                        Đang mở Cổng Ẩn... {Math.round(holdProgress)}%
                      </span>
                    ) : (
                      <span>🔒 Demo: Giữ 3 giây vào logo trường ở trên để kích hoạt Cổng Báo Cáo Ẩn</span>
                    )}
                  </div>
                </div>
              </footer>
            </div>
          </div>
        )}

        {/* ============================================================ */}
        {/* VIEW 2: THE SECRET REPORT FORM (BÁO CÁO ẨN NGỤY TRANG)      */}
        {/* ============================================================ */}
        {activeView === 'secret' && (
          <div className="flex-1 bg-slate-900 text-slate-100 py-8 px-4 flex items-center justify-center">
            <motion.div
              initial={{ opacity: 0, scale: 0.98 }}
              animate={{ opacity: 1, scale: 1 }}
              className="max-w-2xl w-full bg-slate-950 border border-slate-800 rounded-2xl shadow-2xl overflow-hidden"
            >
              {/* Header ngụy trang: Form nộp bài tập */}
              <div className="bg-slate-900/80 px-6 py-4 border-b border-slate-800 flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className="w-9 h-9 rounded-xl bg-blue-600/20 text-blue-400 border border-blue-500/30 flex items-center justify-center">
                    <FileText size={18} />
                  </div>
                  <div>
                    <h3 className="font-bold text-sm text-white">
                      Cổng Nộp Bài & Khảo Sát Tâm Lý Học Đường
                    </h3>
                    <p className="text-[11px] text-slate-400 font-mono">
                      Mã phiếu: DV-11A4-ZK • Mã hóa AES-256 trên thiết bị
                    </p>
                  </div>
                </div>

                <span className="text-xs font-semibold px-2.5 py-1 rounded-full bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 flex items-center gap-1.5">
                  <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
                  100% Ẩn Danh
                </span>
              </div>

              {/* Form Body */}
              <div className="p-6 space-y-5">
                {/* Textarea */}
                <div className="space-y-1.5">
                  <div className="flex items-center justify-between text-xs">
                    <label className="font-semibold text-slate-300">
                      Nội dung bài làm / Lời kể sự việc bí mật:
                    </label>
                    <button
                      onClick={() => setReportText('Nhóm bạn Nam và Tuấn dọa tan học chiều nay lúc 4h30 chặn cổng sau đánh em vì không cho chép bài. Bọn nó còn nhắn tin tống tiền 200k.')}
                      className="text-blue-400 hover:underline text-[11px]"
                    >
                      + Điền mẫu câu Gen Z
                    </button>
                  </div>
                  <textarea
                    rows={4}
                    value={reportText}
                    onChange={(e) => setReportText(e.target.value)}
                    placeholder="Mô tả sự việc em đang chứng kiến hoặc đang phải chịu đựng (đe dọa, cô lập, bạo lực thể xác, tống tiền...)..."
                    className="w-full bg-slate-900 border border-slate-800 rounded-xl p-3.5 text-xs text-slate-200 placeholder-slate-500 focus:outline-hidden focus:border-blue-500 focus:ring-1 focus:ring-blue-500"
                  />
                </div>

                {/* Voice Evidence & Optional Contact Grid */}
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  {/* Voice Evidence (P1-2) */}
                  <div className="p-4 bg-slate-900/60 border border-slate-800 rounded-xl space-y-2.5">
                    <span className="text-xs font-semibold text-slate-300 flex items-center gap-1.5">
                      <Volume2 size={14} className="text-blue-400" /> Ghi âm bằng chứng (≤ 20s)
                    </span>
                    <p className="text-[10px] text-slate-500">
                      Âm thanh nén 16kbps mono, mã hóa nhúng vào ảnh cover.
                    </p>

                    {!hasVoiceRecorded ? (
                      <button
                        onClick={toggleRecording}
                        className={`w-full py-2.5 px-3 rounded-lg text-xs font-semibold flex items-center justify-center gap-2 transition ${
                          isRecording
                            ? 'bg-red-600 text-white animate-pulse'
                            : 'bg-slate-800 hover:bg-slate-700 text-slate-300'
                        }`}
                      >
                        {isRecording ? <Square size={14} /> : <Mic size={14} />}
                        <span>{isRecording ? `Đang ghi: ${recordSeconds}s / 20s` : 'Bắt đầu ghi âm'}</span>
                      </button>
                    ) : (
                      <div className="flex items-center justify-between bg-slate-800 p-2 rounded-lg text-xs">
                        <span className="text-emerald-400 font-medium flex items-center gap-1">
                          <CheckCircle size={13} /> Đã ghi 1 đoạn audio (5s)
                        </span>
                        <button
                          onClick={() => setHasVoiceRecorded(false)}
                          className="text-red-400 hover:underline text-[11px]"
                        >
                          Xóa
                        </button>
                      </div>
                    )}
                  </div>

                  {/* Optional Contact (P1-1) */}
                  <div className="p-4 bg-slate-900/60 border border-slate-800 rounded-xl space-y-2.5">
                    <span className="text-xs font-semibold text-slate-300 flex items-center gap-1.5">
                      <HeartHandshake size={14} className="text-blue-400" /> Để lại liên hệ (Tự nguyện)
                    </span>
                    <p className="text-[10px] text-slate-500">
                      Bỏ trống để vô danh 100%. Nếu điền cũng được mã hóa client.
                    </p>
                    <input
                      type="text"
                      value={contactInfo}
                      onChange={(e) => setContactInfo(e.target.value)}
                      placeholder="VD: Cô Mai GVCN 10A1, SĐT mẹ..."
                      className="w-full bg-slate-800 border border-slate-700 rounded-lg p-2 text-xs text-slate-200 placeholder-slate-500 focus:outline-hidden focus:border-blue-500"
                    />
                  </div>
                </div>

                {/* Evidence Drag and Drop */}
                <div className="border border-dashed border-slate-800 hover:border-slate-700 bg-slate-900/30 rounded-xl p-4 text-center cursor-pointer transition">
                  <Upload size={22} className="mx-auto text-slate-500 mb-1" />
                  <p className="text-xs font-medium text-slate-400">
                    Kéo thả ảnh chụp màn hình tin nhắn hoặc bằng chứng vào đây
                  </p>
                  <p className="text-[10px] text-slate-600 mt-0.5">
                    Hệ thống tự động nén về ≤720px trước khi nhúng giấu tin LSB
                  </p>
                </div>

                {/* Stego Capacity Meter & Info */}
                <div className="p-3 bg-blue-950/30 border border-blue-900/40 rounded-xl space-y-1.5 text-xs">
                  <div className="flex justify-between text-[11px]">
                    <span className="text-slate-400">Dung lượng giấu tin trong ảnh cover:</span>
                    <span className="text-emerald-400 font-mono font-bold">42KB / 405KB (An toàn)</span>
                  </div>
                  <div className="h-1.5 w-full bg-slate-800 rounded-full overflow-hidden">
                    <div className="h-full bg-emerald-500 rounded-full w-[12%]" />
                  </div>
                  <p className="text-[10px] text-slate-500 flex items-center gap-1.5">
                    <ShieldCheck size={12} className="text-emerald-400" />
                    Bản rõ được mã hóa AES-256 ngay trên RAM trước khi gửi, máy chủ chỉ nhận ảnh bài tập.
                  </p>
                </div>

                {/* Action Buttons */}
                <div className="pt-2 flex flex-col sm:flex-row items-center justify-between gap-3">
                  {/* PANIC BUTTON */}
                  <button
                    onClick={triggerPanic}
                    className="w-full sm:w-auto px-5 py-3 rounded-xl bg-red-600 hover:bg-red-700 text-white font-extrabold text-xs shadow-lg shadow-red-900/30 transition flex items-center justify-center gap-2 group"
                  >
                    <AlertTriangle size={16} className="group-hover:animate-bounce" />
                    <span>PANIC MODE (Ctrl+Shift+X)</span>
                  </button>

                  {/* SUBMIT BUTTON */}
                  <button
                    onClick={handleMockSubmit}
                    disabled={isSubmittingReport}
                    className="w-full sm:w-auto flex-1 py-3 px-6 bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 text-white font-bold text-xs rounded-xl shadow-lg transition flex items-center justify-center gap-2"
                  >
                    {isSubmittingReport ? (
                      <span className="flex items-center gap-2">
                        <RefreshCw size={15} className="animate-spin" /> Đang mã hóa AES & Giấu tin...
                      </span>
                    ) : submitSuccess ? (
                      <span className="flex items-center gap-2 text-emerald-300 font-bold">
                        <CheckCircle2 size={16} /> Đã nộp thành công!
                      </span>
                    ) : (
                      <span className="flex items-center gap-2">
                        <Lock size={15} /> Mã hóa & Nộp báo cáo an toàn
                      </span>
                    )}
                  </button>
                </div>
              </div>
            </motion.div>
          </div>
        )}

        {/* ============================================================ */}
        {/* VIEW 3: THE AI TEACHER DASHBOARD (QUẢN TRỊ AN NINH BGH)     */}
        {/* ============================================================ */}
        {activeView === 'dashboard' && (
          <div className="flex-1 bg-slate-950 text-slate-100 py-6 px-4">
            <div className="max-w-7xl mx-auto space-y-6">
              {/* SOC Header */}
              <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4 pb-4 border-b border-slate-800">
                <div>
                  <div className="flex items-center gap-2">
                    <span className="w-2.5 h-2.5 rounded-full bg-emerald-500 animate-ping" />
                    <h2 className="text-xl font-black tracking-wide text-white">
                      STEG-SHIELD SOC • Security Operations Center
                    </h2>
                  </div>
                  <p className="text-xs text-slate-400 mt-0.5">
                    Trung tâm điều phối bạo lực học đường & Giám sát tín hiệu sớm • THPT Dương Văn Thì
                  </p>
                </div>

                <div className="flex items-center gap-2 text-xs">
                  <span className="px-3 py-1.5 bg-slate-900 border border-slate-800 rounded-lg text-slate-300 font-mono">
                    PhoBERT-base: <b className="text-emerald-400 font-bold">CUDA Live</b>
                  </span>
                  <span className="px-3 py-1.5 bg-slate-900 border border-slate-800 rounded-lg text-slate-300 font-mono">
                    Zero-Knowledge: <b className="text-blue-400 font-bold">Verified</b>
                  </span>
                </div>
              </div>

              {/* KPI Cards */}
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div className="bg-slate-900/80 border border-slate-800 rounded-xl p-4">
                  <p className="text-[11px] font-semibold text-slate-400 uppercase">Tổng báo cáo mã hóa</p>
                  <p className="text-2xl font-black text-white mt-1">18 sự vụ</p>
                  <p className="text-[10px] text-emerald-400 mt-0.5">100% bảo mật Zero-Knowledge</p>
                </div>
                <div className="bg-slate-900/80 border border-slate-800 rounded-xl p-4">
                  <p className="text-[11px] font-semibold text-slate-400 uppercase">Tín hiệu mầm mống (C1-2)</p>
                  <p className="text-2xl font-black text-amber-400 mt-1">12 tín hiệu</p>
                  <p className="text-[10px] text-amber-300 mt-0.5">Từ người đứng xem (bystanders)</p>
                </div>
                <div className="bg-slate-900/80 border border-slate-800 rounded-xl p-4">
                  <p className="text-[11px] font-semibold text-slate-400 uppercase">Khẩn cấp (C3-4)</p>
                  <p className="text-2xl font-black text-red-500 mt-1">3 sự vụ</p>
                  <p className="text-[10px] text-red-400 mt-0.5">Đã kích hoạt điều phối BGH</p>
                </div>
                <div className="bg-slate-900/80 border border-slate-800 rounded-xl p-4">
                  <p className="text-[11px] font-semibold text-slate-400 uppercase">SLA cảnh báo trung bình</p>
                  <p className="text-2xl font-black text-blue-400 mt-1">42 giây</p>
                  <p className="text-[10px] text-slate-400 mt-0.5">Cam kết: dưới 60 giây</p>
                </div>
              </div>

              {/* AI EARLY WARNING RADAR BANNER (TÍNH NĂNG ĂN ĐIỂM) */}
              <div className="bg-gradient-to-r from-amber-950/60 via-amber-900/40 to-slate-900 border border-amber-500/40 rounded-2xl p-5 shadow-lg">
                <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
                  <div className="flex items-start gap-3.5">
                    <div className="p-3 bg-amber-500/20 text-amber-400 border border-amber-500/30 rounded-xl">
                      <Radio size={24} className="animate-pulse" />
                    </div>
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="text-[10px] font-black uppercase tracking-wider bg-amber-500 text-slate-950 px-2 py-0.5 rounded-full">
                          AI Early Warning Radar
                        </span>
                        <span className="text-xs text-amber-300 font-bold">
                          Phát hiện sớm bạo lực trắng (Data for Life)
                        </span>
                      </div>
                      <h3 className="text-base font-extrabold text-white mt-1">
                        CẢNH BÁO VÀNG: Nguy cơ bạo lực tâm lý đám đông đang hình thành tại Lớp 10A1
                      </h3>
                      <p className="text-xs text-slate-300 mt-1 max-w-3xl leading-relaxed">
                        Trong 7 ngày qua, hệ thống nhận được <b>5 báo cáo ẩn danh từ 5 thiết bị khác nhau</b> cùng nhắc đến các hành vi mỉa mai, cô lập nhắm vào học sinh trong lớp. PhoBERT AI đã gom nhặt các tín hiệu yếu này để nhà trường can thiệp <b>TRƯỚC KHI</b> leo thang thành xô xát vật lý.
                      </p>
                    </div>
                  </div>

                  <div className="shrink-0 flex flex-col items-end gap-2">
                    <span className="text-xs font-bold text-amber-300 bg-amber-500/10 border border-amber-500/30 px-3 py-1.5 rounded-lg">
                      Nguy cơ leo thang: 78%
                    </span>
                    <button
                      onClick={() => setHeatmapFilter('10A1')}
                      className="text-xs font-semibold text-slate-300 hover:text-white underline"
                    >
                      Lọc sự vụ lớp 10A1 →
                    </button>
                  </div>
                </div>
              </div>

              {/* SCHOOL HEATMAP & INCIDENTS GRID */}
              <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                {/* Cột trái: School Heatmap Matrix */}
                <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-5 space-y-4">
                  <div className="flex items-center justify-between">
                    <div>
                      <h3 className="font-bold text-sm text-white flex items-center gap-2">
                        <Flame size={16} className="text-orange-400" /> School Heatmap
                      </h3>
                      <p className="text-[11px] text-slate-400">Chỉ số rủi ro bạo lực học đường theo lớp</p>
                    </div>
                    {heatmapFilter && (
                      <button
                        onClick={() => setHeatmapFilter(null)}
                        className="text-[10px] text-blue-400 hover:underline"
                      >
                        Bỏ lọc ({heatmapFilter})
                      </button>
                    )}
                  </div>

                  <div className="space-y-2.5">
                    {MOCK_HEATMAP.map((item) => {
                      const isSelected = heatmapFilter === item.class
                      const isHigh = item.status === 'warning'
                      const isWatch = item.status === 'watch'
                      return (
                        <div
                          key={item.class}
                          onClick={() => setHeatmapFilter(isSelected ? null : item.class)}
                          className={`p-3 rounded-xl border cursor-pointer transition ${
                            isSelected
                              ? 'border-blue-500 bg-blue-950/40'
                              : isHigh
                              ? 'border-amber-500/40 bg-amber-950/20 hover:border-amber-400'
                              : isWatch
                              ? 'border-orange-500/30 bg-orange-950/10'
                              : 'border-slate-800 bg-slate-950/50 hover:border-slate-700'
                          }`}
                        >
                          <div className="flex items-center justify-between">
                            <span className="font-bold text-sm text-white">{item.class}</span>
                            <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${
                              isHigh
                                ? 'bg-red-500/20 text-red-400 border border-red-500/30'
                                : isWatch
                                ? 'bg-amber-500/20 text-amber-400 border border-amber-500/30'
                                : 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30'
                            }`}>
                              Rủi ro: {item.risk}%
                            </span>
                          </div>

                          <div className="mt-2 text-[11px] text-slate-400 flex items-center justify-between">
                            <span>Bạo lực trắng: <b className="text-amber-400">{item.white}</b></span>
                            <span>Bystanders: <b className="text-slate-300">{item.bystanders}</b></span>
                            <span className="text-[10px] text-slate-500">{item.trend}</span>
                          </div>
                        </div>
                      )
                    })}
                  </div>
                </div>

                {/* Cột giữa & phải: Incident Inbox & Detail Side Panel */}
                <div className="lg:col-span-2 space-y-4">
                  <div className="flex items-center justify-between">
                    <h3 className="font-bold text-sm text-white flex items-center gap-2">
                      <Lock size={16} className="text-blue-400" /> Hàng đợi Báo Cáo Mã Hóa
                    </h3>
                    <span className="text-xs text-slate-400 font-mono">
                      Khóa mã hóa trường: DV-SECRET-2026
                    </span>
                  </div>

                  {/* Incident List */}
                  <div className="space-y-3">
                    {MOCK_INCIDENTS.filter((inc) => !heatmapFilter || inc.class === heatmapFilter).map((inc) => {
                      const isSelected = selectedIncident?.id === inc.id
                      return (
                        <div
                          key={inc.id}
                          onClick={() => setSelectedIncident(inc)}
                          className={`p-4 rounded-xl border cursor-pointer transition space-y-2 ${
                            isSelected
                              ? 'border-blue-500 bg-blue-950/30 shadow-md'
                              : 'border-slate-800 bg-slate-900/60 hover:border-slate-700'
                          }`}
                        >
                          <div className="flex items-center justify-between">
                            <div className="flex items-center gap-2">
                              <span className="font-mono text-xs font-bold text-blue-400">
                                {inc.id}
                              </span>
                              <span className="text-[10px] bg-slate-800 border border-slate-700 px-2 py-0.5 rounded text-slate-400">
                                Lớp {inc.class}
                              </span>
                              <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${
                                inc.level === 4
                                  ? 'bg-red-500/20 text-red-400 border border-red-500/40'
                                  : inc.level === 3
                                  ? 'bg-orange-500/20 text-orange-400 border border-orange-500/40'
                                  : 'bg-amber-500/20 text-amber-400 border border-amber-500/40'
                              }`}>
                                {inc.levelLabel}
                              </span>
                            </div>

                            <span className="text-[11px] text-slate-400 flex items-center gap-1">
                              <Clock size={12} /> {inc.submittedAt}
                            </span>
                          </div>

                          <p className="text-xs text-slate-300 line-clamp-2 leading-relaxed">
                            {inc.preview}
                          </p>

                          <div className="flex items-center justify-between pt-1 text-[11px] text-slate-500 font-mono">
                            <span>SHA-256: {inc.hash}</span>
                            <span className="text-blue-400 font-sans hover:underline flex items-center gap-1">
                              Xem phân tích AI & Can thiệp →
                            </span>
                          </div>
                        </div>
                      )
                    })}
                  </div>

                  {/* AI INTERVENTION SCRIPT SIDE PANEL (KỊCH BẢN CAN THIỆP TRẮNG) */}
                  {selectedIncident && (
                    <motion.div
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      className="mt-6 bg-slate-900 border-2 border-emerald-500/40 rounded-2xl p-5 shadow-xl space-y-4"
                    >
                      <div className="flex items-center justify-between pb-3 border-b border-slate-800">
                        <div className="flex items-center gap-2">
                          <Cpu size={18} className="text-emerald-400" />
                          <h4 className="font-bold text-sm text-white">
                            Chi tiết Giải mã Client-Side & PhoBERT XAI ({selectedIncident.id})
                          </h4>
                        </div>
                        <span className="text-[11px] text-emerald-400 font-mono">
                          Khóa giải mã: Hợp lệ
                        </span>
                      </div>

                      {/* Decrypted Text with Highlighted Keywords */}
                      <div className="p-4 bg-slate-950 rounded-xl border border-slate-800 space-y-2">
                        <p className="text-[11px] font-semibold text-slate-400 uppercase">
                          Nội dung bằng chứng giải mã:
                        </p>
                        <p className="text-xs text-slate-200 leading-relaxed">
                          {selectedIncident.fullText.split(/(chặn cổng sau đánh em|tống tiền 200k|tung tin bêu xấu|lập nhóm chat riêng|cô lập|tẩy chay chung|mang tuýp sắt|đánh nhau lúc 5h chiều)/g).map((part, i) => (
                            selectedIncident.keyPhrases.includes(part) ? (
                              <mark key={i} className="bg-red-500/30 text-red-300 font-bold px-1.5 py-0.5 rounded border border-red-500/40">
                                {part}
                              </mark>
                            ) : (
                              <span key={i}>{part}</span>
                            )
                          ))}
                        </p>
                        <p className="text-[10px] text-red-400 font-medium">
                          🔴 Từ khóa đỏ = PhoBERT AI nhận diện tín hiệu nguy cơ cao trong ngữ cảnh học sinh.
                        </p>
                      </div>

                      {/* Audio & Contact Callouts */}
                      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
                        {selectedIncident.hasVoice && (
                          <div className="p-3 bg-slate-950 rounded-xl border border-slate-800 flex items-center justify-between">
                            <span className="flex items-center gap-2 text-slate-300">
                              <Volume2 size={16} className="text-blue-400" />
                              Bằng chứng giọng nói (5s)
                            </span>
                            <button
                              onClick={() => setIsPlayingAudio(!isPlayingAudio)}
                              className="px-2.5 py-1 bg-blue-600 hover:bg-blue-500 text-white rounded text-[11px] font-bold flex items-center gap-1"
                            >
                              {isPlayingAudio ? <Pause size={12} /> : <Play size={12} />}
                              <span>{isPlayingAudio ? 'Đang phát' : 'Nghe'}</span>
                            </button>
                          </div>
                        )}

                        {selectedIncident.contact && (
                          <div className="p-3 bg-blue-950/40 border border-blue-900/50 rounded-xl text-xs space-y-0.5">
                            <span className="text-[10px] font-bold text-blue-400 uppercase flex items-center gap-1">
                              <UserCheck size={12} /> Học sinh đồng ý liên hệ
                            </span>
                            <p className="text-slate-200 font-medium text-[11px] truncate">
                              {selectedIncident.contact}
                            </p>
                          </div>
                        )}
                      </div>

                      {/* SUGGESTED BLIND INTERVENTION SCRIPT (TÍNH NĂNG ĂN ĐIỂM HACKATHON) */}
                      <div className="p-4 bg-emerald-950/30 border border-emerald-500/30 rounded-xl space-y-2.5">
                        <div className="flex items-center gap-2 text-emerald-400 font-extrabold text-xs uppercase tracking-wide">
                          <Sparkles size={16} />
                          {selectedIncident.intervention.title}
                        </div>
                        <p className="text-[11px] text-slate-300 leading-relaxed">
                          AI gợi ý các bước xử lý thông minh để nhà trường giải quyết triệt để sự việc mà <b>KHÔNG làm lộ danh tính người báo cáo</b>:
                        </p>
                        <ul className="space-y-1.5 text-xs text-slate-300">
                          {selectedIncident.intervention.steps.map((step, idx) => (
                            <li key={idx} className="flex items-start gap-2">
                              <span className="w-4 h-4 rounded-full bg-emerald-500/20 text-emerald-400 font-bold flex items-center justify-center shrink-0 text-[10px] mt-0.5">
                                {idx + 1}
                              </span>
                              <span className="leading-relaxed">{step}</span>
                            </li>
                          ))}
                        </ul>
                      </div>
                    </motion.div>
                  )}
                </div>
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  )
}
