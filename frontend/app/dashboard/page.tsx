/**
 * STEG-SHIELD — Dashboard: hàng đợi báo cáo
 */
'use client'

import { useState, useEffect, useCallback } from 'react'
import Link from 'next/link'
import { useRouter } from 'next/navigation'
import { RefreshCw, FileLock2, ChevronRight } from 'lucide-react'
import { api, ReportListItem } from '@/lib/api'
import { getToken } from '@/lib/session'

const LEVEL_STYLE: Record<number, string> = {
  1: 'bg-green-100 text-green-700 border-green-300',
  2: 'bg-yellow-100 text-yellow-700 border-yellow-300',
  3: 'bg-orange-100 text-orange-700 border-orange-300',
  4: 'bg-red-100 text-red-700 border-red-300',
}
const LEVEL_LABEL: Record<number, string> = {
  1: 'Cấp 1 · Xanh',
  2: 'Cấp 2 · Vàng',
  3: 'Cấp 3 · Cam',
  4: 'Cấp 4 · Đỏ',
}
const STATUS_LABEL: Record<string, string> = {
  pending: 'Chờ xử lý',
  analyzing: 'Đang phân tích',
  dispatched: 'Đã điều phối',
  resolved: 'Đã giải quyết',
  false_alarm: 'Báo cáo nhầm',
}

export default function DashboardPage() {
  const router = useRouter()
  const [reports, setReports] = useState<ReportListItem[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [levelFilter, setLevelFilter] = useState('')
  const [statusFilter, setStatusFilter] = useState('')

  const load = useCallback(async () => {
    const token = getToken()
    if (!token) return
    setLoading(true)
    setError(null)
    try {
      const all = await api.getReports(token)
      setReports(all)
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

  const filtered = reports.filter(
    (r) =>
      (!levelFilter || String(r.level) === levelFilter) &&
      (!statusFilter || r.status === statusFilter)
  )

  const fmtTime = (iso: string) => new Date(iso).toLocaleString('vi-VN')

  return (
    <div className="max-w-6xl mx-auto">
      <div className="flex items-center justify-between mb-5">
        <div>
          <h1 className="text-xl font-bold text-slate-800">Báo cáo đã nhận</h1>
          <p className="text-sm text-slate-500">
            Ảnh đã mã hóa — mở từng báo cáo để giải mã bằng mã bảo mật trường
          </p>
        </div>
        <button
          onClick={load}
          className="flex items-center gap-2 px-4 py-2 bg-white border border-slate-200 rounded-lg text-sm hover:bg-slate-50"
        >
          <RefreshCw size={15} className={loading ? 'animate-spin' : ''} /> Làm mới
        </button>
      </div>

      {/* Filters */}
      <div className="flex gap-3 mb-4">
        <select
          value={levelFilter}
          onChange={(e) => setLevelFilter(e.target.value)}
          className="px-3 py-2 bg-white border border-slate-200 rounded-lg text-sm"
        >
          <option value="">Mọi cấp độ</option>
          {[1, 2, 3, 4].map((l) => (
            <option key={l} value={l}>{LEVEL_LABEL[l]}</option>
          ))}
        </select>
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="px-3 py-2 bg-white border border-slate-200 rounded-lg text-sm"
        >
          <option value="">Mọi trạng thái</option>
          {Object.entries(STATUS_LABEL).map(([k, v]) => (
            <option key={k} value={k}>{v}</option>
          ))}
        </select>
        <span className="ml-auto text-sm text-slate-400 self-center">
          {filtered.length}/{reports.length} báo cáo
        </span>
      </div>

      {error && (
        <p className="mb-4 text-sm text-red-600 bg-red-50 border border-red-200 rounded-lg px-4 py-3">
          {error}
        </p>
      )}

      {loading ? (
        <div className="space-y-2">
          {[1, 2, 3].map((i) => (
            <div key={i} className="h-20 bg-white rounded-xl animate-pulse" />
          ))}
        </div>
      ) : filtered.length === 0 ? (
        <div className="bg-white rounded-xl p-12 text-center">
          <FileLock2 className="mx-auto text-slate-300 mb-3" size={44} />
          <p className="text-slate-500">Chưa có báo cáo nào khớp bộ lọc</p>
        </div>
      ) : (
        <div className="space-y-2">
          {filtered.map((r) => (
            <Link
              key={r.id}
              href={`/dashboard/reports/${r.id}`}
              className="flex items-center gap-4 bg-white hover:bg-slate-50 border border-slate-200 rounded-xl px-5 py-4 transition group"
            >
              {/* Level chip */}
              <span
                className={`shrink-0 text-xs font-bold px-3 py-1.5 rounded-full border ${
                  LEVEL_STYLE[r.level ?? 1] ?? LEVEL_STYLE[1]
                }`}
              >
                {LEVEL_LABEL[r.level ?? 1]}
              </span>
              <div className="flex-1 min-w-0">
                <p className="font-mono text-sm font-semibold text-slate-800">
                  #{r.id.slice(0, 8).toUpperCase()}
                  {r.pre_level !== null && r.level !== null && r.level !== r.pre_level && (
                    <span className="ml-2 font-sans text-xs text-orange-500">
                      ↑ AI nâng cấp từ Cấp {r.pre_level}
                    </span>
                  )}
                </p>
                <p className="text-xs text-slate-400 mt-0.5">
                  {fmtTime(r.created_at)} · {r.evidence_count} mục bằng chứng ·{' '}
                  {r.is_anonymous ? 'Ẩn danh' : 'Có danh tính'}
                </p>
              </div>
              <span className="text-xs text-slate-500 border border-slate-200 rounded-full px-3 py-1">
                {STATUS_LABEL[r.status] ?? r.status}
              </span>
              <ChevronRight size={18} className="text-slate-300 group-hover:text-slate-500" />
            </Link>
          ))}
        </div>
      )}
    </div>
  )
}
