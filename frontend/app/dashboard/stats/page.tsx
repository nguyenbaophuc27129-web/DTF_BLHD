/**
 * STEG-SHIELD — Trang thống kê: số lượng theo cấp/trạng thái + xu hướng 14 ngày.
 * Dữ liệu chỉ là metadata (không bao giờ có nội dung báo cáo).
 */
'use client'

import { useState, useEffect, useCallback } from 'react'
import { useRouter } from 'next/navigation'
import { BarChart3, RefreshCw, TrendingUp, ArrowUpCircle } from 'lucide-react'
import { api, ReportStats } from '@/lib/api'
import { getToken } from '@/lib/session'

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
        </div>
      )}
    </div>
  )
}
