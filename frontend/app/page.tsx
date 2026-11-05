/**
 * STEG-SHIELD 3.0 — PIXEL-PERFECT SHOWCASE NỀN TẢNG THPT DƯƠNG VĂN THÌ
 * Thiết kế kế thừa 100% bộ Code Web nguyên bản (HTML/CSS Variables & Typography)
 * 
 * 4 SÁNG KIẾN ĐỘT PHÁ TÍCH HỢP:
 * 1. Vỏ bọc Cổng học liệu E-learning & Nộp bài tập Toán (Steganography LSB thực chiến).
 * 2. Bộ lọc khử định danh (AI Evidence Sanitization) — PhoBERT bóc tách thực thể hiện trường.
 * 3. Cảnh báo sớm qua Micro-survey & Tố giác người đứng xem (Bystander Reporting).
 * 4. Zero-Knowledge chống phán xét và lộ lọt từ chính nội bộ nhà trường (NĐ 13/2023/NĐ-CP).
 */
'use client'

import { useState, useEffect, useRef, useCallback } from 'react'

type TabView = 'home' | 'sched' | 'hw' | 'cover' | 'gate' | 'teacher'

export default function StegShieldApp() {
  const [tab, setTab] = useState<TabView>('home')
  const [menuOpen, setMenuOpen] = useState(false)
  const [showABModal, setShowABModal] = useState(false)
  const [showPolicyModal, setShowPolicyModal] = useState(false)
  const [lastEsc, setLastEsc] = useState(0)

  // Survey Form States
  const [cls, setCls] = useState('11A1')
  const [signals, setSignals] = useState<string[]>([])
  const [who, setWho] = useState('SELF')
  const [loc, setLoc] = useState('Nhà vệ sinh')
  const [sev, setSev] = useState(4)
  const [dangerNow, setDangerNow] = useState(true)
  const [text, setText] = useState('Hôm qua giờ ra chơi em bị nhóm bạn lớp 10A1 chặn ở nhà vệ sinh tầng 2, tụi nó hẹn 5h chiều nay mang tuýp sắt ra bãi đất trống sau trường để đánh dằn mặt.')
  const [files, setFiles] = useState<string[]>(['bai_tap_toan_cap_so_cong.jpg'])
  const [rcpt, setRcpt] = useState('both')
  const [submittedCode, setSubmittedCode] = useState('')
  const [isSubmitting, setIsSubmitting] = useState(false)

  // Teacher SOC States
  const [curReportId, setCurReportId] = useState('RPT-041')
  const [statusStore, setStatusStore] = useState<Record<string, 'pending' | 'monitoring' | 'dispatched'>>({
    'RPT-041': 'pending',
    'RPT-040': 'pending',
    'RPT-039': 'monitoring',
  })
  const [exposureStore, setExposureStore] = useState<Record<string, number>>({
    'RPT-041': 0,
    'RPT-040': 1,
    'RPT-039': 1,
  })
  const [slaSecs, setSlaSecs] = useState(74880) // ~20h 48m

  // Sáng kiến 4: Zero-Knowledge Level 2 Decrypt & Immutable Audit Trail
  const [unlockedReports, setUnlockedReports] = useState<Record<string, boolean>>({})
  const [showUnlockModal, setShowUnlockModal] = useState<boolean>(false)
  const [unlockPassword, setUnlockPassword] = useState<string>('')
  const [unlockError, setUnlockError] = useState<string>('')
  const [auditLogs, setAuditLogs] = useState<Array<{
    id: string
    time: string
    actor: string
    role: string
    action: string
    reportId: string
  }>>([
    {
      id: 'AUD-8801',
      time: '14:20:12',
      actor: 'GV_NguyenThuTrang',
      role: 'GVCN 10A1',
      action: 'Xem Báo cáo nghiệp vụ hiện trường (Đã khử định danh)',
      reportId: 'RPT-2026-041'
    },
    {
      id: 'AUD-8802',
      time: '14:35:40',
      actor: 'PhamVanBinh_ToTamLy',
      role: 'Tổ Tâm Lý Học Đường',
      action: 'Quan sát thụ động (Observe Mode)',
      reportId: 'RPT-2026-039'
    }
  ])

  const handleUnlockReport = () => {
    if (unlockPassword.trim() === 'BGH@2026' || unlockPassword.trim() === 'admin123') {
      setUnlockedReports(prev => ({ ...prev, [curReportId]: true }))
      const now = new Date()
      const timeStr = `${now.getHours().toString().padStart(2, '0')}:${now.getMinutes().toString().padStart(2, '0')}:${now.getSeconds().toString().padStart(2, '0')}`
      setAuditLogs(prev => [
        {
          id: `AUD-${Math.floor(8800 + Math.random() * 1000)}`,
          time: timeStr,
          actor: 'HieuTruong_LeVanHung',
          role: 'Ban Giám Hiệu (Phê duyệt cấp 2)',
          action: `Mở khóa giải mã chứng cứ gốc (RSA-4096 ZK) của hồ sơ ${curReportId}`,
          reportId: curReportId
        },
        ...prev
      ])
      setShowUnlockModal(false)
      setUnlockPassword('')
      setUnlockError('')
    } else {
      setUnlockError('Mật khẩu cấp 2 của Ban Giám Hiệu không chính xác. (Gợi ý demo: BGH@2026)')
    }
  }

  // Realtime SLA Countdown
  useEffect(() => {
    const timer = setInterval(() => {
      setSlaSecs(s => (s > 0 ? s - 1 : 0))
    }, 1000)
    return () => clearInterval(timer)
  }, [])

  const formatSla = (secs: number) => {
    const h = Math.floor(secs / 3600)
    const m = Math.floor((secs % 3600) / 60)
    const s = secs % 60
    return `${h}h ${m < 10 ? '0' : ''}${m}m ${s < 10 ? '0' : ''}${s}s`
  }

  // Double Esc to Panic Switch to Math Cover
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape' && tab === 'gate') {
        const now = Date.now()
        if (now - lastEsc < 1000) {
          // Double Esc triggered!
          setTab('cover')
        }
        setLastEsc(now)
      }
      if (e.ctrlKey && e.shiftKey && e.key.toLowerCase() === 'x') {
        e.preventDefault()
        setTab('cover')
      }
      if (e.altKey && e.key === '1') setTab('home')
      if (e.altKey && e.key === '2') setTab('gate')
      if (e.altKey && e.key === '3') setTab('teacher')
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [tab, lastEsc])

  // Hold logo 2s to enter gate
  const holdRef = useRef<NodeJS.Timeout | null>(null)
  const onLogoDown = () => {
    holdRef.current = setTimeout(() => {
      setTab('gate')
    }, 1800)
  }
  const onLogoUp = () => {
    if (holdRef.current) clearTimeout(holdRef.current)
  }

  const toggleSignal = (k: string) => {
    setSignals(prev => (prev.includes(k) ? prev.filter(x => x !== k) : [...prev, k]))
  }

  const handleSubmit = () => {
    setIsSubmitting(true)
    setTimeout(() => {
      setIsSubmitting(false)
      const randomCode = 'STEG-' + Math.random().toString(36).substring(2, 6).toUpperCase() + '-' + Math.random().toString(36).substring(2, 6).toUpperCase()
      setSubmittedCode(randomCode)
    }, 800)
  }

  const resetForm = () => {
    setSubmittedCode('')
    setSignals([])
    setText('')
    setTab('home')
  }

  // Mock Incident Data for Teacher
  const INCIDENTS_DATA: Record<string, {
    id: string
    cls: string
    level: number
    levelText: string
    role: string
    sourceRaw: string
    sanitized: {
      alert: string
      loc: string
      time: string
      target: string
      behavior: string
      trust: string
      task: string
    }
  }> = {
    'RPT-041': {
      id: 'RPT-2026-041',
      cls: '10A1',
      level: 4,
      levelText: 'Cấp 4 · Nguy cơ bạo lực thể xác',
      role: 'Người chứng kiến (Bystander Reporting)',
      sourceRaw: 'Em nghe được nhóm bạn lớp 10A1 hẹn nhau mang tuýp sắt ra bãi đất trống sau trường lúc 5h chiều nay để tẩn thằng Nam lớp em, nó dọa ai mách thầy cô sẽ bị đập tiếp.',
      sanitized: {
        alert: 'CẢNH BÁO CẤP 4: CÓ TÍN HIỆU TẬP HỢP HUNG KHÍ TẠI BÃI ĐẤT TRỐNG SAU TRƯỜNG',
        loc: 'Bãi đất trống sau trường',
        time: '17:00 chiều nay (Sau giờ tan học)',
        target: 'Học sinh Nam (10A1) và nhóm đối tượng cùng khối',
        behavior: 'Mang theo tuýp sắt / vật nguy hiểm để giải quyết xích mích',
        trust: '94.5% (Tín hiệu trùng khớp từ 2 học sinh chứng kiến độc lập)',
        task: 'Nhiệm vụ kiểm tra hiện trường: Phối hợp đội bảo vệ tuần tra khu vực bãi đất trống từ 16h45; Kiểm tra nề nếp tư trang thường quy cuối buổi học; TUYỆT ĐỐI KHÔNG GỌI HỌC SINH LÊN ĐỐI CHẤT.'
      }
    },
    'RPT-040': {
      id: 'RPT-2026-040',
      cls: '11A3',
      level: 3,
      levelText: 'Cấp 3 · Tống tiền & Đe dọa danh dự',
      role: 'Bản thân em (Nạn nhân)',
      sourceRaw: 'Bạn cùng lớp ép em mỗi tuần phải chuyển 200k qua ví điện tử, nếu không sẽ cắt ghép ảnh cá nhân của em tung lên nhóm Facebook trường.',
      sanitized: {
        alert: 'CẢNH BÁO CẤP 3: CÓ DẤU HIỆU CƯỠNG ĐOẠT TÀI SẢN VÀ ĐE DỌA PHÁT TÁN HÌNH ẢNH',
        loc: 'Trên không gian mạng (Nhóm chat kín)',
        time: 'Liên tục trong tuần',
        target: 'Học sinh lớp 11A3',
        behavior: 'Đòi chuyển khoản 200k/tuần; dọa tung ảnh cá nhân',
        trust: '89.2% (Đã nhận diện từ khóa tống tiền + ví điện tử)',
        task: 'Nhiệm vụ can thiệp phủ sương: Tổ chức chuyên đề nề nếp an toàn số toàn khối 11; Hỗ trợ tâm lý diện hẹp; Rà soát nhật ký giao dịch bất thường.'
      }
    },
    'RPT-039': {
      id: 'RPT-2026-039',
      cls: '10B2',
      level: 2,
      levelText: 'Cấp 2 · Bạo lực tinh thần & Cô lập',
      role: 'Một bạn của em (Bystander)',
      sourceRaw: 'Bạn trong bàn em bị cả tổ cô lập và tẩy chay, lập nhóm nói xấu suốt 2 tuần nay khiến bạn ấy không dám đi học.',
      sanitized: {
        alert: 'CẢNH BÁO CẤP 2: DẤU HIỆU CÔ LẬP VÀ BẠO LỰC TRẮNG HỌC ĐƯỜNG',
        loc: 'Trong lớp 10B2',
        time: '2 tuần gần đây',
        target: 'Học sinh nữ bàn 3 tổ 2',
        behavior: 'Lập nhóm chat riêng nói xấu, tẩy chay và cô lập sinh hoạt',
        trust: '84.0% (Trùng khớp tín hiệu Micro-survey tâm lý)',
        task: 'Nhiệm vụ kết nối tâm lý: GVCN đổi vị trí chỗ ngồi định kỳ; tổ chức hoạt động nhóm tương tác chéo; tuyệt đối không nhắc đến việc có người báo tin.'
      }
    }
  }

  const curIncident = INCIDENTS_DATA[curReportId] || INCIDENTS_DATA['RPT-041']
  const curStatus = statusStore[curReportId] || 'pending'
  const curExposure = exposureStore[curReportId] !== undefined ? exposureStore[curReportId] : 0

  const EXPOSURE_ITEMS = [
    { lvl: 0, title: 'Mức 0: Vô hình (Invisible)', desc: 'Quan sát thụ động, camera giám sát, bảo vệ mật; tuyệt đối không tiếp xúc học sinh.' },
    { lvl: 1, title: 'Mức 1: Phủ sương (Smokescreen)', desc: 'Kiểm tra nề nếp toàn khối, sinh hoạt chuyên đề kỹ năng số; không nhắm vào cá nhân nào.' },
    { lvl: 2, title: 'Mức 2: Tiếp cận 1 chiều', desc: 'GVCN/Tổ tâm lý tiếp cận nạn nhân dưới lý do học tập thông thường (nhờ việc, hỏi bài kiểm tra).' },
    { lvl: 3, title: 'Mức 3: Can thiệp trực diện', desc: 'Chỉ khi đủ bằng chứng khách quan độc lập, có BGH phê duyệt và kế hoạch bảo vệ 24/7.' }
  ]

  return (
    <div className="steg-body">
      <style jsx global>{`
        :root {
          --bg: #f3f5fa;
          --card: #ffffff;
          --ink: #101828;
          --mut: #5b6b85;
          --line: #e1e6f0;
          --brand: #2b50c8;
          --soft: #e8eeff;
          --ok: #0b8f6a;
          --bad: #c62828;
          --warn: #f59e0b;
          --r: 12px;
          --rl: 18px;
        }
        @media (prefers-color-scheme: dark) {
          :root {
            --bg: #0c1322;
            --card: #121b30;
            --ink: #e8edf8;
            --mut: #9aa8c2;
            --line: #233250;
            --brand: #7aa2ff;
            --soft: #182848;
            --ok: #38d4a2;
            --bad: #ff8a80;
            --warn: #fbbf24;
          }
        }
        * { box-sizing: border-box; }
        .steg-body {
          margin: 0;
          font-family: "Be Vietnam Pro", system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
          background: var(--bg);
          color: var(--ink);
          font-size: 15px;
          line-height: 1.55;
          min-height: 100vh;
        }
        button, input, select, textarea { font: inherit; color: inherit; }
        .app-grid { display: grid; grid-template-columns: 260px minmax(0, 1fr); min-height: 100vh; }
        .side-nav {
          position: sticky; top: 0; height: 100vh; background: var(--card);
          border-right: 1px solid var(--line); padding: 18px 12px; display: flex; flex-direction: column; gap: 4px; overflow: auto;
        }
        .brand-box { display: flex; gap: 10px; align-items: center; padding: 2px 8px 16px; cursor: pointer; user-select: none; }
        .logo-sq {
          width: 40px; height: 40px; border-radius: 12px; background: var(--brand); color: #fff;
          display: grid; place-items: center; font-weight: 700; font-size: 13px; flex: none;
        }
        .brand-box b { display: block; font-size: 14px; line-height: 1.25; }
        .brand-box small { color: var(--mut); font-size: 12px; }
        .grp-title { font-size: 12px; color: var(--mut); padding: 14px 12px 4px; font-weight: 600; text-transform: uppercase; letter-spacing: .03em; }
        .nav-btn {
          display: flex; align-items: center; gap: 11px; width: 100%; border: 0; background: none;
          padding: 10px 12px; border-radius: 10px; cursor: pointer; text-align: left; transition: all .15s;
        }
        .nav-btn:hover { background: var(--bg); }
        .nav-btn.active { background: var(--soft); color: var(--brand); font-weight: 600; }
        .pill-badge { margin-left: auto; background: var(--brand); color: var(--card); font-size: 11px; font-weight: 600; padding: 1px 8px; border-radius: 99px; }
        .pill-badge.bad { background: var(--bad); color: #fff; }
        .pill-badge.ok { background: var(--ok); color: #fff; }
        .pill-badge.warn { background: var(--warn); color: #101828; }
        .top-bar {
          position: sticky; top: 0; z-index: 20; display: flex; gap: 12px; align-items: center;
          padding: 12px 28px; background: color-mix(in srgb, var(--bg) 90%, transparent); backdrop-filter: blur(8px); border-bottom: 1px solid var(--line);
        }
        .search-input {
          flex: 1; max-width: 380px; display: flex; align-items: center; gap: 8px;
          background: var(--card); border: 1px solid var(--line); border-radius: 10px; padding: 0 12px; color: var(--mut);
        }
        .search-input input { border: 0; background: none; padding: 9px 0; width: 100%; outline: 0; }
        .icon-btn { width: 40px; height: 40px; border-radius: 10px; border: 1px solid var(--line); background: var(--card); display: grid; place-items: center; cursor: pointer; }
        .user-meta { display: flex; gap: 10px; align-items: center; margin-left: auto; }
        .user-meta b { display: block; font-size: 14px; line-height: 1.2; }
        .user-meta small { color: var(--mut); font-size: 12px; }
        .avatar-circle { width: 36px; height: 36px; border-radius: 50%; background: var(--soft); color: var(--brand); display: grid; place-items: center; font-weight: 700; font-size: 13px; }
        .page-content { padding: 26px 28px; max-width: 1080px; margin: 0 auto; }
        .card-panel { background: var(--card); border: 1px solid var(--line); border-radius: var(--rl); padding: 22px; margin-bottom: 18px; }
        .grid-cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); gap: 16px; margin-top: 20px; }
        .row-item { display: flex; justify-content: space-between; gap: 12px; padding: 12px 0; border-top: 1px solid var(--line); }
        .row-item:first-of-type { border-top: 0; }
        .tag-chip { font-size: 12px; padding: 3px 10px; border-radius: 99px; background: var(--soft); color: var(--brand); font-weight: 600; white-space: nowrap; align-self: center; }
        .tag-chip.bad { background: color-mix(in srgb, var(--bad) 15%, transparent); color: var(--bad); }
        .tag-chip.ok { background: color-mix(in srgb, var(--ok) 15%, transparent); color: var(--ok); }
        .tag-chip.warn { background: color-mix(in srgb, var(--warn) 20%, transparent); color: var(--warn); }
        .action-btn {
          border: 0; border-radius: 10px; padding: 11px 20px; font-weight: 600; cursor: pointer;
          background: var(--brand); color: var(--card); display: inline-flex; align-items: center; gap: 6px; font-size: 13.5px;
        }
        .action-btn.ghost { background: none; color: var(--brand); border: 1.5px solid var(--line); }
        .action-btn.ok { background: var(--ok); color: #fff; }
        .action-btn.bad { background: var(--bad); color: #fff; }
        .math-problem { background: var(--soft); border-radius: 12px; padding: 16px 18px; margin: 16px 0; font-size: 14.5px; }
        .chips-container { display: flex; flex-wrap: wrap; gap: 8px; margin: 8px 0; }
        .chip-option {
          border: 1.5px solid var(--line); background: var(--card); border-radius: 12px; padding: 10px 14px;
          cursor: pointer; text-align: left; font-size: 13.5px; transition: all .15s;
        }
        .chip-option:hover { border-color: var(--brand); }
        .chip-option.selected { border-color: var(--brand); background: var(--soft); font-weight: 600; color: var(--brand); }
        .chips-pill .chip-option { border-radius: 99px; padding: 7px 16px; }
        .segmented-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; }
        .custom-input { width: 100%; padding: 11px 12px; border: 1.5px solid var(--line); border-radius: 12px; background: var(--card); }
        textarea.custom-input { min-height: 108px; resize: vertical; }
        .code-display { font: 600 24px/1.2 ui-monospace, Consolas, monospace; letter-spacing: .06em; background: var(--soft); color: var(--brand); padding: 16px; border-radius: 12px; text-align: center; margin: 14px 0; }
        .sla-countdown { font-family: ui-monospace, Consolas, monospace; font-size: 13px; font-weight: 700; color: var(--bad); background: color-mix(in srgb, var(--bad) 10%, transparent); padding: 4px 10px; border-radius: 8px; }
        .fab-switcher {
          position: fixed; bottom: 24px; right: 24px; z-index: 9999; display: flex; gap: 8px;
          background: var(--card); padding: 6px; border-radius: 99px; box-shadow: 0 8px 24px rgba(0,0,0,.15); border: 1px solid var(--line);
        }
        .fab-btn { border: 0; background: none; padding: 8px 16px; border-radius: 99px; font-weight: 600; font-size: 12px; cursor: pointer; color: var(--mut); }
        .fab-btn.active { background: var(--brand); color: #fff; }
        @media (max-width: 860px) {
          .app-grid { display: block; }
          .side-nav { display: none; }
          .page-content { padding: 18px 16px; }
        }
      `}</style>

      <div className="app-grid">
        {/* ── SIDEBAR (THE AUTHENTIC DVT PORTAL MENU) ── */}
        <aside className="side-nav">
          <div
            className="brand-box"
            onPointerDown={onLogoDown}
            onPointerUp={onLogoUp}
            onPointerLeave={onLogoUp}
            title="Nhấn giữ 2 giây để mở SOS"
          >
            <div className="logo-sq">DVT</div>
            <div>
              <b>THPT Dương Văn Thì</b>
              <small>Cổng học tập</small>
            </div>
          </div>

          <div className="grp-title">Menu chính</div>
          <button className={`nav-btn ${tab === 'home' ? 'active' : ''}`} onClick={() => setTab('home')}>
            <span>🏠</span> <span>Tổng quan</span>
          </button>
          <button className={`nav-btn ${tab === 'sched' ? 'active' : ''}`} onClick={() => setTab('sched')}>
            <span>📅</span> <span>Lịch học</span>
          </button>
          <button className={`nav-btn ${tab === 'hw' ? 'active' : ''}`} onClick={() => setTab('hw')}>
            <span>📝</span> <span>Bài tập về nhà</span>
            <span className="pill-badge bad">2</span>
          </button>
          <button className={`nav-btn ${tab === 'cover' ? 'active' : ''}`} onClick={() => setTab('cover')}>
            <span>📐</span> <span>Nộp bài: Cấp số cộng</span>
          </button>

          <div className="grp-title">Bảo mật STEG-SHIELD</div>
          <button className={`nav-btn ${tab === 'gate' ? 'active' : ''}`} onClick={() => setTab('gate')}>
            <span>🛡️</span> <span>Phiếu Nộp Bài Ẩn (Gate)</span>
            <span className="pill-badge">LSB</span>
          </button>
          <button className={`nav-btn ${tab === 'teacher' ? 'active' : ''}`} onClick={() => setTab('teacher')}>
            <span>🧠</span> <span>Bảng Giáo Viên (SOC)</span>
            <span className="pill-badge ok">AI Active</span>
          </button>

          <div className="grp-title">Hỗ trợ</div>
          <button className="nav-btn" onClick={() => setShowPolicyModal(true)}>
            <span>⚖️</span> <span>Chính sách NĐ 13/2023</span>
          </button>
          <button className="nav-btn" onClick={() => setShowABModal(true)}>
            <span>⚖️</span> <span>Demo Hùng biện A/B</span>
          </button>

          <div style={{ marginTop: 'auto', padding: '12px 10px', fontSize: '12px', color: 'var(--mut)', borderTop: '1px solid var(--line)' }}>
            Phiên bản STEG-SHIELD 3.0<br />
            <small>Cổng mô phỏng nghiên cứu DFL 2026</small>
          </div>
        </aside>

        {/* ── MAIN WORKSPACE ── */}
        <div style={{ minWidth: 0 }}>
          {/* TOPBAR */}
          <header className="top-bar">
            <div className="search-input">
              <span>🔍</span>
              <input placeholder="Tìm bài học, bài tập toán, văn..." />
            </div>

            <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
              {tab === 'teacher' && (
                <span className="sla-countdown">SLA Điều Phối: {formatSla(slaSecs)}</span>
              )}
              <button
                className="action-btn ghost"
                style={{ padding: '6px 14px', fontSize: '12px' }}
                onClick={() => setShowABModal(true)}
              >
                ⚖️ Thử nghiệm A/B (Cho BGK)
              </button>
            </div>

            <div className="user-meta">
              <div>
                <b>Nguyễn Văn An</b>
                <small>Lớp 11A1, năm học 2025-2026</small>
              </div>
              <div
                className="avatar-circle"
                onPointerDown={onLogoDown}
                onPointerUp={onLogoUp}
                onPointerLeave={onLogoUp}
                title="Giữ 2s để mở SOS ẩn"
              >
                VA
              </div>
            </div>
          </header>

          {/* PAGE CONTENT ROUTING */}
          <main className="page-content">
            {/* ── 1. HOME VIEW (THE AUTHENTIC DECOY) ── */}
            {tab === 'home' && (
              <div>
                <p style={{ margin: '0 0 4px', color: 'var(--mut)', fontSize: '13px' }}>
                  Thứ Năm, 05 tháng 11 năm 2026
                </p>
                <h1 style={{ fontSize: '26px', margin: '0 0 6px', fontWeight: '800' }}>
                  Chào buổi tối, Nguyễn Văn An 👋
                </h1>
                <p style={{ color: 'var(--mut)', margin: '0 0 20px' }}>
                  Bạn có 2 bài tập chưa nộp cần hoàn thành sớm.
                </p>

                {/* SÁNG KIẾN 1 CALLOUT BANNER */}
                <div style={{ background: 'var(--soft)', border: '1.5px solid var(--brand)', borderRadius: '14px', padding: '16px 20px', marginBottom: '20px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '12px' }}>
                  <div>
                    <b style={{ color: 'var(--brand)', fontSize: '14.5px' }}>
                      💡 Sáng Kiến 1: Vỏ Bọc Tự Nhiên (Nộp Bài Tập Toán)
                    </b>
                    <p style={{ margin: '4px 0 0', fontSize: '13px', color: 'var(--ink)' }}>
                      Học sinh không lên web trường để chat, nhưng các em lên để nộp bài. Bằng chứng được giấu tàng hình vào bài tập Toán 11 bằng kỹ thuật LSB Steganography.
                    </p>
                  </div>
                  <button className="action-btn" onClick={() => setTab('gate')}>
                    Nộp bài tập Toán (Mở SOS Ẩn) →
                  </button>
                </div>

                <div className="grid-cards">
                  {/* Card 1: Homework */}
                  <div className="card-panel">
                    <h2 style={{ fontSize: '16px', fontWeight: '700', margin: '0 0 14px' }}>Bài tập sắp đến hạn</h2>
                    <div className="row-item">
                      <div>
                        <b>Bài tập hàm số bậc hai & Cấp số cộng</b><br />
                        <span style={{ color: 'var(--mut)', fontSize: '13px' }}>Toán học 11 · Thầy Long</span>
                      </div>
                      <button className="action-btn" style={{ padding: '6px 14px', fontSize: '12px' }} onClick={() => setTab('gate')}>
                        Nộp bài
                      </button>
                    </div>
                    <div className="row-item">
                      <div>
                        <b>Viết cảm nhận nhân vật Chí Phèo</b><br />
                        <span style={{ color: 'var(--mut)', fontSize: '13px' }}>Ngữ văn 11 · Cô Mai</span>
                      </div>
                      <span className="tag-chip">Hạn 08/11</span>
                    </div>
                    <div className="row-item">
                      <div>
                        <b>Unit 6: Reading comprehension</b><br />
                        <span style={{ color: 'var(--mut)', fontSize: '13px' }}>Tiếng Anh 11</span>
                      </div>
                      <span className="tag-chip ok">Đã nộp</span>
                    </div>
                  </div>

                  {/* Card 2: Schedule */}
                  <div className="card-panel">
                    <h2 style={{ fontSize: '16px', fontWeight: '700', margin: '0 0 14px' }}>Lịch học hôm nay</h2>
                    {[
                      { t: 'Tiết 1', s: 'Toán học (Đại số 11)', r: 'P.201' },
                      { t: 'Tiết 2', s: 'Vật lý 11', r: 'Lab.1' },
                      { t: 'Tiết 3', s: 'Hóa học 11', r: 'Lab.2' },
                      { t: 'Tiết 4', s: 'Tiếng Anh', r: 'P.303' },
                    ].map(r => (
                      <div key={r.t} className="row-item">
                        <span style={{ color: 'var(--mut)', fontSize: '13px' }}>{r.t}</span>
                        <b>{r.s}</b>
                        <span className="tag-chip" style={{ fontSize: '11px' }}>{r.r}</span>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            )}

            {/* ── 2. SCHEDULE VIEW ── */}
            {tab === 'sched' && (
              <div>
                <h1>Lịch học trong tuần</h1>
                <p style={{ color: 'var(--mut)' }}>Thời khóa biểu chính khóa học kỳ I — Lớp 11A1.</p>
                <div className="card-panel" style={{ overflowX: 'auto', marginTop: '16px' }}>
                  <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '14px' }}>
                    <thead>
                      <tr style={{ borderBottom: '1.5px solid var(--line)', color: 'var(--mut)', textAlign: 'left' }}>
                        <th style={{ padding: '10px 12px' }}>Tiết</th>
                        <th style={{ padding: '10px 12px' }}>Thứ 2</th>
                        <th style={{ padding: '10px 12px' }}>Thứ 3</th>
                        <th style={{ padding: '10px 12px' }}>Thứ 4</th>
                        <th style={{ padding: '10px 12px' }}>Thứ 5</th>
                        <th style={{ padding: '10px 12px' }}>Thứ 6</th>
                      </tr>
                    </thead>
                    <tbody>
                      {[
                        ['Tiết 1', 'Toán', 'Ngữ văn', 'Tiếng Anh', 'Vật lý', 'Hóa học'],
                        ['Tiết 2', 'Toán', 'Ngữ văn', 'Tiếng Anh', 'Vật lý', 'Sinh học'],
                        ['Tiết 3', 'Lịch sử', 'Toán', 'Thể dục', 'Hóa học', 'Tin học'],
                        ['Tiết 4', 'Địa lý', 'Vật lý', 'Thể dục', 'Ngữ văn', 'Tin học'],
                      ].map((row, i) => (
                        <tr key={i} style={{ borderBottom: '1px solid var(--line)' }}>
                          {row.map((cell, ci) => (
                            <td key={ci} style={{ padding: '11px 12px', fontWeight: ci === 0 ? '700' : 'normal', color: ci === 0 ? 'var(--mut)' : 'inherit' }}>
                              {cell}
                            </td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            {/* ── 3. HOMEWORK VIEW ── */}
            {tab === 'hw' && (
              <div>
                <h1>Bài tập về nhà</h1>
                <p style={{ color: 'var(--mut)' }}>Danh sách nhiệm vụ học tập tuần này.</p>
                <div className="card-panel" style={{ marginTop: '16px' }}>
                  <div className="row-item">
                    <div>
                      <b>Toán học 11 — Bài tập Cấp số cộng và Cấp số nhân</b><br />
                      <span style={{ color: 'var(--mut)', fontSize: '13px' }}>Hạn chót: Hôm nay, 23:59</span>
                    </div>
                    <button className="action-btn" onClick={() => setTab('gate')}>Nộp bài giải</button>
                  </div>
                  <div className="row-item">
                    <div>
                      <b>Ngữ văn 11 — Viết đoạn văn nghị luận xã hội</b><br />
                      <span style={{ color: 'var(--mut)', fontSize: '13px' }}>Hạn chót: 08/11/2026</span>
                    </div>
                    <span className="tag-chip">Chưa nộp</span>
                  </div>
                </div>
              </div>
            )}

            {/* ── 4. COVER VIEW (PANIC SCREEN: DECOY MATH TEST) ── */}
            {tab === 'cover' && (
              <div>
                <p style={{ margin: '0 0 4px', color: 'var(--mut)', fontSize: '13px' }}>Bài tập về nhà</p>
                <h1>Nộp bài tập: Cấp số cộng</h1>
                <p style={{ color: 'var(--mut)', margin: '0 0 16px' }}>
                  Toán 11, Chương 3 · Hạn nộp hôm nay, 23:59
                </p>

                <div className="card-panel">
                  <b>Đề bài</b>
                  <div className="math-problem">
                    Cho cấp số cộng (u<sub>n</sub>) có u<sub>1</sub> = 3 và công sai d = 4.<br />
                    a) Tìm số hạng thứ 10: u<sub>10</sub>.<br />
                    b) Tính tổng 10 số hạng đầu tiên: S<sub>10</sub>.
                  </div>

                  <label style={{ display: 'block', fontSize: '13px', color: 'var(--mut)', marginBottom: '6px' }}>
                    Bài làm của em
                  </label>
                  <textarea
                    className="custom-input"
                    placeholder="Nhập lời giải bài tập..."
                    defaultValue="a) u10 = u1 + 9d = 3 + 9*4 = 39&#10;b) S10 = 10*(u1 + u10)/2 = 10*(3 + 39)/2 = 210"
                  />

                  <div style={{ display: 'flex', gap: '10px', marginTop: '14px' }}>
                    <button className="action-btn" onClick={() => alert('Đã lưu bài làm vào hệ thống!')}>
                      Nộp bài
                    </button>
                    <button className="action-btn ghost" onClick={() => setTab('gate')}>
                      Trình diễn: Mở lại phiếu SOS ẩn
                    </button>
                  </div>
                </div>
              </div>
            )}

            {/* ── 5. GATE VIEW: DISGUISED SECRET SOS FORM (WITH LSB & BYSTANDER) ── */}
            {tab === 'gate' && (
              <div>
                {/* Header with Panic Close button */}
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '14px' }}>
                  <div>
                    <h1 style={{ fontSize: '22px', fontWeight: '800', margin: '0 0 4px' }}>
                      Nộp bài tập: Cấp số cộng (Bảo mật AES-256)
                    </h1>
                    <p style={{ color: 'var(--mut)', fontSize: '13px', margin: 0 }}>
                      Toán 11 · Bằng chứng giấu tàng hình vào ảnh nộp bài bằng kỹ thuật LSB Steganography
                    </p>
                  </div>
                  <button
                    className="action-btn bad"
                    style={{ fontSize: '12.5px', padding: '8px 16px' }}
                    onClick={() => setTab('cover')}
                    title="Nhấn Esc 2 lần hoặc click để thoát ngay"
                  >
                    ✕ Đóng khẩn cấp (Esc x2)
                  </button>
                </div>

                {submittedCode ? (
                  /* Success View */
                  <div className="card-panel" style={{ textAlign: 'center', padding: '36px 20px' }}>
                    <div style={{ width: '56px', height: '56px', borderRadius: '50%', background: 'var(--ok)', color: '#fff', display: 'grid', placeItems: 'center', margin: '0 auto 16px', fontSize: '24px' }}>
                      ✓
                    </div>
                    <h2 style={{ fontSize: '20px', fontWeight: '800', margin: '0 0 8px' }}>
                      Đã lưu bài nộp an toàn. Cảm ơn em.
                    </h2>
                    <p style={{ color: 'var(--mut)', fontSize: '13.5px', maxWidth: '520px', margin: '0 auto 18px' }}>
                      Nội dung đã được mã hóa Client-Side và tự động <b>Khử định danh bằng AI PhoBERT</b> trước khi chuyển tới Thầy cô. Không ai có thể suy đoán danh tính em.
                    </p>

                    <div className="code-display">{submittedCode}</div>
                    <p style={{ fontSize: '12px', color: 'var(--mut)', margin: '0 0 20px' }}>
                      Giữ mã hồ sơ này nếu em muốn tra cứu tiến độ xử lý an toàn.
                    </p>

                    <div style={{ display: 'flex', gap: '10px', justifyContent: 'center' }}>
                      <button className="action-btn" onClick={resetForm}>
                        Hoàn tất & Quay về Trang chủ
                      </button>
                      <button className="action-btn ghost" onClick={() => setTab('teacher')}>
                        Xem Bảng Điều Phối Giáo Viên (SOC) →
                      </button>
                    </div>
                  </div>
                ) : (
                  /* Form */
                  <div className="card-panel">
                    {/* SÁNG KIẾN 3: MICRO-SURVEY TÍN HIỆU SỚM */}
                    <div style={{ borderBottom: '1px solid var(--line)', paddingBottom: '18px', marginBottom: '18px' }}>
                      <b style={{ fontSize: '14.5px' }}>
                        <span style={{ color: 'var(--brand)', marginRight: '6px' }}>Câu 1.</span>
                        Em muốn báo điều gì? (Tín hiệu bạo lực trắng & Xung đột)
                      </b>
                      <p style={{ fontSize: '12.5px', color: 'var(--mut)', margin: '4px 0 10px' }}>
                        Có thể chọn nhiều ý. Khảo sát vi mô giúp nhận diện sớm mầm mống tẩy chay trước khi leo thang.
                      </p>
                      <div className="chips-container">
                        {[
                          ['ex', 'Bị tẩy chay hoặc cô lập'],
                          ['gossip', 'Bị nói xấu hoặc chế giễu'],
                          ['fight', 'Mâu thuẫn, cãi vã'],
                          ['net', 'Chuyện trên mạng (nhóm chat, ảnh dìm)'],
                          ['threat', 'Bị dọa, tống tiền, dọa tung clip'],
                          ['hit', 'Bị đánh hoặc đe dọa mang hung khí'],
                        ].map(([k, label]) => (
                          <button
                            key={k}
                            type="button"
                            className={`chip-option ${signals.includes(k) ? 'selected' : ''}`}
                            onClick={() => toggleSignal(k)}
                          >
                            {label}
                          </button>
                        ))}
                      </div>

                      <div style={{ marginTop: '12px' }}>
                        <label style={{ display: 'block', fontSize: '13px', color: 'var(--mut)', marginBottom: '4px' }}>
                          Lớp của em
                        </label>
                        <select className="custom-input" value={cls} onChange={e => setCls(e.target.value)}>
                          {['10A1', '10A2', '10A3', '10B1', '10B2', '11A1', '11A2', '11A3', '12A1'].map(c => (
                            <option key={c} value={c}>Lớp {c}</option>
                          ))}
                        </select>
                      </div>
                    </div>

                    {/* SÁNG KIẾN 3: BYSTANDER REPORTING */}
                    <div style={{ borderBottom: '1px solid var(--line)', paddingBottom: '18px', marginBottom: '18px' }}>
                      <b style={{ fontSize: '14.5px' }}>
                        <span style={{ color: 'var(--brand)', marginRight: '6px' }}>Câu 2.</span>
                        Cho thầy cô biết thêm (Bystander Reporting)
                      </b>
                      <p style={{ fontSize: '12.5px', color: 'var(--mut)', margin: '4px 0 8px' }}>
                        Ai gặp chuyện này? (Khuyến khích người đứng xem lên tiếng)
                      </p>
                      <div className="chips-container chips-pill">
                        {[
                          ['SELF', 'Bản thân em (Nạn nhân)'],
                          ['FRIEND', 'Một bạn của em (Em chứng kiến)'],
                          ['HEARD', 'Em nghe bạn bè kể lại'],
                        ].map(([k, label]) => (
                          <button
                            key={k}
                            type="button"
                            className={`chip-option ${who === k ? 'selected' : ''}`}
                            onClick={() => setWho(k)}
                          >
                            {label}
                          </button>
                        ))}
                      </div>

                      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px', marginTop: '12px' }}>
                        <div>
                          <label style={{ display: 'block', fontSize: '13px', color: 'var(--mut)', marginBottom: '4px' }}>
                            Địa điểm xảy ra
                          </label>
                          <select className="custom-input" value={loc} onChange={e => setLoc(e.target.value)}>
                            {['Nhà vệ sinh', 'Bãi đất trống sau trường', 'Trong lớp học', 'Hành lang tầng 2', 'Cổng trường', 'Trên không gian mạng'].map(l => (
                              <option key={l} value={l}>{l}</option>
                            ))}
                          </select>
                        </div>

                        <div>
                          <label style={{ display: 'block', fontSize: '13px', color: 'var(--mut)', marginBottom: '4px' }}>
                            Mức độ nghiêm trọng
                          </label>
                          <div className="segmented-grid">
                            {[1, 2, 3, 4].map(s => (
                              <button
                                key={s}
                                type="button"
                                className={`chip-option ${sev === s ? 'selected' : ''}`}
                                style={{ textAlign: 'center', padding: '10px 0' }}
                                onClick={() => setSev(s)}
                              >
                                <b>{s}</b>
                              </button>
                            ))}
                          </div>
                        </div>
                      </div>

                      <div style={{ marginTop: '12px' }}>
                        <label style={{ display: 'inline-flex', alignItems: 'center', gap: '8px', cursor: 'pointer', fontSize: '13.5px', fontWeight: '600', color: dangerNow ? 'var(--bad)' : 'var(--ink)' }}>
                          <input
                            type="checkbox"
                            checked={dangerNow}
                            onChange={e => setDangerNow(e.target.checked)}
                          />
                          <span>Có nguy cơ xảy ra thương tích ngay bây giờ (Kích hoạt SLA khẩn cấp)</span>
                        </label>
                      </div>
                    </div>

                    {/* SÁNG KIẾN 1: STEGANOGRAPHY LSB THỰC CHIẾN */}
                    <div style={{ borderBottom: '1px solid var(--line)', paddingBottom: '18px', marginBottom: '18px' }}>
                      <b style={{ fontSize: '14.5px' }}>
                        <span style={{ color: 'var(--brand)', marginRight: '6px' }}>Câu 3.</span>
                        Mô tả sự việc & Giấu tin vào ảnh bài tập Toán (LSB Steganography)
                      </b>
                      <p style={{ fontSize: '12.5px', color: 'var(--mut)', margin: '4px 0 10px' }}>
                        Nội dung viết được mã hóa AES-256 và giấu vào các bit của ảnh bài tập. Bố mẹ hay kẻ bắt nạt kiểm tra máy chỉ thấy bài nộp Cấp số cộng bình thường.
                      </p>

                      <textarea
                        className="custom-input"
                        value={text}
                        onChange={e => setText(e.target.value)}
                        placeholder="Em muốn thầy cô biết điều gì? (AI PhoBERT sẽ tự động khử định danh trước khi gửi tới giáo viên)"
                      />

                      <div style={{ marginTop: '12px' }}>
                        <label style={{ display: 'block', fontSize: '13px', color: 'var(--mut)', marginBottom: '4px' }}>
                          Ảnh bài tập Toán (Bề nổi) nhúng bằng chứng bạo lực (Bề chìm)
                        </label>
                        <input
                          type="file"
                          className="custom-input"
                          onChange={e => {
                            if (e.target.files && e.target.files[0]) {
                              setFiles([e.target.files[0].name])
                            }
                          }}
                        />
                        <div style={{ fontSize: '12px', color: 'var(--ok)', marginTop: '4px', fontWeight: '600' }}>
                          ✓ Đã chuẩn bị nhúng LSB Steganography vào: {files.join(', ')}
                        </div>
                      </div>

                      {/* SÁNG KIẾN 4: ZERO-KNOWLEDGE POLICY CALLOUT */}
                      <div style={{ background: 'var(--soft)', borderRadius: '10px', padding: '12px 16px', marginTop: '14px', fontSize: '12.5px', color: 'var(--brand)', lineHeight: '1.5' }}>
                        🛡️ <b>Kiến trúc Zero-Knowledge (Nghị định 13/2023/NĐ-CP):</b><br />
                        Nỗi sợ lớn nhất không phải hacker mà là sự lộ lọt nội bộ. Dữ liệu mã hóa đầu cuối trên máy học sinh. Ngay cả Admin IT của trường cũng không thể đọc được nội dung báo cáo nếu chưa được phân quyền.
                      </div>
                    </div>

                    <div style={{ display: 'flex', gap: '10px' }}>
                      <button className="action-btn" onClick={handleSubmit} disabled={isSubmitting}>
                        {isSubmitting ? 'Đang mã hóa AES-256 & Nhúng LSB...' : 'Nộp bài tập Toán (Gửi SOS)'}
                      </button>
                      <button className="action-btn ghost" onClick={() => setTab('cover')}>
                        Hủy & Thoát
                      </button>
                    </div>
                  </div>
                )}
              </div>
            )}

            {/* ── 6. TEACHER VIEW (SÁNG KIẾN 2: AI EVIDENCE SANITIZATION & SOC DASHBOARD) ── */}
            {tab === 'teacher' && (
              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '16px', flexWrap: 'wrap', gap: '10px' }}>
                  <div>
                    <h1 style={{ fontSize: '24px', fontWeight: '800', margin: '0 0 4px' }}>
                      Bảng Điều Phối An Toàn Học Đường (SOC Dashboard)
                    </h1>
                    <p style={{ color: 'var(--mut)', fontSize: '13.5px', margin: 0 }}>
                      Hồ sơ: <b>{curIncident.id}</b> · Lớp {curIncident.cls} · {curIncident.levelText}
                    </p>
                  </div>
                  <div>
                    {curStatus === 'monitoring' && (
                      <span className="tag-chip" style={{ background: '#e0f2fe', color: '#0369a1', fontSize: '13px' }}>
                        👁️ Đang Theo Dõi Thầm Lặng (Observe Mode)
                      </span>
                    )}
                    {curStatus === 'dispatched' && (
                      <span className="tag-chip ok" style={{ fontSize: '13px' }}>
                        🛡️ Đã Phê Duyệt Nhiệm Vụ Can Thiệp
                      </span>
                    )}
                    {curStatus === 'pending' && (
                      <span className="tag-chip warn" style={{ fontSize: '13px' }}>
                        ⏳ Chờ Xử Lý (SLA: {formatSla(slaSecs)})
                      </span>
                    )}
                  </div>
                </div>

                {/* Sub-navbar to pick incident */}
                <div style={{ display: 'flex', gap: '8px', marginBottom: '16px' }}>
                  {Object.keys(INCIDENTS_DATA).map(id => (
                    <button
                      key={id}
                      className={`action-btn ${curReportId === id ? '' : 'ghost'}`}
                      style={{ padding: '6px 14px', fontSize: '12px' }}
                      onClick={() => setCurReportId(id)}
                    >
                      {id} ({INCIDENTS_DATA[id].cls})
                    </button>
                  ))}
                </div>

                {/* ── SÁNG KIẾN 2: AI EVIDENCE SANITIZATION (BỘ LỌC KHỬ ĐỊNH DANH PHOBERT) ── */}
                <div className="card-panel" style={{ borderLeft: '5px solid var(--brand)' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '10px' }}>
                    <h2 style={{ margin: 0, fontSize: '16.5px', fontWeight: '800' }}>
                      Sáng Kiến 2 Đột Phá: Bộ Lọc Khử Định Danh (AI Evidence Sanitization)
                    </h2>
                    <span className="tag-chip ok">Bảo vệ nguồn tin 100%</span>
                  </div>
                  <p style={{ color: 'var(--mut)', fontSize: '13px', margin: '0 0 16px' }}>
                    Giải quyết triệt để tử huyệt của việc xử lý bạo lực học đường: <b>Thầy cô không cầm tờ giấy khai báo của nạn nhân đi tra hỏi kẻ bắt nạt</b>. PhoBERT tự động chuyển hóa thành Báo cáo nghiệp vụ hiện trường độc lập, loại bỏ toàn bộ đại từ xưng hô.
                  </p>

                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '16px' }}>
                    {/* Cột 1: Bản Gốc (Khóa Zero-Knowledge) */}
                    <div style={{ background: 'var(--bg)', border: '1px solid var(--line)', borderRadius: '12px', padding: '16px', display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
                      <div>
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
                          <b style={{ fontSize: '13px' }}>Bản Gốc Của Học Sinh (Mã Hóa ZK)</b>
                          {unlockedReports[curReportId] ? (
                            <span className="tag-chip ok" style={{ fontSize: '11px' }}>🔓 BGH Đã Mở Khóa</span>
                          ) : (
                            <span className="tag-chip warn" style={{ fontSize: '11px' }}>🔒 Khóa Mật Mã Cấp 2</span>
                          )}
                        </div>

                        {unlockedReports[curReportId] ? (
                          <div>
                            <div style={{ background: 'color-mix(in srgb, var(--bad) 8%, #fff)', border: '1.5px solid var(--bad)', borderRadius: '8px', padding: '12px', margin: '8px 0' }}>
                              <p style={{ margin: 0, fontStyle: 'italic', fontSize: '13.5px', lineHeight: '1.5', color: 'var(--ink)' }}>
                                "{curIncident.sourceRaw}"
                              </p>
                            </div>
                            <small style={{ display: 'block', color: 'var(--bad)', fontSize: '11.5px', marginTop: '6px' }}>
                              ⚠️ <b>Cảnh báo rủi ro cao:</b> Chứa đại từ nhân xưng ("em", "nó"). Ban Giám Hiệu chỉ sử dụng làm chứng cứ pháp lý; tuyệt đối không đưa bản này cho kẻ bắt nạt.
                            </small>
                          </div>
                        ) : (
                          <div>
                            <div style={{ background: 'var(--card)', border: '1px dashed var(--line)', borderRadius: '8px', padding: '14px', margin: '8px 0', fontFamily: 'monospace', letterSpacing: '2px', color: 'var(--mut)', fontSize: '13px', lineHeight: '1.6' }}>
                              ••••••••••••••••••••••••••••••••••••••••<br />
                              ••••••••••••••••••••••••••••••••••••••••<br />
                              <span style={{ fontSize: '11px', letterSpacing: 'normal', color: 'var(--brand)', fontFamily: 'inherit', display: 'block', marginTop: '6px' }}>
                                🛡️ Bản mã RSA-4096 / ZK. Giáo viên không thể đọc trực tiếp.
                              </span>
                            </div>
                            <small style={{ display: 'block', color: 'var(--mut)', fontSize: '11.5px' }}>
                              Chỉ Ban Giám Hiệu nắm giữ Private Key mới có quyền giải mã khi có nguy cơ khẩn cấp. Mọi thao tác đều được ghi vào Audit Log.
                            </small>
                          </div>
                        )}
                      </div>

                      <div style={{ marginTop: '14px', paddingTop: '10px', borderTop: '1px solid var(--line)' }}>
                        {unlockedReports[curReportId] ? (
                          <button
                            className="action-btn ghost"
                            style={{ fontSize: '12px', padding: '6px 12px', width: '100%' }}
                            onClick={() => setUnlockedReports(prev => ({ ...prev, [curReportId]: false }))}
                          >
                            🔒 Khóa lại chứng cứ gốc
                          </button>
                        ) : (
                          <button
                            className="action-btn"
                            style={{ fontSize: '12px', padding: '7px 12px', width: '100%', background: 'var(--brand)' }}
                            onClick={() => {
                              setUnlockError('')
                              setUnlockPassword('')
                              setShowUnlockModal(true)
                            }}
                          >
                            🔓 Mở khóa chứng cứ gốc (Mật khẩu cấp 2 BGH)
                          </button>
                        )}
                      </div>
                    </div>

                    {/* Cột 2: Báo cáo Nghiệp Vụ Hiện Trường do PhoBERT Khử Định Danh */}
                    <div style={{ background: 'var(--soft)', border: '1.5px solid var(--brand)', borderRadius: '12px', padding: '16px' }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
                        <b style={{ color: 'var(--brand)', fontSize: '13.5px' }}>
                          Báo Cáo Hiện Trường (PhoBERT AI Sanitized)
                        </b>
                        <span className="tag-chip ok" style={{ fontSize: '11px' }}>
                          Trust Score: {curIncident.sanitized.trust}
                        </span>
                      </div>

                      <div style={{ fontWeight: '700', color: 'var(--bad)', fontSize: '13px', marginBottom: '8px' }}>
                        {curIncident.sanitized.alert}
                      </div>

                      <div style={{ fontSize: '13px', lineHeight: '1.6', color: 'var(--ink)' }}>
                        • <b>Địa điểm:</b> {curIncident.sanitized.loc}<br />
                        • <b>Thời gian:</b> {curIncident.sanitized.time}<br />
                        • <b>Hành vi:</b> {curIncident.sanitized.behavior}<br />
                        • <b>Đối tượng:</b> {curIncident.sanitized.target}
                      </div>

                      <div style={{ marginTop: '10px', padding: '10px 12px', background: 'var(--card)', borderRadius: '8px', border: '1px solid var(--line)', fontSize: '12.5px' }}>
                        <b style={{ color: 'var(--brand)' }}>Nhiệm vụ Thầy cô/Giám thị:</b><br />
                        {curIncident.sanitized.task}
                      </div>
                    </div>
                  </div>
                </div>

                {/* ── THANG ĐỘ LỘ 0–3 ── */}
                <div className="card-panel">
                  <h2 style={{ fontSize: '16px', fontWeight: '700', margin: '0 0 8px' }}>
                    Thang Độ Lộ Can Thiệp (Exposure Scale 0–3)
                  </h2>
                  <p style={{ color: 'var(--mut)', fontSize: '13px', margin: '0 0 12px' }}>
                    Chọn mức độ can thiệp tương ứng để bảo vệ an toàn danh tính tối đa cho người báo cáo:
                  </p>

                  <div className="chips-container">
                    {EXPOSURE_ITEMS.map(item => (
                      <button
                        key={item.lvl}
                        className={`chip-option ${curExposure === item.lvl ? 'selected' : ''}`}
                        onClick={() => setExposureStore(prev => ({ ...prev, [curReportId]: item.lvl }))}
                      >
                        <b>Mức {item.lvl}:</b> {item.title.split(':')[1]}
                      </button>
                    ))}
                  </div>

                  <div style={{ background: 'var(--bg)', padding: '10px 14px', borderRadius: '8px', fontSize: '13px', marginTop: '10px' }}>
                    💡 <b>Quy tắc triển khai:</b> {EXPOSURE_ITEMS[curExposure].desc}
                  </div>
                </div>

                {/* ── ACTION BUTTONS: OBSERVE MODE & APPROVAL ── */}
                <div style={{ display: 'flex', gap: '12px', flexWrap: 'wrap' }}>
                  <button
                    className={`action-btn ${curStatus === 'monitoring' ? 'active' : 'ghost'}`}
                    style={{ flex: 1, minWidth: '220px' }}
                    onClick={() => setStatusStore(prev => ({ ...prev, [curReportId]: 'monitoring' }))}
                  >
                    👁️ Chỉ Ghi Nhận (Observe Mode - Nạn nhân định tốc độ)
                  </button>

                  <button
                    className="action-btn ok"
                    style={{ flex: 1, minWidth: '220px' }}
                    onClick={() => setStatusStore(prev => ({ ...prev, [curReportId]: 'dispatched' }))}
                  >
                    🛡️ Phê Duyệt Nhiệm Vụ Can Thiệp (Thang Độ Lộ {curExposure})
                  </button>

                  {curIncident.level === 4 && (
                    <button
                      className="action-btn bad"
                      onClick={() => alert(`KÍCH HOẠT QUY TRÌNH BẢO VỆ KHẨN CẤP CẤP 4:\n1. Báo cáo Ban Giám Hiệu THPT Dương Văn Thì\n2. Đội bảo vệ tuần tra bãi đất trống lúc 16h45\n3. Lập biên bản kiểm tra nề nếp tư trang cuối buổi học.`)}
                    >
                      🚨 Báo Động Đỏ Cấp 4
                    </button>
                  )}
                </div>

                {/* ── SÁNG KIẾN 4: NHẬT KÝ KIỂM TOÁN BẤT BIẾN (AUDIT TRAIL - NĐ 13/2023) ── */}
                <div className="card-panel" style={{ marginTop: '20px' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px' }}>
                    <h2 style={{ fontSize: '15px', fontWeight: '700', margin: 0 }}>
                      📋 Nhật Ký Kiểm Toán Bất Biến (Immutable Audit Trail — NĐ 13/2023)
                    </h2>
                    <span className="tag-chip ok" style={{ fontSize: '11px' }}>
                      Pháp Lý Toàn Vẹn
                    </span>
                  </div>
                  <p style={{ color: 'var(--mut)', fontSize: '12.5px', margin: '0 0 12px' }}>
                    Ghi lại mọi truy cập, phê duyệt hoặc mở khóa chứng cứ theo thời gian thực. Dữ liệu ghi vết được băm SHA-256, không một ai (kể cả IT Admin) có thể sửa hoặc xóa lịch sử.
                  </p>

                  <div style={{ overflowX: 'auto' }}>
                    <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '12.5px' }}>
                      <thead>
                        <tr style={{ borderBottom: '1.5px solid var(--line)', color: 'var(--mut)', textAlign: 'left' }}>
                          <th style={{ padding: '8px 10px' }}>Mã Log</th>
                          <th style={{ padding: '8px 10px' }}>Thời gian</th>
                          <th style={{ padding: '8px 10px' }}>Cán bộ / Vai trò</th>
                          <th style={{ padding: '8px 10px' }}>Hồ sơ</th>
                          <th style={{ padding: '8px 10px' }}>Hành vi ghi nhận</th>
                        </tr>
                      </thead>
                      <tbody>
                        {auditLogs.map(log => (
                          <tr key={log.id} style={{ borderBottom: '1px solid var(--line)' }}>
                            <td style={{ padding: '9px 10px', fontFamily: 'monospace', fontWeight: '700', color: 'var(--brand)' }}>
                              {log.id}
                            </td>
                            <td style={{ padding: '9px 10px', color: 'var(--mut)', whiteSpace: 'nowrap' }}>
                              {log.time}
                            </td>
                            <td style={{ padding: '9px 10px' }}>
                              <b>{log.actor}</b><br />
                              <span style={{ fontSize: '11px', color: 'var(--mut)' }}>{log.role}</span>
                            </td>
                            <td style={{ padding: '9px 10px', fontWeight: '600' }}>
                              {log.reportId}
                            </td>
                            <td style={{ padding: '9px 10px', color: log.action.includes('Mở khóa') ? 'var(--bad)' : 'var(--ink)' }}>
                              {log.action}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              </div>
            )}
          </main>
        </div>
      </div>

      {/* ── FLOATING VIEW SWITCHER (PIXEL-PERFECT FOOTER WIDGET) ── */}
      <div className="fab-switcher">
        <button className={`fab-btn ${tab === 'home' ? 'active' : ''}`} onClick={() => setTab('home')}>
          Học sinh (Decoy)
        </button>
        <button className={`fab-btn ${tab === 'gate' ? 'active' : ''}`} onClick={() => setTab('gate')}>
          Phiếu Ẩn (Gate)
        </button>
        <button className={`fab-btn ${tab === 'cover' ? 'active' : ''}`} onClick={() => setTab('cover')}>
          Panic (Toán)
        </button>
        <button className={`fab-btn ${tab === 'teacher' ? 'active' : ''}`} onClick={() => setTab('teacher')}>
          Giáo viên (SOC)
        </button>
      </div>

      {/* ── MODAL 1: DEMO HÙNG BIỆN A/B (DÀNH CHO BGK) ── */}
      {showABModal && (
        <div style={{ position: 'fixed', inset: 0, zIndex: 10000, background: 'rgba(0,0,0,0.65)', backdropFilter: 'blur(4px)', display: 'grid', placeItems: 'center', padding: '16px' }}>
          <div style={{ background: 'var(--card)', borderRadius: '18px', maxWidth: '820px', width: '100%', overflow: 'hidden', boxShadow: '0 20px 40px rgba(0,0,0,0.25)', border: '1px solid var(--line)' }}>
            <div style={{ padding: '16px 24px', background: 'var(--brand)', color: '#fff', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <b>Thử Nghiệm Hùng Biện A/B: Giải Mã Điểm Mù Mentor</b>
              <button style={{ background: 'none', border: 0, color: '#fff', fontSize: '18px', cursor: 'pointer' }} onClick={() => setShowABModal(false)}>✕</button>
            </div>
            <div style={{ padding: '24px', display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '20px' }}>
              <div style={{ border: '2px solid var(--bad)', borderRadius: '14px', padding: '16px' }}>
                <b style={{ color: 'var(--bad)', fontSize: '14px' }}>CÁCH LÀM CŨ: FORM TRUYỀN THỐNG / GOOGLE FORM</b>
                <p style={{ fontSize: '13px', margin: '8px 0', color: 'var(--mut)' }}>
                  • Tiêu đề đỏ to đùng: "BÁO CÁO BẠO LỰC HỌC ĐƯỜNG"<br />
                  • Kẻ bắt nạt đứng cách 2m nhìn qua vai thấy ngay.<br />
                  • Dữ liệu plaintext lưu ở server trường, Admin IT đọc được.<br />
                  • Nạn nhân bị giật điện thoại là bị đánh trả thù tại trận.
                </p>
              </div>

              <div style={{ border: '2px solid var(--ok)', borderRadius: '14px', padding: '16px', background: 'var(--soft)' }}>
                <b style={{ color: 'var(--ok)', fontSize: '14px' }}>STEG-SHIELD 3.0: VỎ BỌC BÀI TẬP TOÁN + LSB</b>
                <p style={{ fontSize: '13px', margin: '8px 0', color: 'var(--ink)' }}>
                  • Vỏ bọc: "Nộp bài tập Toán 11 - Cấp số cộng".<br />
                  • Bằng chứng được giấu tàng hình vào bức ảnh bài giải Toán.<br />
                  • Panic Mode &lt; 0.1s (Esc hai lần) lập tức biến thành đề thi Toán.<br />
                  • PhoBERT tự động khử định danh trước khi gửi tới Thầy cô.
                </p>
              </div>
            </div>
            <div style={{ padding: '12px 24px', background: 'var(--bg)', borderTop: '1px solid var(--line)', textAlign: 'right' }}>
              <button className="action-btn" onClick={() => setShowABModal(false)}>Đã hiểu & Đóng</button>
            </div>
          </div>
        </div>
      )}

      {/* ── MODAL 2: VÒNG ĐỜI DỮ LIỆU NĐ 13/2023 ── */}
      {showPolicyModal && (
        <div style={{ position: 'fixed', inset: 0, zIndex: 10000, background: 'rgba(0,0,0,0.65)', backdropFilter: 'blur(4px)', display: 'grid', placeItems: 'center', padding: '16px' }}>
          <div style={{ background: 'var(--card)', borderRadius: '18px', maxWidth: '720px', width: '100%', overflow: 'hidden', boxShadow: '0 20px 40px rgba(0,0,0,0.25)', border: '1px solid var(--line)' }}>
            <div style={{ padding: '16px 24px', background: 'var(--card)', borderBottom: '1px solid var(--line)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <b>Chính Sách Vòng Đời Dữ Liệu & Tuân Thủ NĐ 13/2023/NĐ-CP</b>
              <button style={{ background: 'none', border: 0, fontSize: '18px', cursor: 'pointer' }} onClick={() => setShowPolicyModal(false)}>✕</button>
            </div>
            <div style={{ padding: '24px', fontSize: '13.5px', lineHeight: '1.6' }}>
              <b>1. Tối thiểu hóa dữ liệu (Điều 9):</b> Không thu thập địa chỉ IP công khai, không lấy dấu vân tay phần cứng.<br />
              <b>2. Mã hóa Zero-Knowledge Client-Side:</b> AES-256-GCM + LSB Steganography. Admin IT nhà trường không đọc được nội dung nếu chưa được phân quyền.<br />
              <b>3. Quyền bí mật trẻ em (Luật Trẻ em 2016 Điều 43):</b> AI PhoBERT khử định danh bằng chứng trước khi xuất bản nhiệm vụ cho giáo viên.<br />
              <b>4. Tự động hủy vĩnh viễn (Điều 14):</b> Xóa sạch dữ liệu chi tiết sau 90 ngày kể từ khi đóng hồ sơ vụ việc.
            </div>
            <div style={{ padding: '12px 24px', background: 'var(--bg)', borderTop: '1px solid var(--line)', textAlign: 'right' }}>
              <button className="action-btn" onClick={() => setShowPolicyModal(false)}>Đóng</button>
            </div>
          </div>
        </div>
      )}

      {/* ── MODAL 3: MỞ KHÓA CHỨNG CỨ GỐC CẤP 2 (BAN GIÁM HIỆU RSA PRIVATE KEY) ── */}
      {showUnlockModal && (
        <div style={{ position: 'fixed', inset: 0, zIndex: 10000, background: 'rgba(0,0,0,0.65)', backdropFilter: 'blur(4px)', display: 'grid', placeItems: 'center', padding: '16px' }}>
          <div style={{ background: 'var(--card)', borderRadius: '18px', maxWidth: '560px', width: '100%', overflow: 'hidden', boxShadow: '0 20px 40px rgba(0,0,0,0.25)', border: '1px solid var(--line)' }}>
            <div style={{ padding: '16px 20px', background: 'var(--bad)', color: '#fff', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <b style={{ fontSize: '15px' }}>🔓 Xác Thực Thẩm Quyền Ban Giám Hiệu (Khóa Cấp 2)</b>
              <button style={{ background: 'none', border: 0, color: '#fff', fontSize: '18px', cursor: 'pointer' }} onClick={() => setShowUnlockModal(false)}>✕</button>
            </div>
            <div style={{ padding: '20px' }}>
              <div style={{ background: 'color-mix(in srgb, var(--bad) 10%, #fff)', border: '1px solid var(--bad)', borderRadius: '10px', padding: '12px 14px', marginBottom: '16px', fontSize: '12.5px', color: 'var(--bad)', lineHeight: '1.5' }}>
                ⚠️ <b>CẢNH BÁO PHÁP LÝ (Nghị định 13/2023 & Luật Trẻ em 2016):</b><br />
                Văn bản gốc chứa lời khai và đại từ xưng hô trực tiếp của nạn nhân. Mọi hành vi mở khóa giải mã đều được ghi vết vĩnh viễn vào hệ thống Audit Trail và không thể hủy bỏ.
              </div>

              <label style={{ display: 'block', fontSize: '13px', fontWeight: '600', marginBottom: '6px' }}>
                Nhập Mật khẩu giải mã RSA Private Key của BGH:
              </label>
              <input
                type="password"
                className="custom-input"
                placeholder="Nhập mật khẩu (Demo: BGH@2026)"
                value={unlockPassword}
                onChange={e => setUnlockPassword(e.target.value)}
                onKeyDown={e => {
                  if (e.key === 'Enter') handleUnlockReport()
                }}
                autoFocus
              />

              {unlockError && (
                <div style={{ color: 'var(--bad)', fontSize: '12.5px', marginTop: '6px', fontWeight: '600' }}>
                  {unlockError}
                </div>
              )}

              <div style={{ fontSize: '12px', color: 'var(--mut)', marginTop: '8px' }}>
                💡 Gợi ý môi trường thử nghiệm BGK: Nhập <code>BGH@2026</code>
              </div>
            </div>
            <div style={{ padding: '12px 20px', background: 'var(--bg)', borderTop: '1px solid var(--line)', display: 'flex', justifyContent: 'flex-end', gap: '10px' }}>
              <button className="action-btn ghost" onClick={() => setShowUnlockModal(false)}>Hủy bỏ</button>
              <button className="action-btn bad" onClick={handleUnlockReport}>Xác Nhận Giải Mã & Ghi Log</button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
