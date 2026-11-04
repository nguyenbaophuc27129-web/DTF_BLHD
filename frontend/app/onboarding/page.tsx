/**
 * STEG-SHIELD — Onboarding & Triển khai trường mới trong 30 phút
 * Minh chứng tính khả thi (Feasibility): "Không cần cài App — Triển khai 10.000 trường chi phí ~0đ"
 */
'use client'

import { useState, useMemo } from 'react'
import Link from 'next/link'
import { motion } from 'framer-motion'
import { QRCodeSVG } from 'qrcode.react'
import {
  Shield, CheckCircle2, Copy, Download, Printer, ArrowRight,
  ExternalLink, Key, Sparkles, Building2, Terminal, HelpCircle,
} from 'lucide-react'

const DEFAULT_SLUG = 'thpt-duong-van-thi'
const DEFAULT_NAME = 'THPT Dương Văn Thì'

const STEPS = [
  {
    step: 1,
    title: 'Khởi tạo hồ sơ & Tên định danh (Slug)',
    desc: 'Đăng ký slug trường duy nhất (vd: dvt-pilot, thpt-duong-van-thi). Hệ thống tự sinh muối KDF salt chuẩn mật mã học.',
    time: '3 phút',
  },
  {
    step: 2,
    title: 'Bàn giao Mã bảo mật trường (Private Key)',
    desc: 'Mã bảo mật chỉ do Hiệu trưởng / Tổ tư vấn tâm lý nắm giữ. Server KHÔNG BAO GIỜ lưu mã này (Mô hình Zero-Knowledge).',
    time: '5 phút',
  },
  {
    step: 3,
    title: 'In Poster & Phát hành mã QR tiếp nhận',
    desc: 'Tải poster chuẩn A4 có mã QR bảo mật dán tại bảng tin lớp học, thư viện, hoặc cổng học liệu trực tuyến.',
    time: '5 phút',
  },
  {
    step: 4,
    title: 'Nhúng script tàng hình 3KB (embed.js)',
    desc: 'Dán 1 dòng mã vào chân trang website trường hiện có (không cần thay đổi giao diện, không tốn tài nguyên server).',
    time: '5 phút',
  },
  {
    step: 5,
    title: 'Tập huấn nhanh Ban tư vấn & Ban giám hiệu',
    desc: 'Quy trình giải mã bằng chứng trên máy, đọc nhãn PhoBERT XAI tô đỏ, và kích hoạt kịch bản can thiệp trắng độ lộ 0–1.',
    time: '10 phút',
  },
  {
    step: 6,
    title: 'Thử nghiệm gửi báo cáo test đầu tiên',
    desc: 'Gửi 1 báo cáo thử nghiệm, xác minh cảnh báo SMS & Email đến điện thoại Ban giám hiệu trong vòng dưới 60 giây.',
    time: '2 phút',
  },
]

export default function OnboardingPage() {
  const [schoolSlug, setSchoolSlug] = useState(DEFAULT_SLUG)
  const [schoolName, setSchoolName] = useState(DEFAULT_NAME)
  const [copiedScript, setCopiedScript] = useState(false)
  const [completedSteps, setCompletedSteps] = useState<number[]>([1, 2])

  const targetUrl = useMemo(() => {
    if (typeof window !== 'undefined') {
      return `${window.location.origin}/secure-portal?school=${encodeURIComponent(schoolSlug)}`
    }
    return `https://stegshield.vn/secure-portal?school=${encodeURIComponent(schoolSlug)}`
  }, [schoolSlug])

  const embedCode = useMemo(() => {
    return `<script src="https://stegshield.vn/embed.js" data-portal="/secure-portal?school=${schoolSlug}" defer></script>`
  }, [schoolSlug])

  const handleCopyScript = () => {
    navigator.clipboard.writeText(embedCode)
    setCopiedScript(true)
    setTimeout(() => setCopiedScript(false), 2000)
  }

  const toggleStep = (stepNum: number) => {
    setCompletedSteps((prev) =>
      prev.includes(stepNum) ? prev.filter((s) => s !== stepNum) : [...prev, stepNum]
    )
  }

  const handlePrint = () => {
    window.print()
  }

  return (
    <div className="min-h-screen bg-slate-50 text-slate-800 pb-16">
      {/* Header */}
      <header className="bg-white border-b border-slate-200 sticky top-0 z-30">
        <div className="max-w-6xl mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-blue-600 flex items-center justify-center text-white shadow-sm">
              <Shield size={22} />
            </div>
            <div>
              <h1 className="font-bold text-slate-900 text-lg leading-tight">
                STEG-SHIELD Onboarding Center
              </h1>
              <p className="text-xs text-slate-500">
                Quy trình triển khai tiếp nhận an toàn cho trường học mới trong 30 phút
              </p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <Link
              href="/dashboard"
              className="text-xs font-semibold px-4 py-2 border border-slate-200 rounded-lg hover:bg-slate-50 transition"
            >
              Vào Dashboard
            </Link>
            <Link
              href="/secure-portal"
              className="text-xs font-semibold px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition"
            >
              Mở cổng báo cáo
            </Link>
          </div>
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-4 py-8 space-y-8">
        {/* Banner 3 KHÔNG */}
        <div className="bg-gradient-to-r from-blue-900 via-indigo-900 to-slate-900 rounded-2xl p-6 text-white shadow-lg">
          <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-blue-300 mb-2">
            <Sparkles size={16} /> Tiêu chuẩn Khả thi Quốc tế (Feasibility)
          </div>
          <h2 className="text-2xl font-black mb-2">
            Triển khai nhanh chóng — Chi phí bằng 0 — Bảo mật tuyệt đối
          </h2>
          <p className="text-sm text-blue-100 max-w-3xl leading-relaxed mb-6">
            Không cần học sinh cài đặt ứng dụng. Không cần nhà trường đầu tư máy chủ chuyên dụng.
            Toàn bộ cơ chế mã hóa AES-256 và giấu tin LSB được thực thi phía rìa (Edge Computing)
            giúp nhân rộng ra hàng ngàn trường học trên toàn quốc với chi phí gần như 0 đồng.
          </p>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 pt-4 border-t border-white/10 text-xs">
            <div className="bg-white/10 p-3 rounded-xl backdrop-blur-xs">
              <p className="font-bold text-amber-300 uppercase mb-1">1. KHÔNG CẦN CÀI APP</p>
              <p className="text-blue-100">
                Nhúng script 3KB vô hình vào website trường, học sinh dùng ngay trên trình duyệt điện thoại.
              </p>
            </div>
            <div className="bg-white/10 p-3 rounded-xl backdrop-blur-xs">
              <p className="font-bold text-emerald-300 uppercase mb-1">2. KHÔNG LƯU TRỮ TRUNG TÂM</p>
              <p className="text-blue-100">
                Server chỉ đóng vai trò bưu điện lưu trữ ảnh cover, không giữ chìa khóa, hacker chiếm quyền cũng vô ích.
              </p>
            </div>
            <div className="bg-white/10 p-3 rounded-xl backdrop-blur-xs">
              <p className="font-bold text-sky-300 uppercase mb-1">3. KHÔNG AI BỊ OAN</p>
              <p className="text-blue-100">
                Tích hợp Device Fingerprint và Trust Score cô lập tàng hình (Shadow-ban) các công cụ spam/vu khống.
              </p>
            </div>
          </div>
        </div>

        {/* Cấu hình & Sinh mã QR */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 bg-white rounded-2xl border border-slate-200 p-6 shadow-xs space-y-5">
            <h3 className="font-bold text-slate-800 text-base flex items-center gap-2">
              <Building2 size={18} className="text-blue-600" /> Cấu hình thông tin trường tiếp nhận
            </h3>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-semibold text-slate-600 mb-1">Tên trường</label>
                <input
                  type="text"
                  value={schoolName}
                  onChange={(e) => setSchoolName(e.target.value)}
                  className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500"
                  placeholder="Ví dụ: THPT Dương Văn Thì"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-600 mb-1">Slug định danh trường</label>
                <input
                  type="text"
                  value={schoolSlug}
                  onChange={(e) => setSchoolSlug(e.target.value.toLowerCase().replace(/[^a-z0-9-]/g, ''))}
                  className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm font-mono focus:ring-2 focus:ring-blue-500"
                  placeholder="ví dụ: dvt-pilot"
                />
              </div>
            </div>

            {/* Script nhúng embed.js */}
            <div className="bg-slate-900 rounded-xl p-4 text-white space-y-2">
              <div className="flex items-center justify-between text-xs text-slate-400">
                <span className="flex items-center gap-1.5 font-mono">
                  <Terminal size={14} className="text-blue-400" /> Mã nhúng website trường (embed.js 3KB)
                </span>
                <button
                  onClick={handleCopyScript}
                  className="text-xs text-blue-300 hover:text-white flex items-center gap-1 font-sans transition"
                >
                  <Copy size={13} /> {copiedScript ? 'Đã sao chép!' : 'Sao chép mã'}
                </button>
              </div>
              <pre className="text-xs font-mono text-emerald-400 bg-black/40 p-3 rounded-lg overflow-x-auto whitespace-pre-wrap">
                {embedCode}
              </pre>
              <p className="text-[11px] text-slate-400">
                Chèn thẻ script trên vào trước thẻ &lt;/body&gt; của website trường. Học sinh nhấn giữ 3 giây góc dưới để mở cổng ẩn.
              </p>
            </div>

            {/* Quy trình 6 bước */}
            <div className="pt-2">
              <h4 className="text-xs font-bold uppercase tracking-wider text-slate-400 mb-3">
                Lộ trình triển khai 30 phút (Checklist)
              </h4>
              <div className="space-y-3">
                {STEPS.map((s) => {
                  const isDone = completedSteps.includes(s.step)
                  return (
                    <div
                      key={s.step}
                      onClick={() => toggleStep(s.step)}
                      className={`p-3.5 rounded-xl border cursor-pointer transition flex items-start gap-3 ${
                        isDone
                          ? 'border-emerald-200 bg-emerald-50/50'
                          : 'border-slate-200 bg-white hover:border-slate-300'
                      }`}
                    >
                      <button
                        type="button"
                        className={`mt-0.5 w-5 h-5 rounded-full flex items-center justify-center shrink-0 text-xs font-bold transition ${
                          isDone
                            ? 'bg-emerald-600 text-white'
                            : 'border-2 border-slate-300 text-slate-400'
                        }`}
                      >
                        {isDone ? '✓' : s.step}
                      </button>
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center justify-between">
                          <h5 className={`text-sm font-bold ${isDone ? 'text-emerald-900 line-through' : 'text-slate-800'}`}>
                            {s.title}
                          </h5>
                          <span className="text-[10px] font-semibold text-slate-400 bg-slate-100 px-2 py-0.5 rounded-full">
                            {s.time}
                          </span>
                        </div>
                        <p className="text-xs text-slate-500 mt-0.5 leading-relaxed">
                          {s.desc}
                        </p>
                      </div>
                    </div>
                  )
                })}
              </div>
            </div>
          </div>

          {/* Cột phải: Bản xem trước Poster & Mã QR In ấn */}
          <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-xs flex flex-col justify-between space-y-6">
            <div>
              <h3 className="font-bold text-slate-800 text-base mb-1">Mã QR Tiếp nhận Trực tiếp</h3>
              <p className="text-xs text-slate-500 mb-4">
                Dán tại bảng tin hoặc tài liệu học tập của {schoolName}
              </p>

              {/* Khung Poster A4 thu nhỏ */}
              <div className="border-4 border-dashed border-blue-200 rounded-2xl p-5 bg-gradient-to-b from-blue-50/50 to-white text-center space-y-4">
                <div className="inline-block p-1.5 bg-blue-600 text-white rounded-lg text-[10px] font-bold uppercase tracking-wider">
                  Cổng tiếp nhận an toàn
                </div>
                <h4 className="font-extrabold text-blue-950 text-base leading-tight">
                  {schoolName}
                </h4>
                <p className="text-[11px] text-slate-600">
                  Quét mã QR bằng camera điện thoại để truy cập cổng tiếp nhận ẩn danh bảo vệ học sinh
                </p>

                {/* QR Code SVG */}
                <div className="inline-block bg-white p-4 rounded-xl shadow-md border border-slate-100">
                  <QRCodeSVG
                    value={targetUrl}
                    size={180}
                    level="H"
                    includeMargin={false}
                  />
                </div>

                <div className="text-[10px] text-slate-500 space-y-1">
                  <p className="font-semibold text-slate-700">🔒 100% Ẩn danh — Mã hóa AES-256</p>
                  <p>Cử chỉ thoát hiểm: Giữ 3 ngón tay trên màn hình</p>
                </div>
              </div>
            </div>

            <div className="space-y-2 pt-4 border-t border-slate-100">
              <button
                onClick={handlePrint}
                className="w-full py-2.5 px-4 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-xs font-bold transition flex items-center justify-center gap-2 shadow-xs"
              >
                <Printer size={15} /> In poster A4 cho trường
              </button>
              <a
                href={targetUrl}
                target="_blank"
                rel="noreferrer"
                className="w-full py-2.5 px-4 bg-slate-100 hover:bg-slate-200 text-slate-700 rounded-xl text-xs font-semibold transition flex items-center justify-center gap-2"
              >
                <ExternalLink size={14} /> Thử mở liên kết tiếp nhận
              </a>
            </div>
          </div>
        </div>
      </main>
    </div>
  )
}
