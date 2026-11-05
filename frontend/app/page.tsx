/**
 * STEG-SHIELD 3.0 — PIXEL-PERFECT K12ONLINE MASTER SHOWCASE
 * Hackathon Finalist Presentation: Data for Life 2026 (Top 30)
 *
 * Integrated Capabilities:
 * - View 1: K12Online Student Dashboard (The Decoy) + A/B Pitch Comparison Modal + Pilot Stats
 * - View 2: Steg-Shield Secret Report Form (Inside K12Online illusion) + Voice 20s + Panic Mode
 * - View 3: AI Teacher SOC Dashboard (Dark Mode) + Observe Mode + Exposure Scale 0-3 +
 *           3-Tier Early Warning System + Real-time SLA Countdown + NĐ 13/2023 Compliance Panel
 *
 * FAB switcher bottom-right (Alt+1/2/3) — does not break UI realism.
 */
'use client'

import { useState, useEffect, useRef, useCallback } from 'react'
import {
  Home, Calendar, FileText, ClipboardList, Bell, MessageSquare,
  ChevronRight, Upload, AlertTriangle, Shield, ShieldAlert,
  Users, Cpu, Sparkles, CheckCircle2, Lock, Mic, Square,
  Play, Pause, Eye, EyeOff, X, Menu, LogOut, Settings, GraduationCap,
  BookOpen, Clock, TrendingUp, BarChart3, UserCheck, Zap,
  AlertCircle, ChevronDown, Send, Radio, Layers, Award,
  Info, ArrowUpRight, PenLine, Image as ImageIcon, Volume2,
  ShieldCheck, Scale, RefreshCw, Check
} from 'lucide-react'

// ─────────────────────────────────────────────
// TYPE DEFINITIONS
// ─────────────────────────────────────────────
type View = 'student' | 'secret' | 'teacher'
type IncidentStatus = 'pending' | 'monitoring' | 'dispatched' | 'resolved'

interface Incident {
  id: string
  class: string
  level: number
  levelLabel: string
  time: string
  preview: string
  full: string
  keywords: string[]
  initialSlaSecs: number
  hasVoice: boolean
  defaultExposure: number
}

// ─────────────────────────────────────────────
// MOCK DATA
// ─────────────────────────────────────────────
const ASSIGNMENTS = [
  {
    id: 1,
    subject: 'Toán học 11',
    title: 'Cấp số cộng và Cấp số nhân — Chương 3',
    teacher: 'Thầy Nguyễn Thành Long',
    due: 'Hôm nay, 23:59',
    color: 'blue',
    urgent: true,
    progress: 0,
  },
  {
    id: 2,
    subject: 'Ngữ văn 11',
    title: 'Phân tích tâm trạng nhân vật Chí Phèo',
    teacher: 'Cô Trần Thị Mai',
    due: 'Ngày mai, 17:00',
    color: 'violet',
    urgent: false,
    progress: 40,
  },
  {
    id: 3,
    subject: 'Hóa học 11',
    title: 'Bài tập Hidrocacbon — Nhóm A',
    teacher: 'Thầy Phạm Đức Hùng',
    due: '07/11, 08:00',
    color: 'emerald',
    urgent: false,
    progress: 70,
  },
]

const INCIDENTS: Incident[] = [
  {
    id: 'RPT-2024-041',
    class: '10A1',
    level: 4,
    levelLabel: 'Bạo lực vật lý (Nguy cơ khẩn)',
    time: '3 giờ trước',
    preview: 'Hẹn mang tuýp sắt ra bãi đất trống sau trường...',
    full: 'Em nghe được nhóm bạn lớp 10A1 hẹn nhau mang tuýp sắt ra bãi đất trống sau trường lúc 5h chiều nay để giải quyết mâu thuẫn.',
    keywords: ['tuýp sắt', 'giải quyết mâu thuẫn', '5h chiều'],
    initialSlaSecs: 75000, // ~20h50m
    hasVoice: true,
    defaultExposure: 0,
  },
  {
    id: 'RPT-2024-040',
    class: '11A3',
    level: 3,
    levelLabel: 'Tống tiền – Đe dọa danh dự',
    time: '7 giờ trước',
    preview: 'Yêu cầu chuyển 200k mỗi tuần hoặc tung clip...',
    full: 'Nhóm bạn cùng lớp đe dọa sẽ tung clip em lên mạng nếu không chuyển 200k mỗi tuần qua ví điện tử.',
    keywords: ['200k', 'tung clip', 'đe dọa'],
    initialSlaSecs: 158400, // ~44h
    hasVoice: false,
    defaultExposure: 1,
  },
  {
    id: 'RPT-2024-039',
    class: '10B2',
    level: 2,
    levelLabel: 'Bạo lực tinh thần – Cô lập',
    time: '1 ngày trước',
    preview: 'Bị cả lớp cô lập, tẩy chay, lập nhóm nói xấu...',
    full: 'Em bị một nhóm bạn lập nhóm chat riêng để nói xấu, cô lập và tẩy chay trước mặt cả lớp suốt 2 tuần nay.',
    keywords: ['cô lập', 'tẩy chay', 'nói xấu'],
    initialSlaSecs: 160000,
    hasVoice: false,
    defaultExposure: 1,
  },
]

const HEATMAP = [
  { class: '10A1', risk: 92, trend: '+14%', status: 'critical', note: 'Phát hiện 3 tín hiệu bạo lực vật lý' },
  { class: '10A2', risk: 45, trend: '-3%', status: 'medium', note: 'Tranh cãi mạng xã hội nội bộ' },
  { class: '10B1', risk: 28, trend: '+2%', status: 'low', note: 'Nề nếp ổn định' },
  { class: '11A3', risk: 71, trend: '+8%', status: 'high', note: 'Có dấu hiệu trấn lột tiền ăn trưa' },
  { class: '11A4', risk: 33, trend: '-5%', status: 'low', note: 'Không ghi nhận biến động' },
  { class: '12A1', risk: 15, trend: '-2%', status: 'safe', note: 'Lớp chuyên cần tốt' },
]

// THANG ĐỘ LỘ 0–3 THEO ĐẶC TẢ QUỐC TẾ & VĂN BẢN HƯỚNG DẪN
const EXPOSURE_LEVELS = [
  {
    level: 0,
    name: 'Mức 0: Vô hình (Invisible)',
    short: 'Vô hình',
    color: 'emerald',
    badgeCls: 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30',
    dotCls: 'bg-emerald-400',
    desc: 'Quan sát thụ động qua camera giám sát, đổi ca trực bảo vệ, tuyệt đối KHÔNG tiếp xúc trực tiếp nạn nhân hay người bị tố cáo.',
    actions: [
      'Điều động bảo vệ tuần tra mật khu vực bãi đất trống 16h45.',
      'Rà soát camera hành lang tầng 2 và cổng phụ không phát ra thông báo.',
      'Ghi nhận vào sổ đen bảo mật, giữ nguyên sinh hoạt học tập bình thường.',
    ]
  },
  {
    level: 1,
    name: 'Mức 1: Phủ sương (Smokescreen)',
    short: 'Phủ sương',
    color: 'blue',
    badgeCls: 'bg-blue-500/10 text-blue-400 border-blue-500/30',
    dotCls: 'bg-blue-400',
    desc: 'Tổ chức hoạt động chung toàn khối hoặc toàn trường (kiểm tra nề nếp diện rộng, chuyên đề kỹ năng số) để ngụy trang hành động can thiệp.',
    actions: [
      'Kiểm tra đột xuất nề nếp toàn bộ khối 10 trong giờ sinh hoạt (tịch thu hung khí/điện thoại ngụy trang).',
      'Tổ chức chuyên đề an toàn mạng cho 100% học sinh khối 11.',
      'Phát phiếu khảo sát học đường đại trà lồng ghép câu hỏi gián tiếp.',
    ]
  },
  {
    level: 2,
    name: 'Mức 2: Tiếp cận một chiều (One-Way Outreach)',
    short: 'Tiếp cận 1 chiều',
    color: 'amber',
    badgeCls: 'bg-amber-500/10 text-amber-400 border-amber-500/30',
    dotCls: 'bg-amber-400',
    desc: 'GVCN hoặc cán bộ tâm lý tiếp cận nạn nhân dưới lý do học tập thông thường (nhờ phụ giáo viên, hỏi thăm bài thi, phân công ban cán sự).',
    actions: [
      'GVCN mời học sinh ở lại sau giờ để hỗ trợ nhập điểm bài kiểm tra giữa kỳ.',
      'Cán bộ tâm lý hẹn gặp theo danh sách ngẫu nhiên 5 học sinh cùng lúc.',
      'Cung cấp kênh liên lạc an toàn qua ứng dụng mã hóa riêng.',
    ]
  },
  {
    level: 3,
    name: 'Mức 3: Can thiệp trực diện (Direct Action)',
    short: 'Trực diện',
    color: 'rose',
    badgeCls: 'bg-rose-500/10 text-rose-400 border-rose-500/30',
    dotCls: 'bg-rose-400',
    desc: 'Chỉ áp dụng khi đủ bằng chứng khách quan độc lập hoặc nguy hiểm cận kề, có phê duyệt của Ban Giám Hiệu, cam kết bảo vệ nạn nhân.',
    actions: [
      'Kích hoạt biên bản phối hợp với Công an địa phương và phụ huynh hai bên.',
      'Cách ly các đối tượng vi phạm ra khỏi không gian học tập chung.',
      'Kế hoạch bảo vệ 24/7 di chuyển từ trường về nhà cho nạn nhân.',
    ]
  },
]

// ─────────────────────────────────────────────
// HELPER COMPONENTS
// ─────────────────────────────────────────────
function Avatar({ name, size = 'md' }: { name: string; size?: 'sm' | 'md' | 'lg' }) {
  const initials = name.split(' ').slice(-2).map(w => w[0]).join('')
  const sz = size === 'sm' ? 'w-7 h-7 text-xs' : size === 'lg' ? 'w-10 h-10 text-sm' : 'w-8 h-8 text-xs'
  return (
    <div className={`${sz} rounded-full bg-gradient-to-br from-blue-500 to-indigo-600 flex items-center justify-center font-bold text-white shrink-0 shadow-sm`}>
      {initials}
    </div>
  )
}

function LevelBadge({ level }: { level: number }) {
  const cfg: Record<number, { label: string; cls: string }> = {
    4: { label: 'Cấp 4 · Vật lý', cls: 'bg-red-100 text-red-700 border-red-200' },
    3: { label: 'Cấp 3 · Tống tiền', cls: 'bg-orange-100 text-orange-700 border-orange-200' },
    2: { label: 'Cấp 2 · Cô lập', cls: 'bg-yellow-100 text-yellow-700 border-yellow-200' },
    1: { label: 'Cấp 1 · Xung đột', cls: 'bg-blue-100 text-blue-700 border-blue-200' },
  }
  const { label, cls } = cfg[level] ?? cfg[1]
  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-[11px] font-semibold border ${cls}`}>
      {label}
    </span>
  )
}

// ─────────────────────────────────────────────
// MODAL 1: A/B PITCH COMPARISON (DEMO CHO BGK)
// ─────────────────────────────────────────────
function ABComparisonModal({ isOpen, onClose }: { isOpen: boolean; onClose: () => void }) {
  if (!isOpen) return null

  return (
    <div className="fixed inset-0 z-[10000] bg-black/70 backdrop-blur-sm flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl max-w-4xl w-full overflow-hidden shadow-2xl border border-gray-200 animate-in fade-in zoom-in-95 duration-200">
        {/* Header */}
        <div className="px-6 py-4 bg-gradient-to-r from-slate-900 via-blue-950 to-slate-900 text-white flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-xl bg-blue-500/20 border border-blue-400/30 flex items-center justify-center text-blue-400">
              <Scale size={20} />
            </div>
            <div>
              <h2 className="text-base font-bold">Thử nghiệm Hùng biện A/B: Giải mã điểm mù Mentor</h2>
              <p className="text-xs text-blue-300">Nhìn từ khoảng cách 1-2m: Giải pháp thông thường vs STEG-SHIELD 3.0</p>
            </div>
          </div>
          <button onClick={onClose} className="p-1 rounded-lg text-slate-400 hover:text-white hover:bg-white/10 transition-colors">
            <X size={20} />
          </button>
        </div>

        {/* Content: 2 Columns */}
        <div className="p-6 grid grid-cols-1 md:grid-cols-2 gap-6 bg-gray-50">
          {/* Column A: Traditional / Google Form */}
          <div className="bg-white rounded-xl border-2 border-red-200 p-5 shadow-sm flex flex-col relative overflow-hidden">
            <div className="absolute top-0 right-0 bg-red-500 text-white text-[10px] font-bold px-3 py-1 rounded-bl-lg">
              CÁCH LÀM CŨ (RỦI RO CAO)
            </div>
            <div className="flex items-center gap-2 mb-3">
              <span className="w-3 h-3 rounded-full bg-red-500" />
              <h3 className="font-extrabold text-red-600 text-sm">Form Báo Cáo Truyền Thống / Google Form</h3>
            </div>
            
            {/* Mockup screen */}
            <div className="border border-red-100 rounded-lg p-3 bg-red-50/30 text-xs mb-4 flex-1">
              <div className="bg-red-600 text-white font-bold p-2.5 rounded text-center text-xs tracking-wide shadow-sm">
                BÁO CÁO BẠO LỰC HỌC ĐƯỜNG
              </div>
              <p className="text-[11px] text-red-700 mt-2 font-medium">Họ tên người tố cáo: Nguyễn Văn An</p>
              <p className="text-[11px] text-red-700 font-medium">Họ tên kẻ bắt nạt: [Nhập tên đối tượng...]</p>
              <div className="mt-2 p-2 bg-white rounded border border-red-200 text-gray-500 text-[10px]">
                Nội dung chi tiết vụ bắt nạt...
              </div>
              <div className="mt-2 text-center bg-red-600 text-white font-bold py-1.5 rounded text-[11px]">
                Gửi Báo Cáo Tố Cáo
              </div>
            </div>

            {/* Critique Points */}
            <div className="space-y-2 border-t border-red-100 pt-3">
              <div className="flex items-start gap-2 text-xs text-red-700">
                <AlertTriangle size={14} className="shrink-0 mt-0.5" />
                <span><strong>Bị giật máy là lộ ngay:</strong> Màn hình mang chữ đỏ đập vào mắt người xung quanh.</span>
              </div>
              <div className="flex items-start gap-2 text-xs text-red-700">
                <AlertTriangle size={14} className="shrink-0 mt-0.5" />
                <span><strong>Admin/IT đọc được:</strong> Dữ liệu thô lưu ở server trường, nguy cơ rò rỉ nội bộ.</span>
              </div>
              <div className="flex items-start gap-2 text-xs text-red-700">
                <AlertTriangle size={14} className="shrink-0 mt-0.5" />
                <span><strong>Tâm lý sợ hãi:</strong> 92% nạn nhân không dám bấm vào link vì sợ bị chụp màn hình.</span>
              </div>
            </div>
          </div>

          {/* Column B: STEG-SHIELD 3.0 */}
          <div className="bg-white rounded-xl border-2 border-emerald-300 p-5 shadow-sm flex flex-col relative overflow-hidden">
            <div className="absolute top-0 right-0 bg-emerald-600 text-white text-[10px] font-bold px-3 py-1 rounded-bl-lg">
              STEG-SHIELD 3.0 (TÀNG HÌNH)
            </div>
            <div className="flex items-center gap-2 mb-3">
              <span className="w-3 h-3 rounded-full bg-emerald-500" />
              <h3 className="font-extrabold text-emerald-700 text-sm">Cổng Học Liệu Ngụy Trang K12Online</h3>
            </div>

            {/* Mockup screen */}
            <div className="border border-emerald-100 rounded-lg p-3 bg-emerald-50/20 text-xs mb-4 flex-1">
              <div className="bg-blue-600 text-white font-bold p-2.5 rounded text-center text-xs tracking-wide shadow-sm flex items-center justify-center gap-1.5">
                <GraduationCap size={14} />
                K12Online — Nộp bài tập Toán học 11
              </div>
              <p className="text-[11px] text-gray-700 mt-2 font-medium">Chủ đề: Cấp số cộng & Cấp số nhân (Chương 3)</p>
              <div className="mt-2 p-2 bg-white rounded border border-gray-200 text-gray-400 text-[10px]">
                Đính kèm ảnh lời giải bài tập (được nhúng LSB Steganography ngầm)...
              </div>
              <div className="mt-2 flex items-center justify-between gap-2">
                <div className="text-center bg-blue-600 text-white font-bold py-1.5 px-3 rounded text-[10px] flex-1">
                  Nộp bài tập Toán
                </div>
                <div className="text-center bg-red-600 text-white font-bold py-1.5 px-2 rounded text-[10px]">
                  Panic Mode &lt;0.1s
                </div>
              </div>
            </div>

            {/* Superiority Points */}
            <div className="space-y-2 border-t border-emerald-100 pt-3">
              <div className="flex items-start gap-2 text-xs text-emerald-800">
                <CheckCircle2 size={14} className="shrink-0 mt-0.5 text-emerald-600" />
                <span><strong>Ngụy trang hoàn hảo:</strong> Kẻ bắt nạt nhìn vào màn hình chỉ thấy học sinh đang nộp bài Toán.</span>
              </div>
              <div className="flex items-start gap-2 text-xs text-emerald-800">
                <CheckCircle2 size={14} className="shrink-0 mt-0.5 text-emerald-600" />
                <span><strong>Panic Mode tức thì:</strong> Nhấn Ctrl+Shift+X biến ngay thành bài kiểm tra Toán 11, xoá RAM.</span>
              </div>
              <div className="flex items-start gap-2 text-xs text-emerald-800">
                <CheckCircle2 size={14} className="shrink-0 mt-0.5 text-emerald-600" />
                <span><strong>Zero-Knowledge tuyệt đối:</strong> IT trường chỉ thấy file ảnh bài tập, không có khóa giải mã.</span>
              </div>
            </div>
          </div>
        </div>

        {/* Footer pitch quote */}
        <div className="px-6 py-3.5 bg-blue-50 border-t border-blue-100 flex items-center justify-between">
          <p className="text-xs text-blue-900 font-medium">
            💡 <em>"Chúng em không làm thêm một cổng web mới. Chúng em biến luồng học tập mỗi ngày thành chiếc khiên bảo vệ."</em>
          </p>
          <button onClick={onClose} className="px-4 py-1.5 bg-blue-600 hover:bg-blue-700 text-white rounded-lg text-xs font-bold transition-colors">
            Đã hiểu & Đóng
          </button>
        </div>
      </div>
    </div>
  )
}

// ─────────────────────────────────────────────
// MODAL 2: NGHỊ ĐỊNH 13/2023 & VÒNG ĐỜI DỮ LIỆU
// ─────────────────────────────────────────────
function DataPolicyModal({ isOpen, onClose }: { isOpen: boolean; onClose: () => void }) {
  if (!isOpen) return null

  return (
    <div className="fixed inset-0 z-[10000] bg-black/70 backdrop-blur-sm flex items-center justify-center p-4">
      <div className="bg-slate-900 text-slate-100 rounded-2xl max-w-3xl w-full overflow-hidden shadow-2xl border border-slate-700 animate-in fade-in zoom-in-95 duration-200">
        <div className="px-6 py-4 bg-slate-950 border-b border-slate-800 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-emerald-500/20 text-emerald-400 flex items-center justify-center">
              <ShieldCheck size={18} />
            </div>
            <div>
              <h2 className="text-sm font-bold text-white">Chính Sách Vòng Đời Dữ Liệu & Tuân Thủ Pháp Lý</h2>
              <p className="text-[11px] text-slate-400">Nghị định 13/2023/NĐ-CP · Luật Trẻ em 2016 (Điều 43) · NĐ 80/2017/NĐ-CP</p>
            </div>
          </div>
          <button onClick={onClose} className="p-1 text-slate-400 hover:text-white rounded-lg">
            <X size={18} />
          </button>
        </div>

        <div className="p-6 space-y-4 text-xs">
          {/* 4 Stages */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-3">
            {[
              {
                step: 'Giai đoạn 1',
                title: 'Tối thiểu hóa',
                desc: 'Client-side Zero-Knowledge: Không thu thập IP, không lưu MAC, không ép buộc danh tính.',
                badge: 'NĐ 13 Điều 9',
                color: 'border-blue-500/40 bg-blue-500/10 text-blue-300',
              },
              {
                step: 'Giai đoạn 2',
                title: 'Mã hóa đầu-cuối',
                desc: 'AES-256-GCM + Giấu tin LSB vào ảnh. Server trường chỉ nhận PNG mã hóa.',
                badge: 'Tiêu chuẩn FIPS',
                color: 'border-indigo-500/40 bg-indigo-500/10 text-indigo-300',
              },
              {
                step: 'Giai đoạn 3',
                title: 'Quyền nạn nhân',
                desc: 'Nạn nhân quyết định tốc độ xử lý: Observe Mode (chỉ ghi nhận) hoặc Can thiệp bảo vệ.',
                badge: 'Luật Trẻ em Đ.43',
                color: 'border-amber-500/40 bg-amber-500/10 text-amber-300',
              },
              {
                step: 'Giai đoạn 4',
                title: 'Tự động tiêu hủy',
                desc: 'Xóa vĩnh viễn dữ liệu nhạy cảm sau 90 ngày kể từ khi kết thúc hồ sơ can thiệp.',
                badge: 'NĐ 13 Điều 14',
                color: 'border-emerald-500/40 bg-emerald-500/10 text-emerald-300',
              },
            ].map(stage => (
              <div key={stage.step} className={`p-3.5 rounded-xl border ${stage.color} flex flex-col justify-between`}>
                <div>
                  <div className="flex items-center justify-between mb-1.5">
                    <span className="text-[10px] font-mono text-slate-400 uppercase">{stage.step}</span>
                    <span className="text-[9px] font-bold px-1.5 py-0.5 rounded bg-white/10">{stage.badge}</span>
                  </div>
                  <h4 className="font-bold text-white text-xs mb-1">{stage.title}</h4>
                  <p className="text-[11px] text-slate-300 leading-relaxed">{stage.desc}</p>
                </div>
              </div>
            ))}
          </div>

          {/* Legal grounds banner */}
          <div className="p-4 bg-slate-950 rounded-xl border border-slate-800 space-y-2">
            <h4 className="font-bold text-slate-200 flex items-center gap-2">
              <Scale size={14} className="text-emerald-400" />
              Cơ Sở Pháp Lý Được Áp Dụng Chặt Chẽ
            </h4>
            <ul className="list-disc list-inside text-slate-400 space-y-1 text-[11px] leading-relaxed">
              <li><strong>Nghị định 13/2023/NĐ-CP (Bảo vệ dữ liệu cá nhân):</strong> Tuân thủ nguyên tắc giới hạn mục đích, bảo vệ dữ liệu nhạy cảm của trẻ em.</li>
              <li><strong>Luật Trẻ em 2016 (Điều 43):</strong> Trẻ em có quyền được giữ bí mật đời sống riêng tư và được bảo vệ an toàn danh tính khi tố cáo bạo lực.</li>
              <li><strong>Nghị định 80/2017/NĐ-CP (Môi trường giáo dục an toàn):</strong> Quy định quy trình phòng ngừa, can thiệp bạo lực học đường bảo mật và văn minh.</li>
            </ul>
          </div>
        </div>

        <div className="px-6 py-3 bg-slate-950 border-t border-slate-800 flex justify-end">
          <button onClick={onClose} className="px-4 py-1.5 bg-slate-800 hover:bg-slate-700 text-white rounded-lg text-xs font-semibold">
            Đóng thông tin
          </button>
        </div>
      </div>
    </div>
  )
}

// ─────────────────────────────────────────────
// VIEW 1 — K12ONLINE STUDENT DASHBOARD (DECOY)
// ─────────────────────────────────────────────
function StudentDashboard({
  onTriggerSecret,
  onOpenABModal,
}: {
  onTriggerSecret: () => void
  onOpenABModal: () => void
}) {
  const [holdProgress, setHoldProgress] = useState(0)
  const [isHolding, setIsHolding] = useState(false)
  const holdRef = useRef<NodeJS.Timeout | null>(null)
  const [activeMenu, setActiveMenu] = useState('overview')
  const [showTooltip, setShowTooltip] = useState(false)

  const startHold = useCallback(() => {
    setIsHolding(true)
    let p = 0
    holdRef.current = setInterval(() => {
      p += 100 / 30
      setHoldProgress(p)
      if (p >= 100) {
        if (holdRef.current) clearInterval(holdRef.current)
        setIsHolding(false)
        setHoldProgress(0)
        onTriggerSecret()
      }
    }, 100)
  }, [onTriggerSecret])

  const cancelHold = useCallback(() => {
    if (holdRef.current) clearInterval(holdRef.current)
    setIsHolding(false)
    setHoldProgress(0)
  }, [])

  const menuItems = [
    { id: 'overview', icon: Home, label: 'Tổng quan' },
    { id: 'schedule', icon: Calendar, label: 'Lịch học' },
    { id: 'quiz', icon: ClipboardList, label: 'Bài kiểm tra' },
    { id: 'homework', icon: FileText, label: 'Bài tập về nhà' },
    { id: 'library', icon: BookOpen, label: 'Học liệu số' },
    { id: 'results', icon: Award, label: 'Kết quả học tập' },
  ]

  const subjectColor: Record<string, string> = {
    blue: 'bg-blue-500',
    violet: 'bg-violet-500',
    emerald: 'bg-emerald-500',
  }

  const subjectBorder: Record<string, string> = {
    blue: 'border-l-blue-500',
    violet: 'border-l-violet-500',
    emerald: 'border-l-emerald-500',
  }

  return (
    <div className="flex flex-col h-screen bg-gray-50">
      {/* ── TOP HEADER ── */}
      <header className="h-16 bg-white border-b border-gray-200 flex items-center px-4 shrink-0 z-20 shadow-sm">
        <div className="flex items-center gap-3 w-64 shrink-0">
          {/* K12Online Logo */}
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-blue-600 to-blue-700 flex items-center justify-center shadow-sm">
              <GraduationCap size={16} className="text-white" />
            </div>
            <div>
              <div className="text-sm font-extrabold text-blue-700 tracking-wide leading-none">K12Online</div>
              <div className="text-[10px] text-gray-400 leading-none mt-0.5">Cổng Học Liệu Thông Minh</div>
            </div>
          </div>
        </div>

        {/* Search bar */}
        <div className="flex-1 max-w-md mx-auto">
          <div className="relative">
            <div className="absolute inset-y-0 left-3 flex items-center pointer-events-none">
              <svg className="w-4 h-4 text-gray-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
              </svg>
            </div>
            <input
              type="text"
              placeholder="Tìm kiếm bài học, bài tập..."
              className="w-full pl-9 pr-4 py-2 text-sm bg-gray-100 border-0 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:bg-white placeholder:text-gray-400"
            />
          </div>
        </div>

        {/* Right actions */}
        <div className="flex items-center gap-1 ml-4">
          <button className="relative w-9 h-9 flex items-center justify-center rounded-full hover:bg-gray-100 text-gray-500">
            <Bell size={18} />
            <span className="absolute top-1.5 right-1.5 w-2 h-2 bg-red-500 rounded-full border border-white"></span>
          </button>
          <button className="w-9 h-9 flex items-center justify-center rounded-full hover:bg-gray-100 text-gray-500">
            <MessageSquare size={18} />
          </button>
          <div className="w-px h-6 bg-gray-200 mx-1" />
          <div className="flex items-center gap-2 cursor-pointer hover:bg-gray-50 rounded-lg px-2 py-1">
            <Avatar name="Nguyễn Văn An" size="sm" />
            <div className="text-right">
              <div className="text-xs font-semibold text-gray-800 leading-tight">Nguyễn Văn An</div>
              <div className="text-[10px] text-gray-400 leading-tight">THPT Dương Văn Thì</div>
            </div>
            <ChevronDown size={14} className="text-gray-400" />
          </div>
        </div>
      </header>

      <div className="flex flex-1 overflow-hidden">
        {/* ── LEFT SIDEBAR ── */}
        <aside className="w-64 bg-white border-r border-gray-200 flex flex-col shrink-0 overflow-y-auto">
          {/* School badge */}
          <div className="px-4 py-3 border-b border-gray-100">
            <div className="flex items-center gap-2 p-2.5 rounded-lg bg-blue-50">
              <div className="w-8 h-8 rounded-md bg-blue-600 flex items-center justify-center shrink-0">
                <span className="text-white text-xs font-bold">DVT</span>
              </div>
              <div>
                <div className="text-xs font-semibold text-gray-800 leading-tight">THPT Dương Văn Thì</div>
                <div className="text-[10px] text-blue-600 leading-tight">Lớp 11A1 · Năm học 2025-2026</div>
              </div>
            </div>
          </div>

          {/* Menu */}
          <nav className="flex-1 px-3 py-3 space-y-0.5">
            <p className="px-2 py-1.5 text-[10px] font-semibold text-gray-400 uppercase tracking-widest">Menu chính</p>
            {menuItems.map(({ id, icon: Icon, label }) => (
              <button
                key={id}
                onClick={() => setActiveMenu(id)}
                className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-all ${
                  activeMenu === id
                    ? 'bg-blue-50 text-blue-700 font-semibold'
                    : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900'
                }`}
              >
                <Icon size={16} className={activeMenu === id ? 'text-blue-600' : 'text-gray-400'} />
                {label}
                {id === 'homework' && (
                  <span className="ml-auto w-5 h-5 bg-red-500 text-white rounded-full text-[10px] font-bold flex items-center justify-center">2</span>
                )}
              </button>
            ))}

            <div className="pt-2">
              <p className="px-2 py-1.5 text-[10px] font-semibold text-gray-400 uppercase tracking-widest">Hỗ trợ</p>
              <button className="w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm text-gray-600 hover:bg-gray-50 hover:text-gray-900">
                <Settings size={16} className="text-gray-400" />
                Cài đặt tài khoản
              </button>
              <button className="w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm text-gray-600 hover:bg-gray-50 hover:text-gray-900">
                <Info size={16} className="text-gray-400" />
                Trợ giúp & hỗ trợ
              </button>
            </div>

            {/* Pilot project stats widget */}
            <div className="mt-4 p-3 bg-gradient-to-br from-blue-50 to-indigo-50 border border-blue-100 rounded-xl">
              <div className="flex items-center gap-1.5 text-blue-800 font-bold text-[11px] mb-1">
                <ShieldCheck size={13} className="text-blue-600" />
                Thí điểm An Toàn Học Đường
              </div>
              <p className="text-[10px] text-blue-600 leading-tight">
                Triển khai từ 20/10/2026: <strong>47</strong> lượt quét mã · <strong>83%</strong> học sinh an tâm hơn khi dùng cổng học liệu.
              </p>
            </div>
          </nav>

          {/* Footer secret trigger */}
          <div className="px-4 pb-4 pt-2 border-t border-gray-100 mt-auto">
            <div className="flex items-center justify-between">
              <div className="relative">
                <button
                  onMouseDown={startHold}
                  onMouseUp={cancelHold}
                  onTouchStart={startHold}
                  onTouchEnd={cancelHold}
                  onMouseEnter={() => setShowTooltip(true)}
                  onMouseLeave={() => { setShowTooltip(false); cancelHold() }}
                  className="text-[10px] text-gray-300 hover:text-gray-400 select-none cursor-default relative"
                >
                  v2.0.1
                  {isHolding && (
                    <span className="absolute -inset-1 rounded-full border-2 border-blue-400 animate-ping" />
                  )}
                  {holdProgress > 0 && (
                    <span
                      className="absolute bottom-0 left-0 h-0.5 bg-blue-500 rounded-full transition-all"
                      style={{ width: `${holdProgress}%` }}
                    />
                  )}
                </button>
                {showTooltip && (
                  <div className="absolute bottom-6 left-0 bg-gray-800 text-white text-[10px] px-2 py-1 rounded whitespace-nowrap z-50 shadow-lg">
                    Hold 3s to report secretly
                    <div className="absolute top-full left-2 border-4 border-transparent border-t-gray-800" />
                  </div>
                )}
              </div>
              <button className="flex items-center gap-1 text-[11px] text-gray-400 hover:text-red-500 transition-colors">
                <LogOut size={12} />
                Đăng xuất
              </button>
            </div>
          </div>
        </aside>

        {/* ── MAIN CONTENT ── */}
        <main className="flex-1 overflow-y-auto p-6">
          {/* Welcome banner */}
          <div className="bg-gradient-to-r from-blue-600 via-blue-700 to-indigo-700 rounded-2xl p-6 mb-6 relative overflow-hidden shadow-md">
            <div className="absolute inset-0 opacity-10">
              <div className="absolute -top-8 -right-8 w-48 h-48 rounded-full bg-white" />
              <div className="absolute -bottom-12 -left-6 w-36 h-36 rounded-full bg-white" />
            </div>
            <div className="relative flex flex-col md:flex-row md:items-center justify-between gap-4">
              <div>
                <p className="text-blue-200 text-sm font-medium">Thứ Năm, 05 tháng 11 năm 2026</p>
                <h1 className="text-white text-2xl font-bold mt-1">Chào buổi tối, Nguyễn Văn An! 👋</h1>
                <p className="text-blue-200 text-sm mt-1 max-w-md">
                  Bạn có <span className="text-white font-semibold">2 bài tập chưa nộp</span> cần hoàn thành hôm nay. Hãy cố lên!
                </p>
              </div>

              {/* Pitch Demo Trigger Button */}
              <div className="flex flex-col sm:flex-row items-start sm:items-center gap-2">
                <button
                  onClick={onOpenABModal}
                  className="px-3.5 py-2 bg-white/15 hover:bg-white/25 border border-white/30 text-white rounded-xl text-xs font-bold transition-all flex items-center gap-1.5 shadow-sm"
                >
                  <Scale size={14} />
                  Demo Hùng biện A/B (Cho BGK)
                </button>
                <button
                  onClick={onTriggerSecret}
                  className="px-3.5 py-2 bg-white text-blue-700 hover:bg-blue-50 rounded-xl text-xs font-bold transition-all shadow-sm"
                >
                  Nộp bài tập Toán 11 →
                </button>
              </div>
            </div>
          </div>

          {/* Stat cards */}
          <div className="grid grid-cols-3 gap-4 mb-6">
            {[
              { label: 'Chuyên cần', value: '98.5%', sub: 'Xuất sắc', icon: CheckCircle2, color: 'text-emerald-600', bg: 'bg-emerald-50', ring: 'ring-emerald-100' },
              { label: 'Bài đã nộp', value: '14/16', sub: '2 bài chờ nộp', icon: FileText, color: 'text-blue-600', bg: 'bg-blue-50', ring: 'ring-blue-100' },
              { label: 'Hạnh kiểm', value: 'Tốt', sub: 'Học kỳ I - 2026', icon: Award, color: 'text-violet-600', bg: 'bg-violet-50', ring: 'ring-violet-100' },
            ].map(({ label, value, sub, icon: Icon, color, bg, ring }) => (
              <div key={label} className={`bg-white rounded-xl p-5 shadow-sm border border-gray-100 ring-1 ${ring} flex items-center gap-4`}>
                <div className={`w-12 h-12 ${bg} rounded-xl flex items-center justify-center shrink-0`}>
                  <Icon size={22} className={color} />
                </div>
                <div>
                  <p className="text-xs text-gray-500 font-medium">{label}</p>
                  <p className={`text-xl font-extrabold ${color} leading-tight`}>{value}</p>
                  <p className="text-[11px] text-gray-400">{sub}</p>
                </div>
              </div>
            ))}
          </div>

          {/* Assignments section */}
          <div className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
            <div className="flex items-center justify-between px-5 py-4 border-b border-gray-100">
              <div className="flex items-center gap-2">
                <ClipboardList size={18} className="text-blue-600" />
                <h2 className="font-bold text-gray-800">Bài tập cần hoàn thành</h2>
                <span className="ml-1 w-5 h-5 bg-red-500 text-white rounded-full text-[10px] font-bold flex items-center justify-center">2</span>
              </div>
              <button className="text-xs text-blue-600 font-semibold hover:underline">Xem tất cả →</button>
            </div>

            <div className="divide-y divide-gray-50">
              {ASSIGNMENTS.map(a => (
                <div key={a.id} className={`flex items-center gap-4 px-5 py-4 hover:bg-gray-50 transition-colors border-l-4 ${subjectBorder[a.color]}`}>
                  <div className={`w-10 h-10 ${subjectColor[a.color]} rounded-xl flex items-center justify-center shrink-0 shadow-sm`}>
                    <BookOpen size={16} className="text-white" />
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2">
                      <p className="text-xs font-semibold text-gray-500">{a.subject}</p>
                      {a.urgent && <span className="px-1.5 py-0.5 bg-red-100 text-red-600 text-[10px] font-bold rounded-full">HÔM NAY</span>}
                    </div>
                    <p className="text-sm font-semibold text-gray-800 truncate">{a.title}</p>
                    <div className="flex items-center gap-3 mt-1">
                      <span className="flex items-center gap-1 text-[11px] text-gray-400">
                        <Clock size={10} /> {a.due}
                      </span>
                      <span className="text-[11px] text-gray-400">· {a.teacher}</span>
                    </div>
                    {a.progress > 0 && (
                      <div className="mt-2 w-40 h-1.5 bg-gray-100 rounded-full overflow-hidden">
                        <div className="h-full bg-blue-500 rounded-full" style={{ width: `${a.progress}%` }} />
                      </div>
                    )}
                  </div>
                  <button
                    onClick={onTriggerSecret}
                    className="shrink-0 px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white text-xs font-bold rounded-lg shadow-sm transition-colors flex items-center gap-1.5"
                  >
                    <Upload size={12} />
                    Nộp bài
                  </button>
                </div>
              ))}
            </div>
          </div>

          {/* Quick schedule & Recent scores */}
          <div className="mt-4 grid grid-cols-2 gap-4">
            <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-5">
              <div className="flex items-center gap-2 mb-4">
                <Calendar size={16} className="text-blue-600" />
                <h3 className="font-bold text-sm text-gray-800">Lịch học hôm nay</h3>
              </div>
              {[
                { time: '07:00–08:40', subject: 'Toán học 11', room: 'P.201', status: 'done' },
                { time: '08:50–10:30', subject: 'Vật lý 11', room: 'Lab.1', status: 'done' },
                { time: '13:00–14:40', subject: 'Tiếng Anh', room: 'P.303', status: 'now' },
                { time: '14:50–16:30', subject: 'Hóa học 11', room: 'Lab.2', status: 'upcoming' },
              ].map(({ time, subject, room, status }) => (
                <div key={time} className="flex items-center gap-3 py-2.5 border-b border-gray-50 last:border-0">
                  <div className={`w-2 h-2 rounded-full shrink-0 ${status === 'done' ? 'bg-gray-300' : status === 'now' ? 'bg-green-500 ring-2 ring-green-200' : 'bg-blue-400'}`} />
                  <div className="flex-1">
                    <p className={`text-xs font-semibold ${status === 'done' ? 'text-gray-400' : 'text-gray-800'}`}>{subject}</p>
                    <p className="text-[10px] text-gray-400">{time} · {room}</p>
                  </div>
                  {status === 'now' && <span className="text-[10px] font-bold text-green-600 bg-green-50 px-1.5 py-0.5 rounded-full">Đang học</span>}
                </div>
              ))}
            </div>

            <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-5">
              <div className="flex items-center gap-2 mb-4">
                <TrendingUp size={16} className="text-blue-600" />
                <h3 className="font-bold text-sm text-gray-800">Điểm số gần nhất</h3>
              </div>
              {[
                { subject: 'Toán học', score: 8.5, type: 'GKI' },
                { subject: 'Ngữ văn', score: 7.0, type: 'Miệng' },
                { subject: 'Vật lý', score: 9.0, type: 'Thực hành' },
                { subject: 'Tiếng Anh', score: 8.0, type: 'GKI' },
              ].map(({ subject, score, type }) => (
                <div key={subject} className="flex items-center gap-3 py-2.5 border-b border-gray-50 last:border-0">
                  <div className="flex-1">
                    <p className="text-xs font-semibold text-gray-800">{subject}</p>
                    <p className="text-[10px] text-gray-400">Kiểm tra {type}</p>
                  </div>
                  <span className={`text-sm font-extrabold ${score >= 8.5 ? 'text-emerald-600' : score >= 7 ? 'text-blue-600' : 'text-orange-600'}`}>
                    {score.toFixed(1)}
                  </span>
                </div>
              ))}
            </div>
          </div>
        </main>
      </div>
    </div>
  )
}

// ─────────────────────────────────────────────
// VIEW 2 — SECRET REPORT FORM (Inside K12Online)
// ─────────────────────────────────────────────
function SecretReportForm({ onBack }: { onBack: () => void }) {
  const [isPanic, setIsPanic] = useState(false)
  const [reportText, setReportText] = useState('')
  const [isRecording, setIsRecording] = useState(false)
  const [recordSecs, setRecordSecs] = useState(0)
  const [hasVoice, setHasVoice] = useState(false)
  const [contactInfo, setContactInfo] = useState('')
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [submitted, setSubmitted] = useState(false)
  const [cryptoProgress, setCryptoProgress] = useState(0)
  const timerRef = useRef<NodeJS.Timeout | null>(null)
  const [activeMenu] = useState('homework')

  // Keyboard panic: Ctrl+Shift+X
  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      if (e.ctrlKey && e.shiftKey && e.key.toLowerCase() === 'x') {
        e.preventDefault()
        setIsPanic(p => !p)
      }
    }
    window.addEventListener('keydown', handler)
    return () => window.removeEventListener('keydown', handler)
  }, [])

  const toggleRecord = () => {
    if (isRecording) {
      if (timerRef.current) clearInterval(timerRef.current)
      setIsRecording(false)
      setHasVoice(true)
    } else {
      setIsRecording(true)
      setRecordSecs(0)
      timerRef.current = setInterval(() => {
        setRecordSecs(s => {
          if (s >= 19) {
            setIsRecording(false)
            if (timerRef.current) clearInterval(timerRef.current)
            setHasVoice(true)
            return 20
          }
          return s + 1
        })
      }, 1000)
    }
  }

  const handleSubmit = () => {
    setIsSubmitting(true)
    setCryptoProgress(10)
    const intv = setInterval(() => {
      setCryptoProgress(p => {
        if (p >= 90) {
          clearInterval(intv)
          setTimeout(() => {
            setIsSubmitting(false)
            setSubmitted(true)
            setCryptoProgress(0)
          }, 300)
          return 100
        }
        return p + 25
      })
    }, 250)
  }

  const menuItems = [
    { id: 'overview', icon: Home, label: 'Tổng quan' },
    { id: 'schedule', icon: Calendar, label: 'Lịch học' },
    { id: 'quiz', icon: ClipboardList, label: 'Bài kiểm tra' },
    { id: 'homework', icon: FileText, label: 'Bài tập về nhà' },
    { id: 'library', icon: BookOpen, label: 'Học liệu số' },
    { id: 'results', icon: Award, label: 'Kết quả học tập' },
  ]

  return (
    <div className="flex flex-col h-screen bg-gray-50">
      {/* Same header */}
      <header className="h-16 bg-white border-b border-gray-200 flex items-center px-4 shrink-0 z-20 shadow-sm">
        <div className="flex items-center gap-3 w-64 shrink-0">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-blue-600 to-blue-700 flex items-center justify-center shadow-sm">
              <GraduationCap size={16} className="text-white" />
            </div>
            <div>
              <div className="text-sm font-extrabold text-blue-700 tracking-wide leading-none">K12Online</div>
              <div className="text-[10px] text-gray-400 leading-none mt-0.5">Cổng Học Liệu Thông Minh</div>
            </div>
          </div>
        </div>
        <div className="flex-1 max-w-md mx-auto">
          <div className="text-sm font-semibold text-gray-700 flex items-center gap-2">
            <span className="text-gray-400">Bài tập về nhà</span>
            <ChevronRight size={14} className="text-gray-300" />
            <span>Nộp bài Toán học 11</span>
          </div>
        </div>
        <div className="flex items-center gap-1 ml-4">
          <button className="relative w-9 h-9 flex items-center justify-center rounded-full hover:bg-gray-100 text-gray-500">
            <Bell size={18} />
            <span className="absolute top-1.5 right-1.5 w-2 h-2 bg-red-500 rounded-full border border-white" />
          </button>
          <button className="w-9 h-9 flex items-center justify-center rounded-full hover:bg-gray-100 text-gray-500">
            <MessageSquare size={18} />
          </button>
          <div className="w-px h-6 bg-gray-200 mx-1" />
          <div className="flex items-center gap-2 cursor-pointer hover:bg-gray-50 rounded-lg px-2 py-1">
            <Avatar name="Nguyễn Văn An" size="sm" />
            <div className="text-right">
              <div className="text-xs font-semibold text-gray-800 leading-tight">Nguyễn Văn An</div>
              <div className="text-[10px] text-gray-400 leading-tight">THPT Dương Văn Thì</div>
            </div>
            <ChevronDown size={14} className="text-gray-400" />
          </div>
        </div>
      </header>

      <div className="flex flex-1 overflow-hidden">
        {/* Same sidebar */}
        <aside className="w-64 bg-white border-r border-gray-200 flex flex-col shrink-0">
          <div className="px-4 py-3 border-b border-gray-100">
            <div className="flex items-center gap-2 p-2.5 rounded-lg bg-blue-50">
              <div className="w-8 h-8 rounded-md bg-blue-600 flex items-center justify-center shrink-0">
                <span className="text-white text-xs font-bold">DVT</span>
              </div>
              <div>
                <div className="text-xs font-semibold text-gray-800 leading-tight">THPT Dương Văn Thì</div>
                <div className="text-[10px] text-blue-600 leading-tight">Lớp 11A1 · Năm học 2025-2026</div>
              </div>
            </div>
          </div>
          <nav className="flex-1 px-3 py-3 space-y-0.5">
            {menuItems.map(({ id, icon: Icon, label }) => (
              <button
                key={id}
                className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-all ${
                  activeMenu === id
                    ? 'bg-blue-50 text-blue-700 font-semibold'
                    : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900'
                }`}
              >
                <Icon size={16} className={activeMenu === id ? 'text-blue-600' : 'text-gray-400'} />
                {label}
                {id === 'homework' && (
                  <span className="ml-auto w-5 h-5 bg-red-500 text-white rounded-full text-[10px] font-bold flex items-center justify-center">2</span>
                )}
              </button>
            ))}
          </nav>
          <div className="px-4 pb-4 pt-2 border-t border-gray-100 mt-auto">
            <div className="flex items-center justify-between">
              <span className="text-[10px] text-gray-300 select-none">v2.0.1</span>
              <button onClick={onBack} className="text-xs text-blue-600 font-semibold hover:underline">
                Quay lại K12
              </button>
            </div>
          </div>
        </aside>

        {/* MAIN: either form or panic screen */}
        <main className="flex-1 overflow-y-auto p-6">
          {!isPanic ? (
            submitted ? (
              /* Success state */
              <div className="max-w-2xl mx-auto mt-12 text-center bg-white p-8 rounded-2xl border border-gray-200 shadow-sm animate-in fade-in zoom-in-95 duration-200">
                <div className="w-16 h-16 bg-emerald-100 rounded-full flex items-center justify-center mx-auto mb-4 text-emerald-600">
                  <CheckCircle2 size={36} />
                </div>
                <h2 className="text-xl font-bold text-gray-800 mb-2">Đã Gửi Báo Cáo Bảo Mật Thành Công</h2>
                <p className="text-gray-500 text-sm mb-1">
                  Dữ liệu đã được mã hóa <strong>AES-256-GCM</strong> và giấu tàng hình vào tệp ảnh bằng kỹ thuật <strong>LSB Steganography</strong>.
                </p>
                <p className="text-gray-500 text-sm mb-5">
                  Thầy cô phụ trách sẽ tiếp nhận theo quy trình <strong>Observe Mode</strong> và chỉ can thiệp an toàn theo thang độ lộ.
                </p>
                <div className="inline-flex items-center gap-2 px-4 py-2 bg-blue-50 border border-blue-200 rounded-xl text-xs text-blue-800 font-mono mb-6">
                  <Lock size={13} />
                  Mã hồ sơ bảo mật: <span className="font-bold text-blue-900">RPT-2026-042</span>
                </div>
                <div>
                  <button
                    onClick={() => { setSubmitted(false); setReportText(''); setHasVoice(false); setContactInfo(''); onBack() }}
                    className="px-6 py-2.5 bg-blue-600 text-white rounded-xl text-xs font-bold hover:bg-blue-700 shadow-sm transition-colors"
                  >
                    Hoàn tất & Quay về Trang chủ
                  </button>
                </div>
              </div>
            ) : (
              /* Secret form */
              <div className="max-w-2xl mx-auto">
                {/* Breadcrumb */}
                <div className="flex items-center gap-1.5 text-xs text-gray-400 mb-5">
                  <span>Bài tập về nhà</span>
                  <ChevronRight size={12} />
                  <span className="text-gray-600 font-medium">Nộp bài: Cấp số cộng và Cấp số nhân</span>
                </div>

                <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
                  {/* Card header disguised */}
                  <div className="px-6 py-5 border-b border-gray-100 bg-gradient-to-r from-blue-600 to-indigo-600">
                    <div className="flex items-center justify-between">
                      <div>
                        <div className="flex items-center gap-2 mb-1">
                          <Lock size={14} className="text-blue-200" />
                          <span className="text-blue-200 text-xs font-medium">Bảo mật AES-256-GCM · Zero-Knowledge Client-Side</span>
                        </div>
                        <h2 className="text-white text-lg font-bold">Nộp bài tập: Cấp số cộng (Bảo mật AES-256)</h2>
                        <p className="text-blue-200 text-xs mt-1">Thầy Nguyễn Thành Long · Hạn: Hôm nay, 23:59</p>
                      </div>
                      <div className="w-12 h-12 rounded-xl bg-white/10 flex items-center justify-center">
                        <Shield size={24} className="text-white" />
                      </div>
                    </div>
                  </div>

                  <div className="px-6 py-6 space-y-5">
                    {/* Text area */}
                    <div>
                      <label className="block text-xs font-semibold text-gray-700 mb-2 flex items-center gap-1.5">
                        <PenLine size={12} />
                        Mô tả sự việc <span className="text-gray-400 font-normal">(Dữ liệu sẽ được mã hóa và giấu tàng hình)</span>
                      </label>
                      <textarea
                        value={reportText}
                        onChange={e => setReportText(e.target.value)}
                        rows={5}
                        placeholder="Mô tả sự việc cần bảo vệ... (Dữ liệu sẽ được giấu tàng hình vào ảnh bằng kỹ thuật LSB Steganography)"
                        className="w-full px-4 py-3 text-sm bg-gray-50 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:bg-white placeholder:text-gray-400 resize-none leading-relaxed"
                      />
                      <div className="flex items-center justify-between mt-1.5">
                        <p className="text-[10px] text-gray-400 flex items-center gap-1">
                          <Lock size={9} />
                          Chỉ PhoBERT AI của trường đọc được sau khi giải mã
                        </p>
                        <span className="text-[10px] text-gray-400">{reportText.length}/2000</span>
                      </div>
                    </div>

                    {/* Upload area */}
                    <div>
                      <label className="block text-xs font-semibold text-gray-700 mb-2 flex items-center gap-1.5">
                        <ImageIcon size={12} />
                        Đính kèm bằng chứng <span className="text-gray-400 font-normal">(Ảnh bài tập sẽ được nhúng LSB)</span>
                      </label>
                      <div className="border-2 border-dashed border-gray-200 rounded-xl p-8 text-center hover:border-blue-400 hover:bg-blue-50/30 transition-colors cursor-pointer group">
                        <div className="w-12 h-12 rounded-xl bg-gray-100 group-hover:bg-blue-100 flex items-center justify-center mx-auto mb-3 transition-colors">
                          <Upload size={20} className="text-gray-400 group-hover:text-blue-600" />
                        </div>
                        <p className="text-sm font-semibold text-gray-700 mb-1">Kéo thả ảnh bài tập / bằng chứng vào đây</p>
                        <p className="text-xs text-gray-400">Ảnh sẽ được nhúng LSB Steganography · PNG/JPG, tối đa 5MB</p>
                        <button className="mt-3 px-4 py-1.5 bg-gray-100 hover:bg-gray-200 text-gray-600 rounded-lg text-xs font-medium">
                          Chọn file từ máy tính
                        </button>
                      </div>
                    </div>

                    {/* Voice evidence */}
                    <div>
                      <label className="block text-xs font-semibold text-gray-700 mb-2 flex items-center gap-1.5">
                        <Mic size={12} />
                        Ghi âm bằng chứng giọng nói <span className="text-gray-400 font-normal">(Tối đa 20 giây)</span>
                      </label>
                      <div className={`flex items-center gap-3 p-3.5 rounded-xl border transition-colors ${isRecording ? 'bg-red-50 border-red-200' : hasVoice ? 'bg-emerald-50 border-emerald-200' : 'bg-gray-50 border-gray-200'}`}>
                        <button
                          onClick={toggleRecord}
                          className={`w-10 h-10 rounded-full flex items-center justify-center shrink-0 shadow-sm transition-colors ${
                            isRecording ? 'bg-red-500 hover:bg-red-600 text-white' : hasVoice ? 'bg-emerald-500 hover:bg-emerald-600 text-white' : 'bg-gray-200 hover:bg-gray-300 text-gray-600'
                          }`}
                        >
                          {isRecording ? <Square size={14} /> : hasVoice ? <Play size={14} /> : <Mic size={14} />}
                        </button>
                        <div className="flex-1">
                          {isRecording ? (
                            <>
                              <p className="text-xs font-semibold text-red-700 flex items-center gap-1.5">
                                <span className="w-1.5 h-1.5 bg-red-500 rounded-full animate-pulse" />
                                Đang ghi âm... {recordSecs}s / 20s
                              </p>
                              <div className="mt-1.5 h-1.5 bg-red-200 rounded-full overflow-hidden">
                                <div className="h-full bg-red-500 rounded-full transition-all" style={{ width: `${(recordSecs / 20) * 100}%` }} />
                              </div>
                            </>
                          ) : hasVoice ? (
                            <p className="text-xs font-semibold text-emerald-700">Đã ghi âm {recordSecs}s — Nhấn để nghe lại</p>
                          ) : (
                            <p className="text-xs text-gray-500">Nhấn để bắt đầu ghi âm bằng chứng (tối đa 20s)</p>
                          )}
                        </div>
                        {hasVoice && (
                          <button onClick={() => { setHasVoice(false); setRecordSecs(0) }} className="text-gray-400 hover:text-red-500">
                            <X size={14} />
                          </button>
                        )}
                      </div>
                    </div>

                    {/* Optional contact */}
                    <div>
                      <label className="block text-xs font-semibold text-gray-700 mb-2 flex items-center gap-1.5">
                        <UserCheck size={12} />
                        Thông tin liên hệ tự nguyện <span className="text-gray-400 font-normal">(Không bắt buộc)</span>
                      </label>
                      <input
                        type="text"
                        value={contactInfo}
                        onChange={e => setContactInfo(e.target.value)}
                        placeholder="Để trống nếu muốn ẩn danh 100% · Nhập nếu đồng ý được GVCN liên hệ bí mật..."
                        className="w-full px-4 py-2.5 text-sm bg-gray-50 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:bg-white placeholder:text-gray-400"
                      />
                    </div>

                    {/* Info callout */}
                    <div className="flex items-start gap-3 p-3.5 bg-blue-50 border border-blue-200 rounded-xl">
                      <Info size={15} className="text-blue-600 shrink-0 mt-0.5" />
                      <div>
                        <p className="text-xs font-semibold text-blue-800">Kiến trúc Zero-Knowledge đảm bảo</p>
                        <p className="text-xs text-blue-600 mt-0.5">
                          Server nhà trường chỉ nhận ảnh phong cảnh hoặc bài tập đã mã hóa. Ngay cả quản trị viên IT cũng không đọc được nội dung của bạn nếu không có khóa giải mã.
                        </p>
                      </div>
                    </div>

                    {/* Progress bar when submitting */}
                    {isSubmitting && (
                      <div className="p-3 bg-blue-50 rounded-xl border border-blue-200 space-y-1.5">
                        <div className="flex items-center justify-between text-xs text-blue-800 font-semibold">
                          <span>Đang mã hóa AES-256 & nhúng LSB...</span>
                          <span>{cryptoProgress}%</span>
                        </div>
                        <div className="h-1.5 bg-blue-200 rounded-full overflow-hidden">
                          <div className="h-full bg-blue-600 rounded-full transition-all duration-200" style={{ width: `${cryptoProgress}%` }} />
                        </div>
                      </div>
                    )}

                    {/* Action buttons */}
                    <div className="flex flex-col gap-3 pt-2">
                      <button
                        onClick={handleSubmit}
                        disabled={isSubmitting || reportText.trim().length === 0}
                        className="w-full py-3 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-300 text-white rounded-xl text-sm font-bold shadow-sm transition-colors flex items-center justify-center gap-2"
                      >
                        <Lock size={15} />
                        Gửi nộp bài tập bảo mật (AES-256-GCM + LSB)
                      </button>

                      {/* PANIC BUTTON */}
                      <button
                        onClick={() => setIsPanic(true)}
                        className="w-full py-3.5 bg-red-600 hover:bg-red-700 text-white rounded-xl text-sm font-extrabold shadow-lg transition-colors flex items-center justify-center gap-2 ring-2 ring-red-200 hover:ring-red-300 relative overflow-hidden group"
                      >
                        <AlertTriangle size={16} />
                        KHẨN CẤP / PANIC — Thoát ngay lập tức
                        <span className="ml-auto text-red-200 text-[11px] font-mono bg-red-700/60 px-2 py-0.5 rounded">Ctrl+Shift+X</span>
                      </button>
                    </div>
                  </div>
                </div>
              </div>
            )
          ) : (
            /* PANIC MATH QUIZ SCREEN */
            <div className="max-w-2xl mx-auto">
              <div className="flex items-center gap-1.5 text-xs text-gray-400 mb-5">
                <span>Bài kiểm tra</span>
                <ChevronRight size={12} />
                <span className="text-gray-600 font-medium">Kiểm tra giữa kỳ — Toán học 11</span>
              </div>

              <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
                <div className="px-6 py-4 border-b border-gray-100 bg-blue-600 flex items-center justify-between">
                  <div>
                    <h2 className="text-white font-bold text-lg">Bài kiểm tra Toán học 11</h2>
                    <p className="text-blue-200 text-xs">Chương 3: Cấp số cộng và Cấp số nhân · 45 phút</p>
                  </div>
                  <div className="text-right">
                    <p className="text-blue-200 text-[10px] font-medium">THỜI GIAN CÒN LẠI</p>
                    <p className="text-white font-mono font-bold text-xl">38:45</p>
                  </div>
                </div>

                <div className="px-6 py-5 space-y-6">
                  <div className="p-5 border border-gray-100 rounded-xl bg-gray-50 space-y-3">
                    <div className="flex items-start gap-2">
                      <span className="shrink-0 w-7 h-7 bg-blue-600 text-white rounded-full text-sm font-bold flex items-center justify-center">1</span>
                      <p className="text-sm font-semibold text-gray-800 leading-relaxed pt-0.5">
                        Tính tổng 10 số hạng đầu tiên của cấp số cộng: u₁ = 3, công sai d = 4.
                      </p>
                    </div>
                    <div className="grid grid-cols-2 gap-2 pl-9">
                      {['A. S₁₀ = 210', 'B. S₁₀ = 220', 'C. S₁₀ = 198', 'D. S₁₀ = 240'].map((opt, i) => (
                        <label key={opt} className="flex items-center gap-2.5 p-3 rounded-lg border border-gray-200 hover:border-blue-400 hover:bg-blue-50 cursor-pointer text-sm text-gray-700 transition-colors">
                          <input type="radio" name="q1" defaultChecked={i === 0} className="accent-blue-600" />
                          {opt}
                        </label>
                      ))}
                    </div>
                  </div>

                  <div className="p-5 border border-gray-100 rounded-xl bg-gray-50 space-y-3">
                    <div className="flex items-start gap-2">
                      <span className="shrink-0 w-7 h-7 bg-blue-600 text-white rounded-full text-sm font-bold flex items-center justify-center">2</span>
                      <p className="text-sm font-semibold text-gray-800 leading-relaxed pt-0.5">
                        Cho cấp số nhân: q₁ = 2, công bội q = 3. Tính số hạng thứ 5.
                      </p>
                    </div>
                    <div className="grid grid-cols-2 gap-2 pl-9">
                      {['A. u₅ = 162', 'B. u₅ = 486', 'C. u₅ = 54', 'D. u₅ = 243'].map((opt) => (
                        <label key={opt} className="flex items-center gap-2.5 p-3 rounded-lg border border-gray-200 hover:border-blue-400 hover:bg-blue-50 cursor-pointer text-sm text-gray-700 transition-colors">
                          <input type="radio" name="q2" className="accent-blue-600" />
                          {opt}
                        </label>
                      ))}
                    </div>
                  </div>

                  <div className="flex justify-between items-center pt-2">
                    <button onClick={() => setIsPanic(false)} className="px-4 py-2 border border-gray-200 text-gray-600 rounded-lg text-xs font-semibold hover:bg-gray-50">
                      ← Quay lại
                    </button>
                    <button className="px-6 py-2.5 bg-blue-600 hover:bg-blue-700 text-white rounded-lg text-xs font-bold shadow-sm">
                      Nộp bài & Kết thúc →
                    </button>
                  </div>
                </div>
              </div>
            </div>
          )}
        </main>
      </div>
    </div>
  )
}

// ─────────────────────────────────────────────
// VIEW 3 — AI TEACHER SOC DASHBOARD (DARK)
// ─────────────────────────────────────────────
function TeacherDashboard({ onOpenPolicyModal }: { onOpenPolicyModal: () => void }) {
  const [selectedId, setSelectedId] = useState('RPT-2024-041')
  const [isPlayingAudio, setIsPlayingAudio] = useState(false)
  
  // Real-time SLA Countdowns (in seconds)
  const [slaTimers, setSlaTimers] = useState<Record<string, number>>({
    'RPT-2024-041': 75000,
    'RPT-2024-040': 158400,
    'RPT-2024-039': 160000,
  })

  // Per-incident status & exposure level selection
  const [incidentMeta, setIncidentMeta] = useState<Record<string, { status: IncidentStatus; exposure: number }>>({
    'RPT-2024-041': { status: 'pending', exposure: 0 },
    'RPT-2024-040': { status: 'pending', exposure: 1 },
    'RPT-2024-039': { status: 'monitoring', exposure: 1 },
  })

  // SLA countdown timer
  useEffect(() => {
    const intv = setInterval(() => {
      setSlaTimers(prev => {
        const next = { ...prev }
        for (const k in next) {
          if (next[k] > 0) next[k] -= 1
        }
        return next
      })
    }, 1000)
    return () => clearInterval(intv)
  }, [])

  const formatSla = (secs: number) => {
    const h = Math.floor(secs / 3600)
    const m = Math.floor((secs % 3600) / 60)
    const s = secs % 60
    return `${h}h ${m < 10 ? '0' : ''}${m}m ${s < 10 ? '0' : ''}${s}s`
  }

  const selected = INCIDENTS.find(i => i.id === selectedId) ?? INCIDENTS[0]
  const currentMeta = incidentMeta[selected.id] ?? { status: 'pending', exposure: selected.defaultExposure }
  const currentExposureObj = EXPOSURE_LEVELS[currentMeta.exposure] ?? EXPOSURE_LEVELS[0]

  const setStatus = (id: string, status: IncidentStatus) => {
    setIncidentMeta(prev => ({
      ...prev,
      [id]: { ...(prev[id] ?? { status: 'pending', exposure: 0 }), status },
    }))
  }

  const setExposure = (id: string, exp: number) => {
    setIncidentMeta(prev => ({
      ...prev,
      [id]: { ...(prev[id] ?? { status: 'pending', exposure: 0 }), exposure: exp },
    }))
  }

  const levelColor: Record<number, { badge: string; dot: string; row: string }> = {
    4: { badge: 'bg-red-500/20 text-red-400 border-red-500/30', dot: 'bg-red-500', row: 'border-l-red-500' },
    3: { badge: 'bg-orange-500/20 text-orange-400 border-orange-500/30', dot: 'bg-orange-500', row: 'border-l-orange-500' },
    2: { badge: 'bg-yellow-500/20 text-yellow-400 border-yellow-500/30', dot: 'bg-yellow-500', row: 'border-l-yellow-400' },
    1: { badge: 'bg-blue-500/20 text-blue-400 border-blue-500/30', dot: 'bg-blue-500', row: 'border-l-blue-500' },
  }

  const heatColor: Record<string, string> = {
    critical: 'bg-red-500/80 text-white',
    high: 'bg-orange-500/80 text-white',
    medium: 'bg-yellow-500/60 text-slate-100',
    low: 'bg-blue-500/40 text-slate-200',
    safe: 'bg-emerald-500/40 text-slate-200',
  }

  return (
    <div className="flex flex-col h-screen bg-slate-900 text-slate-100">
      {/* ── DARK HEADER ── */}
      <header className="h-16 bg-slate-950 border-b border-slate-800 flex items-center px-5 shrink-0 z-20">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-blue-600 to-indigo-700 flex items-center justify-center shadow-lg">
            <Shield size={16} className="text-white" />
          </div>
          <div>
            <div className="text-sm font-extrabold text-white leading-none">K12Online Admin SOC</div>
            <div className="text-[10px] text-slate-400 leading-none mt-0.5">Phân hệ STEG-SHIELD AI · Giám sát & Điều phối sớm</div>
          </div>
        </div>

        <div className="ml-6 flex items-center gap-1 bg-emerald-500/10 border border-emerald-500/30 px-3 py-1.5 rounded-full">
          <span className="w-1.5 h-1.5 bg-emerald-400 rounded-full animate-pulse" />
          <span className="text-[11px] font-semibold text-emerald-400">PhoBERT v4 AI — Online (CUDA) · Macro F1: 0.812</span>
        </div>

        <div className="ml-auto flex items-center gap-3">
          {/* Policy modal button */}
          <button
            onClick={onOpenPolicyModal}
            className="flex items-center gap-1.5 px-3 py-1.5 bg-slate-800 hover:bg-slate-700 border border-slate-700 rounded-lg text-[11px] font-semibold text-slate-300 transition-colors"
          >
            <Scale size={13} className="text-emerald-400" />
            Chính sách NĐ 13/2023
          </button>

          <div className="flex items-center gap-1.5 px-3 py-1.5 bg-red-500/10 border border-red-500/30 rounded-full">
            <AlertTriangle size={12} className="text-red-400" />
            <span className="text-[11px] font-semibold text-red-400">3 vụ trong danh sách</span>
          </div>

          <button className="relative w-9 h-9 flex items-center justify-center rounded-full hover:bg-slate-800 text-slate-400">
            <Bell size={18} />
            <span className="absolute top-1.5 right-1.5 w-2 h-2 bg-red-500 rounded-full border border-slate-950" />
          </button>
          <Avatar name="GVCN Tổ Tư Vấn" size="sm" />
        </div>
      </header>

      {/* ── BODY ── */}
      <div className="flex flex-1 overflow-hidden">
        {/* ── LEFT: Sidebar nav + 3-Tier Alert + Heatmap ── */}
        <aside className="w-80 bg-slate-950/70 border-r border-slate-800 flex flex-col shrink-0 overflow-y-auto">
          {/* Stats strip */}
          <div className="grid grid-cols-3 gap-px border-b border-slate-800">
            {[
              { label: 'Tổng vụ', value: '41', color: 'text-white' },
              { label: 'Theo dõi', value: '1', color: 'text-blue-400' },
              { label: 'Chờ can thiệp', value: '2', color: 'text-red-400' },
            ].map(({ label, value, color }) => (
              <div key={label} className="p-3 text-center bg-slate-900/50">
                <p className={`text-lg font-extrabold ${color}`}>{value}</p>
                <p className="text-[10px] text-slate-500 leading-tight">{label}</p>
              </div>
            ))}
          </div>

          {/* 3-TIER EARLY WARNING SYSTEM */}
          <div className="p-3.5 border-b border-slate-800 bg-slate-900/40">
            <div className="flex items-center gap-1.5 mb-2.5">
              <Zap size={14} className="text-amber-400" />
              <h3 className="text-xs font-bold text-slate-200 uppercase tracking-wide">3 Tầng Cảnh Báo Sớm</h3>
            </div>
            <div className="space-y-2">
              {/* Tier 1 */}
              <div className="p-2 bg-slate-950 rounded-lg border border-red-500/30 flex items-start gap-2">
                <span className="w-2 h-2 rounded-full bg-red-500 mt-1 shrink-0 animate-ping" />
                <div className="min-w-0">
                  <div className="flex items-center justify-between">
                    <p className="text-[11px] font-bold text-red-300">Tầng 1: Điều phối SLA</p>
                    <span className="text-[9px] text-red-400 font-mono">20h 50m</span>
                  </div>
                  <p className="text-[10px] text-slate-400 truncate">RPT-041: Tuýp sắt bãi đất trống</p>
                </div>
              </div>
              {/* Tier 2 */}
              <div className="p-2 bg-slate-950 rounded-lg border border-amber-500/30 flex items-start gap-2">
                <span className="w-2 h-2 rounded-full bg-amber-400 mt-1 shrink-0" />
                <div className="min-w-0">
                  <div className="flex items-center justify-between">
                    <p className="text-[11px] font-bold text-amber-300">Tầng 2: Xu hướng Lớp</p>
                    <span className="text-[9px] text-amber-400">+14% tuần</span>
                  </div>
                  <p className="text-[10px] text-slate-400 truncate">10A1 đột biến nguy cơ xung đột</p>
                </div>
              </div>
              {/* Tier 3 */}
              <div className="p-2 bg-slate-950 rounded-lg border border-emerald-500/30 flex items-start gap-2">
                <span className="w-2 h-2 rounded-full bg-emerald-400 mt-1 shrink-0" />
                <div className="min-w-0">
                  <div className="flex items-center justify-between">
                    <p className="text-[11px] font-bold text-emerald-300">Tầng 3: An toàn Hệ thống</p>
                    <span className="text-[9px] text-emerald-400">100% OK</span>
                  </div>
                  <p className="text-[10px] text-slate-400 truncate">Zero-Knowledge AES-256 xác thực</p>
                </div>
              </div>
            </div>
          </div>

          {/* Heatmap */}
          <div className="p-3.5 border-b border-slate-800">
            <div className="flex items-center gap-2 mb-2.5">
              <BarChart3 size={14} className="text-blue-400" />
              <h3 className="text-xs font-bold text-slate-200 uppercase tracking-wide">School Risk Heatmap</h3>
            </div>
            <div className="grid grid-cols-2 gap-2">
              {HEATMAP.map(({ class: cls, risk, trend, status }) => (
                <div key={cls} className={`p-2.5 rounded-lg ${heatColor[status]} flex flex-col`}>
                  <div className="flex items-center justify-between">
                    <span className="text-[11px] font-bold">{cls}</span>
                    <span className="text-[10px] opacity-80">{trend}</span>
                  </div>
                  <div className="mt-1.5 h-1 bg-white/20 rounded-full overflow-hidden">
                    <div className="h-full bg-white/70 rounded-full" style={{ width: `${risk}%` }} />
                  </div>
                  <span className="text-[10px] mt-0.5 opacity-70">{risk}% rủi ro</span>
                </div>
              ))}
            </div>
          </div>

          {/* Incident inbox */}
          <div className="flex-1 overflow-y-auto">
            <div className="px-4 py-3 flex items-center justify-between sticky top-0 bg-slate-950/90 backdrop-blur-sm border-b border-slate-800/50">
              <span className="text-xs font-bold text-slate-300 uppercase tracking-wide">Hộp thư báo cáo</span>
              <span className="text-[10px] text-slate-500">Mới nhất</span>
            </div>
            {INCIDENTS.map(inc => {
              const lc = levelColor[inc.level]
              const isSel = inc.id === selectedId
              const meta = incidentMeta[inc.id] ?? { status: 'pending', exposure: inc.defaultExposure }
              const timeLeft = slaTimers[inc.id] ?? inc.initialSlaSecs

              return (
                <button
                  key={inc.id}
                  onClick={() => setSelectedId(inc.id)}
                  className={`w-full text-left p-4 border-l-4 border-b border-slate-800/50 transition-colors ${lc.row} ${isSel ? 'bg-slate-800' : 'hover:bg-slate-800/50'}`}
                >
                  <div className="flex items-center gap-2 mb-1">
                    <span className={`w-1.5 h-1.5 rounded-full ${lc.dot} shrink-0`} />
                    <span className="text-[11px] font-bold text-slate-200">{inc.id}</span>
                    <span className={`ml-auto text-[10px] font-semibold px-1.5 py-0.5 rounded-full border ${lc.badge}`}>
                      Cấp {inc.level}
                    </span>
                  </div>

                  {/* Status Indicator */}
                  <div className="mb-1">
                    {meta.status === 'monitoring' ? (
                      <span className="inline-flex items-center gap-1 text-[9px] font-bold px-1.5 py-0.5 rounded bg-blue-500/20 text-blue-300 border border-blue-500/30">
                        <Eye size={10} /> Đang theo dõi (Observe)
                      </span>
                    ) : meta.status === 'dispatched' ? (
                      <span className="inline-flex items-center gap-1 text-[9px] font-bold px-1.5 py-0.5 rounded bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
                        <Check size={10} /> Đã phê duyệt can thiệp
                      </span>
                    ) : (
                      <span className="inline-flex items-center gap-1 text-[9px] font-bold px-1.5 py-0.5 rounded bg-amber-500/20 text-amber-300 border border-amber-500/30">
                        <Clock size={10} /> Chờ xử lý
                      </span>
                    )}
                  </div>

                  <p className="text-xs font-semibold text-slate-300 mb-1">Lớp {inc.class} · {inc.levelLabel}</p>
                  <p className="text-[11px] text-slate-500 leading-relaxed line-clamp-2">{inc.preview}</p>
                  <div className="flex items-center gap-3 mt-2">
                    <span className="text-[10px] text-slate-500">{inc.time}</span>
                    <span className="text-[10px] text-amber-400 font-mono font-medium">SLA: {formatSla(timeLeft)}</span>
                    {inc.hasVoice && <span className="flex items-center gap-0.5 text-[10px] text-blue-400"><Volume2 size={8} />Có voice</span>}
                  </div>
                </button>
              )
            })}
          </div>
        </aside>

        {/* ── RIGHT: AI Analysis Panel ── */}
        <main className="flex-1 overflow-y-auto p-6 space-y-5">
          {/* Panel header */}
          <div className="flex items-center justify-between">
            <div>
              <div className="flex items-center gap-2 mb-1">
                <Cpu size={16} className="text-blue-400" />
                <h2 className="text-base font-bold text-white">PhoBERT AI Analysis & XAI</h2>
                <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full border ${levelColor[selected.level].badge}`}>
                  {selected.levelLabel}
                </span>
                {currentMeta.status === 'monitoring' && (
                  <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-blue-500/20 text-blue-300 border border-blue-500/40 flex items-center gap-1">
                    <Eye size={10} /> Observe Mode (Chỉ ghi nhận)
                  </span>
                )}
                {currentMeta.status === 'dispatched' && (
                  <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-emerald-500/20 text-emerald-300 border border-emerald-500/40 flex items-center gap-1">
                    <ShieldCheck size={10} /> Đã kích hoạt can thiệp
                  </span>
                )}
              </div>
              <p className="text-xs text-slate-400 font-mono">{selected.id} · Lớp {selected.class} · {selected.time}</p>
            </div>
            <div className="flex items-center gap-2">
              <div className="flex items-center gap-1.5 text-[11px] text-emerald-400 bg-emerald-500/10 border border-emerald-500/20 px-3 py-1.5 rounded-lg">
                <Lock size={10} />
                Khóa giải mã: Hợp lệ
              </div>
              <div className="text-[11px] text-orange-400 bg-orange-500/10 border border-orange-500/20 px-3 py-1.5 rounded-lg font-mono font-bold flex items-center gap-1">
                <Clock size={12} />
                SLA: {formatSla(slaTimers[selected.id] ?? selected.initialSlaSecs)}
              </div>
            </div>
          </div>

          {/* Decrypted content */}
          <div className="bg-slate-800/60 border border-slate-700/50 rounded-xl p-5 space-y-3">
            <p className="text-[11px] font-semibold text-slate-400 uppercase tracking-wide">
              Nội dung bằng chứng giải mã (Client-Side Zero-Knowledge)
            </p>
            <p className="text-sm text-slate-200 leading-relaxed">
              {selected.full.split(new RegExp(`(${selected.keywords.join('|')})`, 'g')).map((part, i) =>
                selected.keywords.includes(part)
                  ? <mark key={i} className="bg-red-500/30 text-red-300 font-bold px-1 py-0.5 rounded border border-red-500/40 not-italic">{part}</mark>
                  : <span key={i}>{part}</span>
              )}
            </p>
            <p className="text-[10px] text-red-400 flex items-center gap-1.5">
              <span className="w-2 h-2 bg-red-500 rounded-full" />
              Từ khóa tô đỏ = PhoBERT nhận diện nguy cơ cao trong ngữ cảnh học sinh Việt Nam.
            </p>
          </div>

          {/* Toxic keywords & Model Metrics */}
          <div className="bg-slate-800/60 border border-slate-700/50 rounded-xl p-5">
            <div className="flex items-center gap-2 mb-4">
              <AlertCircle size={15} className="text-red-400" />
              <h3 className="text-sm font-bold text-white">Trích xuất Từ khóa & Độ tin cậy Mô hình</h3>
              <span className="ml-auto text-[10px] text-slate-400 font-mono">PhoBERT v4 Fine-tuned · Macro F1: 0.812 · Kappa: 0.76</span>
            </div>
            <div className="flex flex-wrap gap-2">
              {selected.keywords.map(kw => (
                <span key={kw} className="flex items-center gap-1.5 px-3 py-1.5 bg-red-500/10 border border-red-500/30 text-red-300 text-xs font-semibold rounded-full">
                  <span className="w-1 h-1 bg-red-500 rounded-full" />
                  {kw}
                </span>
              ))}
              <span className="flex items-center gap-1.5 px-3 py-1.5 bg-orange-500/10 border border-orange-500/30 text-orange-300 text-xs font-semibold rounded-full">
                <span className="w-1 h-1 bg-orange-500 rounded-full" />
                hành vi đe dọa
              </span>
            </div>
            <div className="mt-4 grid grid-cols-4 gap-3">
              {[
                { label: 'Mức độ', value: selected.level === 4 ? 'Vật lý' : selected.level === 3 ? 'Tống tiền' : 'Tinh thần', color: 'text-red-400' },
                { label: 'Độ tin cậy AI', value: selected.level === 4 ? '95.4%' : selected.level === 3 ? '89.2%' : '84.6%', color: 'text-blue-400' },
                { label: 'Recall Cấp ' + selected.level, value: selected.level === 4 ? '91.8%' : selected.level === 3 ? '86.4%' : '82.0%', color: 'text-emerald-400' },
                { label: 'Thời gian suy luận', value: '18ms (CUDA)', color: 'text-indigo-400' },
              ].map(({ label, value, color }) => (
                <div key={label} className="p-3 bg-slate-900/60 rounded-lg text-center">
                  <p className={`text-base font-extrabold ${color}`}>{value}</p>
                  <p className="text-[10px] text-slate-500 mt-0.5">{label}</p>
                </div>
              ))}
            </div>
          </div>

          {/* Audio player */}
          {selected.hasVoice && (
            <div className="bg-slate-800/60 border border-slate-700/50 rounded-xl p-4 flex items-center gap-4">
              <div className="w-10 h-10 rounded-full bg-blue-600 flex items-center justify-center shrink-0">
                <Volume2 size={16} className="text-white" />
              </div>
              <div className="flex-1">
                <p className="text-xs font-semibold text-slate-200 mb-1">Bằng chứng giọng nói (Giải mã từ LSB ảnh)</p>
                <div className="flex items-center gap-2">
                  <div className="flex-1 h-1.5 bg-slate-700 rounded-full overflow-hidden">
                    <div className={`h-full bg-blue-500 rounded-full transition-all ${isPlayingAudio ? 'animate-pulse' : ''}`} style={{ width: isPlayingAudio ? '45%' : '0%' }} />
                  </div>
                  <span className="text-[10px] text-slate-500 font-mono">{isPlayingAudio ? '0:03' : '0:00'} / 0:12</span>
                </div>
              </div>
              <button
                onClick={() => setIsPlayingAudio(p => !p)}
                className="px-3 py-1.5 bg-blue-600 hover:bg-blue-500 text-white rounded-lg text-xs font-bold flex items-center gap-1.5 shrink-0"
              >
                {isPlayingAudio ? <><Square size={11} />Dừng</> : <><Play size={11} />Nghe</>}
              </button>
            </div>
          )}

          {/* ── THANG ĐỘ LỘ 0–3 INTERACTIVE SELECTOR ── */}
          <div className="bg-slate-800/60 border border-slate-700/50 rounded-xl p-5 space-y-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <EyeOff size={15} className="text-amber-400" />
                <h3 className="text-sm font-bold text-white">Thang Độ Lộ Can Thiệp (Exposure Scale 0–3)</h3>
              </div>
              <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full border ${currentExposureObj.badgeCls}`}>
                {currentExposureObj.name}
              </span>
            </div>
            <p className="text-[11px] text-slate-400">
              Chọn mức độ can thiệp tương ứng để bảo vệ an toàn danh tính tối đa cho người báo cáo:
            </p>
            <div className="grid grid-cols-4 gap-2">
              {EXPOSURE_LEVELS.map(exp => {
                const isCurrent = exp.level === currentMeta.exposure
                return (
                  <button
                    key={exp.level}
                    onClick={() => setExposure(selected.id, exp.level)}
                    className={`p-2.5 rounded-xl border text-left transition-all ${
                      isCurrent
                        ? 'bg-slate-700/80 border-blue-400 ring-2 ring-blue-500/30'
                        : 'bg-slate-900/50 border-slate-800 hover:bg-slate-800'
                    }`}
                  >
                    <div className="flex items-center gap-1.5 mb-1">
                      <span className={`w-2 h-2 rounded-full ${exp.dotCls}`} />
                      <span className="text-xs font-bold text-slate-200">Mức {exp.level}</span>
                    </div>
                    <p className="text-[10px] text-slate-400 line-clamp-1">{exp.short}</p>
                  </button>
                )
              })}
            </div>
            <p className="text-[11px] text-slate-300 bg-slate-900/60 p-2.5 rounded-lg border border-slate-800">
              💡 <strong>Đặc tả Mức {currentExposureObj.level}:</strong> {currentExposureObj.desc}
            </p>
          </div>

          {/* ── BLIND INTERVENTION SCRIPT ── */}
          <div className="bg-emerald-950/40 border-2 border-emerald-500/40 rounded-xl p-5 space-y-4 shadow-lg shadow-emerald-500/5">
            <div className="flex items-center gap-2">
              <div className="w-8 h-8 rounded-lg bg-emerald-500/20 flex items-center justify-center">
                <Sparkles size={16} className="text-emerald-400" />
              </div>
              <div>
                <h3 className="text-sm font-extrabold text-emerald-300">Kịch bản can thiệp mù (Blind Intervention Script)</h3>
                <p className="text-[10px] text-emerald-500">Tự động cấu hình theo Thang độ lộ {currentExposureObj.level} · Bảo vệ danh tính 100%</p>
              </div>
              <span className="ml-auto text-[10px] font-bold text-emerald-400 bg-emerald-500/10 border border-emerald-500/20 px-2 py-1 rounded-full">
                Mức độ lộ an toàn: {currentExposureObj.level} / 3
              </span>
            </div>

            <div className="p-4 bg-emerald-900/30 rounded-xl border border-emerald-500/20">
              <p className="text-xs font-bold text-emerald-300 mb-2 flex items-center gap-1.5">
                <Shield size={12} />
                Nguyên tắc CỐT LÕI: Tuyệt đối không gọi học sinh lên văn phòng đối chất
              </p>
              <p className="text-xs text-emerald-100/80 leading-relaxed">
                Hành động can thiệp phải mang <strong>nhãn trung tính</strong> (kiểm tra nề nếp định kỳ, chuyên đề lớp) để kẻ bắt nạt không thể suy đoán nguồn tin.
              </p>
            </div>

            {/* Dynamic steps according to exposure level */}
            <div className="space-y-2">
              {currentExposureObj.actions.map((step, idx) => (
                <div key={idx} className="flex items-start gap-3">
                  <div className="w-5 h-5 rounded-full bg-emerald-500/20 text-emerald-400 font-bold text-[10px] flex items-center justify-center shrink-0 mt-0.5">
                    {idx + 1}
                  </div>
                  <p className="text-xs text-slate-300 leading-relaxed">{step}</p>
                </div>
              ))}
            </div>

            {/* 3 ACTION BUTTONS (Observe Mode + Approval + Emergency) */}
            <div className="flex flex-col sm:flex-row gap-3 pt-2">
              {/* Observe Mode Button */}
              <button
                onClick={() => setStatus(selected.id, 'monitoring')}
                className={`flex-1 py-2.5 rounded-lg text-xs font-bold flex items-center justify-center gap-2 transition-all border ${
                  currentMeta.status === 'monitoring'
                    ? 'bg-blue-600 text-white border-blue-400 shadow-md ring-2 ring-blue-400/30'
                    : 'bg-slate-800 hover:bg-slate-700 text-blue-300 border-slate-700'
                }`}
              >
                <Eye size={13} />
                Chỉ ghi nhận (Observe Mode)
              </button>

              {/* Approve Intervention */}
              <button
                onClick={() => setStatus(selected.id, 'dispatched')}
                className={`flex-1 py-2.5 rounded-lg text-xs font-bold flex items-center justify-center gap-2 transition-all border ${
                  currentMeta.status === 'dispatched'
                    ? 'bg-emerald-600 text-white border-emerald-400 shadow-md ring-2 ring-emerald-400/30'
                    : 'bg-emerald-700/80 hover:bg-emerald-600 text-white border-emerald-600'
                }`}
              >
                <CheckCircle2 size={13} />
                Phê duyệt can thiệp (Mức {currentExposureObj.level})
              </button>

              {/* Emergency Level 4 */}
              {selected.level === 4 && (
                <button
                  onClick={() => {
                    setStatus(selected.id, 'dispatched')
                    alert(`ĐÃ KÍCH HOẠT QUY TRÌNH KHẨN CẤP:\n- Báo cáo Hiệu trưởng THPT Dương Văn Thì\n- Báo cáo Đội bảo vệ tuần tra bãi đất trống lúc 16h45\n- Thiết lập đường dây nóng phòng ngừa thương tích.`)
                  }}
                  className="py-2.5 px-4 bg-red-600 hover:bg-red-500 text-white rounded-lg text-xs font-bold flex items-center justify-center gap-2 transition-colors shadow-md shadow-red-500/20"
                >
                  <AlertTriangle size={13} />
                  Khẩn cấp Cấp 4 (Phối hợp BGH/Bảo vệ)
                </button>
              )}
            </div>
          </div>
        </main>
      </div>
    </div>
  )
}

// ─────────────────────────────────────────────
// FAB SWITCHER (Floating Action Button)
// ─────────────────────────────────────────────
function FABSwitcher({
  view,
  setView,
  onOpenABModal,
  onOpenPolicyModal,
}: {
  view: View
  setView: (v: View) => void
  onOpenABModal: () => void
  onOpenPolicyModal: () => void
}) {
  const [open, setOpen] = useState(false)

  const items: { v: View; icon: React.ReactNode; label: string; cls: string }[] = [
    { v: 'student', icon: <GraduationCap size={15} />, label: 'Học sinh (Decoy)', cls: 'bg-blue-600 hover:bg-blue-500' },
    { v: 'secret', icon: <Shield size={15} />, label: 'Form Báo cáo Ẩn', cls: 'bg-indigo-600 hover:bg-indigo-500' },
    { v: 'teacher', icon: <Cpu size={15} />, label: 'AI Teacher SOC', cls: 'bg-slate-700 hover:bg-slate-600' },
  ]

  return (
    <div className="fixed bottom-6 right-6 z-[9999] flex flex-col items-end gap-2">
      {open && (
        <div className="flex flex-col items-end gap-1.5 mb-1 animate-in fade-in slide-in-from-bottom-2 duration-150">
          <div className="px-3 py-1 bg-slate-800/90 backdrop-blur text-[10px] text-slate-300 font-semibold rounded-full border border-slate-700 mb-1 flex items-center gap-1.5">
            <span>CHẾ ĐỘ TRÌNH DIỄN · ALT+1/2/3</span>
          </div>

          <button
            onClick={() => { onOpenABModal(); setOpen(false) }}
            className="flex items-center gap-2 px-4 py-2 rounded-full text-white text-xs font-bold shadow-lg bg-amber-600 hover:bg-amber-500 transition-all"
          >
            <Scale size={14} />
            Mở Demo Hùng biện A/B
          </button>

          <button
            onClick={() => { onOpenPolicyModal(); setOpen(false) }}
            className="flex items-center gap-2 px-4 py-2 rounded-full text-white text-xs font-bold shadow-lg bg-emerald-600 hover:bg-emerald-500 transition-all"
          >
            <ShieldCheck size={14} />
            Chính sách NĐ 13/2023
          </button>

          {items.map(({ v, icon, label, cls }) => (
            <button
              key={v}
              onClick={() => { setView(v); setOpen(false) }}
              className={`flex items-center gap-2 px-4 py-2.5 rounded-full text-white text-xs font-bold shadow-lg transition-all ${cls} ${view === v ? 'ring-2 ring-white/50 scale-105' : ''}`}
            >
              {icon}
              {label}
              {view === v && <span className="w-1.5 h-1.5 bg-white rounded-full ml-1" />}
            </button>
          ))}
        </div>
      )}
      <button
        onClick={() => setOpen(o => !o)}
        className={`w-14 h-14 rounded-full shadow-2xl flex items-center justify-center transition-all border-2 ${
          open
            ? 'bg-slate-800 border-slate-600 rotate-45'
            : 'bg-blue-600 border-blue-500 hover:bg-blue-500 hover:scale-105'
        }`}
        title="Chuyển góc nhìn trình diễn"
      >
        {open ? <X size={22} className="text-white" /> : <Layers size={20} className="text-white" />}
      </button>
    </div>
  )
}

// ─────────────────────────────────────────────
// ROOT PAGE
// ─────────────────────────────────────────────
export default function Page() {
  const [view, setView] = useState<View>('student')
  const [showABModal, setShowABModal] = useState(false)
  const [showPolicyModal, setShowPolicyModal] = useState(false)

  // Keyboard shortcuts Alt+1/2/3
  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      if (e.altKey && e.key === '1') setView('student')
      if (e.altKey && e.key === '2') setView('secret')
      if (e.altKey && e.key === '3') setView('teacher')
    }
    window.addEventListener('keydown', handler)
    return () => window.removeEventListener('keydown', handler)
  }, [])

  return (
    <div className="relative font-sans antialiased">
      {view === 'student' && (
        <StudentDashboard
          onTriggerSecret={() => setView('secret')}
          onOpenABModal={() => setShowABModal(true)}
        />
      )}
      {view === 'secret' && <SecretReportForm onBack={() => setView('student')} />}
      {view === 'teacher' && <TeacherDashboard onOpenPolicyModal={() => setShowPolicyModal(true)} />}

      <ABComparisonModal isOpen={showABModal} onClose={() => setShowABModal(false)} />
      <DataPolicyModal isOpen={showPolicyModal} onClose={() => setShowPolicyModal(false)} />

      <FABSwitcher
        view={view}
        setView={setView}
        onOpenABModal={() => setShowABModal(true)}
        onOpenPolicyModal={() => setShowPolicyModal(true)}
      />
    </div>
  )
}
