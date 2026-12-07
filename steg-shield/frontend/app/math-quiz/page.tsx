'use client'

import React, { useState, useEffect } from 'react'
import Link from 'next/link'

export default function MathQuizPage() {
  const [timeLeft, setTimeLeft] = useState(900) // 15 mins
  const [answers, setAnswers] = useState<Record<number, string>>({})
  const [submitted, setSubmitted] = useState(false)
  const [toastMsg, setToastMsg] = useState<string | null>(null)

  useEffect(() => {
    const timer = setInterval(() => {
      setTimeLeft(t => (t > 0 ? t - 1 : 0))
    }, 1000)
    return () => clearInterval(timer)
  }, [])

  const formatTime = (secs: number) => {
    const m = Math.floor(secs / 60)
    const s = secs % 60
    return `${m}:${s < 10 ? '0' : ''}${s}`
  }

  const QUESTIONS = [
    {
      id: 1,
      q: 'Cho cấp số cộng (uₙ) có u₁ = 2 và công sai d = 3. Số hạng thứ 5 của cấp số cộng là:',
      options: ['A. u₅ = 14', 'B. u₅ = 17', 'C. u₅ = 11', 'D. u₅ = 15'],
      ans: 'A'
    },
    {
      id: 2,
      q: 'Công thức tính tổng n số hạng đầu tiên Sₙ của một cấp số cộng (uₙ) với công sai d là:',
      options: [
        'A. Sₙ = n·u₁ + [n(n-1)/2]·d',
        'B. Sₙ = n·(u₁ + uₙ)',
        'C. Sₙ = (u₁ + uₙ) / 2',
        'D. Sₙ = n·u₁ + n·d'
      ],
      ans: 'A'
    },
    {
      id: 3,
      q: 'Cho cấp số cộng (uₙ) thỏa mãn u₁ = -3 và u₆ = 27. Công sai d của cấp số cộng bằng:',
      options: ['A. d = 5', 'B. d = 6', 'C. d = 7', 'D. d = 8'],
      ans: 'B'
    },
    {
      id: 4,
      q: 'Cho cấp số nhân (vₙ) có v₁ = 3 và công bội q = 2. Số hạng thứ 4 là:',
      options: ['A. v₄ = 24', 'B. v₄ = 48', 'C. v₄ = 18', 'D. v₄ = 36'],
      ans: 'A'
    },
    {
      id: 5,
      q: 'Nếu các số 3, x, 11 theo thứ tự lập thành một cấp số cộng thì giá trị của x là:',
      options: ['A. x = 7', 'B. x = 8', 'C. x = 6', 'D. x = 9'],
      ans: 'A'
    }
  ]

  return (
    <div className="min-h-screen bg-[#f3f5fa] text-[#101828] font-sans">
      {/* Top Header Decoy K12Online */}
      {toastMsg && (
        <div
          role="status"
          className="fixed top-4 right-4 z-50 max-w-sm bg-[#0f172a] text-white border-l-4 border-emerald-500 rounded-xl px-4 py-3 shadow-xl flex items-start gap-3 text-xs"
        >
          <span className="flex-1 leading-relaxed">{toastMsg}</span>
          <button
            type="button"
            onClick={() => setToastMsg(null)}
            className="text-slate-400 hover:text-white font-bold"
            aria-label="Đóng thông báo"
          >
            ✕
          </button>
        </div>
      )}
      <header className="bg-white border-b border-[#e1e6f0] px-6 py-3 flex items-center justify-between sticky top-0 z-10 shadow-sm">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-lg bg-[#2b50c8] text-white font-bold flex items-center justify-center text-sm shadow">
            K12
          </div>
          <div>
            <b className="text-sm block">K12Online — Phòng Kiểm Tra Trực Tuyến</b>
            <span className="text-xs text-[#5b6b85]">Trường THPT Dương Văn Thị · Học kỳ I 2026</span>
          </div>
        </div>

        <div className="flex items-center gap-4">
          <div className="bg-red-50 text-red-600 border border-red-200 px-3 py-1.5 rounded-lg text-sm font-mono font-bold flex items-center gap-2">
            ⏱️ Thời gian còn lại: {formatTime(timeLeft)}
          </div>
          <Link href="/" className="text-xs text-[#2b50c8] hover:underline">
            Quay lại cổng học tập
          </Link>
        </div>
      </header>

      {/* Main Quiz Body */}
      <main className="max-w-4xl mx-auto p-6">
        <div className="bg-white border border-[#e1e6f0] rounded-xl p-6 shadow-sm mb-6">
          <div className="border-b border-[#e1e6f0] pb-4 mb-4 flex justify-between items-center">
            <div>
              <h1 className="text-xl font-bold text-[#101828]">Bài kiểm tra 15 phút: Đại số 11 — Cấp số cộng & Cấp số nhân</h1>
              <p className="text-xs text-[#5b6b85] mt-1">Mã đề: 104 · Học sinh: Nguyễn Văn An (Lớp 11A1) · Hình thức: Trắc nghiệm</p>
            </div>
            <span className="bg-blue-50 text-[#2b50c8] px-2.5 py-1 rounded text-xs font-semibold">Đang làm bài</span>
          </div>

          <div className="space-y-6">
            {QUESTIONS.map((q, idx) => (
              <div key={q.id} className="p-4 rounded-lg bg-[#f8fafc] border border-[#e2e8f0]">
                <p className="font-semibold text-sm mb-3">
                  <span className="text-[#2b50c8] font-bold mr-1">Câu {idx + 1}:</span> {q.q}
                </p>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-2 text-sm">
                  {q.options.map((opt, oi) => {
                    const optKey = opt.charAt(0)
                    const isSelected = answers[q.id] === optKey
                    return (
                      <button
                        key={oi}
                        type="button"
                        onClick={() => setAnswers(prev => ({ ...prev, [q.id]: optKey }))}
                        className={`text-left p-2.5 rounded-md border text-xs transition-all ${
                          isSelected
                            ? 'bg-[#e8eeff] border-[#2b50c8] text-[#2b50c8] font-semibold'
                            : 'bg-white border-[#e1e6f0] hover:bg-gray-50 text-[#334155]'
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

          <div className="mt-6 pt-4 border-t border-[#e1e6f0] flex justify-between items-center">
            <span className="text-xs text-[#5b6b85]">
              Đã trả lời: {Object.keys(answers).length}/{QUESTIONS.length} câu
            </span>
            <button
              onClick={() => {
                setSubmitted(true)
                setToastMsg('Đã nộp bài kiểm tra thành công! Điểm số sẽ được thông báo sau khi hết giờ.')
                setTimeout(() => setToastMsg(null), 5000)
              }}
              className="bg-[#2b50c8] hover:bg-[#1f3fa8] text-white px-6 py-2 rounded-lg text-sm font-semibold shadow"
            >
              {submitted ? 'Đã nộp bài thi' : 'Nộp bài thi'}
            </button>
          </div>
        </div>
      </main>
    </div>
  )
}
