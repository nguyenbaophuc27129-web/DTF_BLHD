/**
 * STEG-SHIELD — Trang thống kê: số lượng theo cấp/trạng thái + xu hướng 14 ngày.
 * Dữ liệu chỉ là metadata (không bao giờ có nội dung báo cáo).
 */
'use client'

import { useState, useEffect, useCallback } from 'react'
import { useRouter } from 'next/navigation'
import {
  BarChart3, RefreshCw, TrendingUp, ArrowUpCircle,
  Flame, ShieldAlert, AlertTriangle, Radio, Users, Sparkles,
} from 'lucide-react'
import { api, ReportStats } from '@/lib/api'
import { getToken } from '@/lib/session'

// Mock cấu trúc Heatmap các lớp học theo tuần (TẦNG 3 — School Heatmap)
const CLASS_HEATMAP = [
  { class: '10A1', grade: 'Khối 10', whiteViolence: 5, severeViolence: 0, status: 'warning', devices: 5, note: 'Tín hiệu cô lập/mỉa mai tăng đột biến trong 7 ngày qua' },
  { class: '10A2', grade: 'Khối 10', whiteViolence: 1, severeViolence: 0, status: 'safe', devices: 1, note: 'Bình thường — mâu thuẫn lời nói nhẹ' },
  { class: '10A3', grade: 'Khối 10', whiteViolence: 0, severeViolence: 0, status: 'safe', devices: 0, note: 'Không có tín hiệu rủi ro' },
  { class: '10A4', grade: 'Khối 10', whiteViolence: 2, severeViolence: 0, status: 'safe', devices: 2, note: 'Tranh cãi học tập bình thường' },
  { class: '11A1', grade: 'Khối 11', whiteViolence: 1, severeViolence: 0, status: 'safe', devices: 1, note: 'Bình thường' },
  { class: '11A4', grade: 'Khối 11', whiteViolence: 3, severeViolence: 1, status: 'watch', devices: 3, note: 'Có tin nhắn đe dọa danh dự cần theo dõi' },
  { class: '11B2', grade: 'Khối 11', whiteViolence: 0, severeViolence: 0, status: 'safe', devices: 0, note: 'Không có tín hiệu rủi ro' },
  { class: '12A1', grade: 'Khối 12', whiteViolence: 1, severeViolence: 0, status: 'safe', devices: 1, note: 'Bình thường' },
  { class: '12A3', grade: 'Khối 12', whiteViolence: 0, severeViolence: 0, status: 'safe', devices: 0, note: 'Không có tín hiệu rủi ro' },
]

const LEVEL_LABEL: Record<string, string> = {
  '1': 'Cấp 1 · Mâu thuẫn nhỏ',
  '2': 'Cấp 2 · Tẩy chay/nói xấu',
  '3': 'Cấp 3 · Đe dọa danh dự',
  '4': 'Cấp 4 · Bạo lực vật lý',
}
const LEVEL_BAR: Record<string, string> = {
  '1': 'bg-green-500',
  '2': 'bg-yellow-500',
  '3': 'bg-orange-500',
  '4': 'bg-red-500',
}
const STATUS_LABEL: Record<string, string> = {
  pending: 'Chờ xử lý',
  analyzing: 'Đang phân tích',
  dispatched: 'Đã điều phối',
  resolved: 'Đã giải quyết',
  false_alarm: 'Báo cáo nhầm',
}
const STATUS_BAR: Record<string, string> = {
  pending: 'bg-slate-400',
  analyzing: 'bg-blue-400',
  dispatched: 'bg-blue-600',
  resolved: 'bg-green-600',
  false_alarm: 'bg-slate-300',
}

export default function StatsPage() {
  const router = useRouter()
  const [stats, setStats] = useState<ReportStats | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(true)

  const load = useCallback(async () => {
    const token = getToken()
    if (!token) return
    setLoading(true)
    setError(null)
    try {
      setStats(await api.getReportStats(token))
    } catch (err: any) {
      if (err.status === 401) {
        router.replace('/dashboard/login')
        return
      }
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [router])

  useEffect(() => {
    load()
  }, [load])

  const maxTrend = Math.max(1, ...(stats?.trend.map((t) => t.count) ?? [1]))

  return (
    <div className="max-w-5xl mx-auto">
      <div className="flex items-center justify-between mb-5">
        <div>
          <h1 className="text-xl font-bold text-slate-800 flex items-center gap-2">
            <BarChart3 size={20} className="text-blue-600" /> Thống kê
          </h1>
          <p className="text-sm text-slate-500">
            Tổng quan báo cáo của trường — chỉ metadata, không nội dung
          </p>
        </div>
        <button
          onClick={load}
          className="flex items-center gap-2 px-4 py-2 bg-white border border-slate-200 rounded-lg text-sm hover:bg-slate-50"
        >
          <RefreshCw size={15} className={loading ? 'animate-spin' : ''} /> Làm mới
        </button>
      </div>

      {error && (
        <p className="mb-4 text-sm text-red-600 bg-red-50 border border-red-200 rounded-lg px-4 py-3">
          {error}
        </p>
      )}

      {!stats ? (
        <div className="h-48 bg-white rounded-xl animate-pulse" />
      ) : (
        <div className="space-y-4">
          {/* Tổng quan */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
            <div className="bg-white border border-slate-200 rounded-xl p-4">
              <p className="text-xs text-slate-400 uppercase font-semibold">Tổng báo cáo</p>
              <p className="text-3xl font-bold text-slate-800 mt-1">{stats.total}</p>
            </div>
            <div className="bg-white border border-slate-200 rounded-xl p-4">
              <p className="text-xs text-slate-400 uppercase font-semibold">Cấp 3 + 4 (khẩn)</p>
              <p className="text-3xl font-bold text-red-600 mt-1">
                {(stats.by_level['3'] ?? 0) + (stats.by_level['4'] ?? 0)}
              </p>
            </div>
            <div className="bg-white border border-slate-200 rounded-xl p-4">
              <p className="text-xs text-slate-400 uppercase font-semibold">Đã giải quyết</p>
              <p className="text-3xl font-bold text-green-600 mt-1">
                {stats.by_status['resolved'] ?? 0}
              </p>
            </div>
            <div className="bg-white border border-slate-200 rounded-xl p-4">
              <p className="text-xs text-slate-400 uppercase font-semibold flex items-center gap-1">
                <ArrowUpCircle size={12} /> AI đã nâng cấp
              </p>
              <p className="text-3xl font-bold text-orange-500 mt-1">{stats.escalated_count}</p>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {/* Theo cấp độ */}
            <div className="bg-white border border-slate-200 rounded-xl p-5">
              <p className="text-xs font-semibold text-slate-400 uppercase mb-3">Theo cấp độ</p>
              <div className="space-y-2.5">
                {Object.keys(LEVEL_LABEL).map((lv) => {
                  const n = stats.by_level[lv] ?? 0
                  const pct = stats.total ? Math.round((n / stats.total) * 100) : 0
                  return (
                    <div key={lv}>
                      <div className="flex justify-between text-xs text-slate-600 mb-1">
                        <span>{LEVEL_LABEL[lv]}</span>
                        <span className="font-semibold">{n}</span>
                      </div>
                      <div className="h-2 bg-slate-100 rounded-full overflow-hidden">
                        <div className={`h-full ${LEVEL_BAR[lv]}`} style={{ width: `${pct}%` }} />
                      </div>
                    </div>
                  )
                })}
              </div>
            </div>

            {/* Theo trạng thái */}
            <div className="bg-white border border-slate-200 rounded-xl p-5">
              <p className="text-xs font-semibold text-slate-400 uppercase mb-3">Theo trạng thái</p>
              <div className="space-y-2.5">
                {Object.keys(STATUS_LABEL).map((st) => {
                  const n = stats.by_status[st] ?? 0
                  const pct = stats.total ? Math.round((n / stats.total) * 100) : 0
                  return (
                    <div key={st}>
                      <div className="flex justify-between text-xs text-slate-600 mb-1">
                        <span>{STATUS_LABEL[st]}</span>
                        <span className="font-semibold">{n}</span>
                      </div>
                      <div className="h-2 bg-slate-100 rounded-full overflow-hidden">
                        <div className={`h-full ${STATUS_BAR[st]}`} style={{ width: `${pct}%` }} />
                      </div>
                    </div>
                  )
                })}
              </div>
            </div>
          </div>

          {/* Xu hướng 14 ngày */}
          <div className="bg-white border border-slate-200 rounded-xl p-5">
            <p className="text-xs font-semibold text-slate-400 uppercase mb-4 flex items-center gap-1.5">
              <TrendingUp size={13} /> Báo cáo nhận được — 14 ngày qua
            </p>
            <div className="flex items-end gap-1.5 h-32">
              {stats.trend.map((t) => (
                <div key={t.date} className="flex-1 flex flex-col items-center gap-1 group">
                  <span className="text-[10px] text-slate-500 opacity-0 group-hover:opacity-100">
                    {t.count}
                  </span>
                  <div
                    className={`w-full rounded-t ${t.count > 0 ? 'bg-blue-500' : 'bg-slate-100'}`}
                    style={{ height: `${Math.max(4, (t.count / maxTrend) * 100)}%` }}
                    title={`${t.date}: ${t.count} báo cáo`}
                  />
                  <span className="text-[9px] text-slate-400">{t.date.slice(8)}</span>
                </div>
              ))}
            </div>
          </div>

          {/* AI Early Warning Radar (Data for Life — TẦNG 3) */}
          <div className="bg-gradient-to-r from-amber-500/10 via-orange-500/10 to-red-500/10 border-2 border-amber-300 rounded-xl p-5 shadow-sm">
            <div className="flex items-start justify-between gap-4">
              <div className="flex items-start gap-3">
                <div className="p-2.5 bg-amber-500 text-white rounded-lg shadow-sm">
                  <Radio size={22} className="animate-pulse" />
                </div>
                <div>
                  <div className="flex items-center gap-2">
                    <span className="text-xs font-black uppercase tracking-wider px-2.5 py-0.5 bg-amber-500 text-white rounded-full">
                      AI Early Warning Radar
                    </span>
                    <span className="text-xs text-amber-800 font-semibold">
                      Phát hiện sớm bạo lực trắng (Tín hiệu yếu từ Bystanders)
                    </span>
                  </div>
                  <h3 className="text-base font-bold text-slate-900 mt-1">
                    CẢNH BÁO VÀNG: Nguy cơ bạo lực tâm lý đám đông đang hình thành tại Lớp 10A1
                  </h3>
                  <p className="text-xs text-slate-600 mt-1 leading-relaxed">
                    Trong 7 ngày qua, hệ thống ghi nhận <b>5 báo cáo ẩn danh từ 5 thiết bị khác nhau</b> cùng phản ánh các hành vi mỉa mai, lập nhóm cô lập bạn cùng lớp. PhoBERT AI đã gom nhặt các tín hiệu mầm mống này và dự báo nguy cơ leo thang.
                  </p>
                </div>
              </div>
              <div className="shrink-0 text-right">
                <span className="inline-block px-3 py-1 bg-amber-100 text-amber-900 border border-amber-300 font-bold text-xs rounded-lg">
                  Mức độ: Cảnh báo sớm
                </span>
                <p className="text-[11px] text-slate-500 mt-1">Khuyến nghị can thiệp độ lộ 0</p>
              </div>
            </div>

            <div className="mt-4 pt-3 border-t border-amber-200/60 flex flex-wrap items-center justify-between gap-3 text-xs">
              <div className="flex items-center gap-4 text-slate-700">
                <span className="flex items-center gap-1 font-medium">
                  <Users size={14} className="text-amber-600" /> 5 người đứng xem (bystanders) đã báo cáo
                </span>
                <span className="flex items-center gap-1 font-medium">
                  <Flame size={14} className="text-red-500" /> Nguy cơ leo thang thể xác nếu không can thiệp: 78%
                </span>
              </div>
              <div className="text-xs font-semibold text-amber-900 bg-amber-200/70 px-3 py-1 rounded-md">
                Đề xuất GVCN & Ban tư vấn tâm lý: Sinh hoạt chuyên đề lớp 10A1 trong tuần này
              </div>
            </div>
          </div>

          {/* School Heatmap (Bản đồ nhiệt Học đường — TẦNG 3) */}
          <div className="bg-white border border-slate-200 rounded-xl p-5">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h3 className="text-sm font-bold text-slate-800 flex items-center gap-2">
                  <Flame size={16} className="text-orange-500" /> School Heatmap — Bản đồ nhiệt phân bổ rủi ro học đường
                </h3>
                <p className="text-xs text-slate-500 mt-0.5">
                  Tổng hợp theo thời gian thực từ các báo cáo ẩn danh (Zero-Knowledge) theo từng khối & lớp
                </p>
              </div>
              <div className="flex items-center gap-3 text-[11px]">
                <span className="flex items-center gap-1.5 text-slate-600">
                  <span className="w-2.5 h-2.5 rounded bg-emerald-500 inline-block" /> Bình thường
                </span>
                <span className="flex items-center gap-1.5 text-slate-600">
                  <span className="w-2.5 h-2.5 rounded bg-amber-400 inline-block" /> Cảnh báo sớm (Mầm mống)
                </span>
                <span className="flex items-center gap-1.5 text-slate-600">
                  <span className="w-2.5 h-2.5 rounded bg-red-500 inline-block" /> Nguy cơ cao
                </span>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
              {CLASS_HEATMAP.map((item) => {
                const isWarn = item.status === 'warning'
                const isWatch = item.status === 'watch'
                const borderTone = isWarn
                  ? 'border-amber-300 bg-amber-50/50'
                  : isWatch
                  ? 'border-orange-200 bg-orange-50/30'
                  : 'border-slate-200 bg-slate-50/40'

                return (
                  <div key={item.class} className={`border rounded-lg p-3.5 ${borderTone} transition hover:shadow-sm`}>
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        <span className="font-bold text-slate-800 text-sm">{item.class}</span>
                        <span className="text-[10px] bg-white border border-slate-200 px-1.5 py-0.5 rounded text-slate-500">
                          {item.grade}
                        </span>
                      </div>
                      <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${
                        isWarn
                          ? 'bg-amber-100 text-amber-800 border border-amber-300'
                          : isWatch
                          ? 'bg-orange-100 text-orange-800 border border-orange-200'
                          : 'bg-emerald-100 text-emerald-800 border border-emerald-200'
                      }`}>
                        {isWarn ? 'CẢNH BÁO VÀNG' : isWatch ? 'CẦN THEO DÕI' : 'AN TOÀN'}
                      </span>
                    </div>

                    <div className="grid grid-cols-2 gap-2 mt-3 text-xs">
                      <div className="bg-white p-2 rounded border border-slate-100">
                        <span className="text-[10px] text-slate-400 block">Bạo lực trắng (C1-2)</span>
                        <span className="font-bold text-slate-700">{item.whiteViolence} sự vụ</span>
                      </div>
                      <div className="bg-white p-2 rounded border border-slate-100">
                        <span className="text-[10px] text-slate-400 block">Nguy cơ leo thang (C3-4)</span>
                        <span className={`font-bold ${item.severeViolence > 0 ? 'text-red-600' : 'text-slate-400'}`}>
                          {item.severeViolence} sự vụ
                        </span>
                      </div>
                    </div>

                    <p className="text-[11px] text-slate-600 mt-2.5 leading-snug">
                      {item.note}
                    </p>
                  </div>
                )
              })}
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
