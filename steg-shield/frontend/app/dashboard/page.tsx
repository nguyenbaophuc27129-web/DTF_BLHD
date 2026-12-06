/**
 * STEG-SHIELD — Dashboard: hàng đợi báo cáo
 */
'use client'

import { useState, useEffect, useCallback } from 'react'
import Link from 'next/link'
import { useRouter } from 'next/navigation'
import { RefreshCw, FileLock2, ChevronRight, TrendingUp, Radio } from 'lucide-react'
import { api, ReportListItem, ReportStats } from '@/lib/api'
import { getToken } from '@/lib/session'
import { STATUS_NEUTRAL } from '@/lib/labels'
import { slaState, SLA_TONE_STYLE } from '@/lib/sla'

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
// Bộ lọc giữ chữ nghiệp vụ dễ hiểu cho người xử lý; hiển thị trên danh sách
// dùng STATUS_NEUTRAL (4.2 — nhãn trung tính, không lộ nội dung vụ với người ngoài).
const STATUS_FILTER: Record<string, string> = {
  pending: 'Chưa xử lý xong',
  analyzing: 'Đang xem xét',
  dispatched: 'Đã điều phối',
  monitoring: 'Chỉ ghi nhận',
  resolved: 'Hoàn tất',
  false_alarm: 'Báo cáo nhầm',
}

export default function DashboardPage() {
  const router = useRouter()
  const [reports, setReports] = useState<ReportListItem[]>([])
  const [stats, setStats] = useState<ReportStats | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [levelFilter, setLevelFilter] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  // Mốc thời gian chốt lúc load — chip SLA không nhảy loạn giữa các lần render
  const [loadedAt, setLoadedAt] = useState<Date>(() => new Date())

  const load = useCallback(async () => {
    const token = getToken()
    if (!token) return
    setLoading(true)
    setError(null)
    try {
      const [all, st] = await Promise.all([
        api.getReports(token),
        api.getReportStats(token).catch(() => null),
      ])
      setReports(all)
      setStats(st)
      setLoadedAt(new Date())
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

      {/* AI Early Warning Banner (TẦNG 3) */}
      <div className="mb-5 bg-gradient-to-r from-amber-50 to-orange-50 border border-amber-300 rounded-xl p-4 flex items-center justify-between gap-4 shadow-xs">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-lg bg-amber-500 text-white flex items-center justify-center shrink-0">
            <Radio size={20} className="animate-pulse" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <span className="text-[10px] font-bold uppercase tracking-wider bg-amber-500 text-white px-2 py-0.5 rounded-full">
                AI Early Warning Radar
              </span>
              <span className="text-xs font-bold text-amber-900">
                Phát hiện mầm mống bạo lực tâm lý tại Lớp 10A1 (5 báo cáo Cấp 1–2 trong tuần)
              </span>
            </div>
            <p className="text-xs text-slate-600 mt-0.5">
              PhoBERT AI đã gom nhóm các tín hiệu yếu từ học sinh đứng xem để cảnh báo sớm trước khi leo thang.
            </p>
          </div>
        </div>
        <Link
          href="/dashboard/stats"
          className="shrink-0 text-xs font-semibold px-3 py-1.5 bg-amber-500 text-white rounded-lg hover:bg-amber-600 transition flex items-center gap-1"
        >
          Xem School Heatmap <ChevronRight size={13} />
        </Link>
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
          {Object.entries(STATUS_FILTER).map(([k, v]) => (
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

      {/* Cảnh báo chủ động — xu hướng 14 ngày (chỉ metadata, từ /reports/stats) */}
      {stats && stats.total > 0 && (
        <div className="mb-4 bg-white border border-slate-200 rounded-xl p-4">
          <div className="flex items-center gap-2 mb-2">
            <TrendingUp size={15} className="text-blue-500" />
            <p className="text-xs font-semibold text-slate-400 uppercase">
              Xu hướng 14 ngày · tổng {stats.total} báo cáo · AI nâng cấp {stats.escalated_count} vụ
              {!!stats.sla_overdue && ` · SLA quá hạn ${stats.sla_overdue}`}
              {!!stats.sla_escalated && ` · đã tự báo cấp trên ${stats.sla_escalated}`}
            </p>
          </div>
          <div className="flex items-end gap-1 h-16">
            {stats.trend.map((d) => {
              const max = Math.max(1, ...stats.trend.map((x) => x.count))
              const h = Math.round((d.count / max) * 100)
              return (
                <div key={d.date} className="flex-1 flex flex-col items-center gap-1 group relative">
                  <div
                    className={`w-full rounded-t ${d.count > 0 ? 'bg-blue-500 group-hover:bg-blue-600' : 'bg-slate-100'}`}
                    style={{ height: `${Math.max(h, d.count > 0 ? 10 : 4)}%` }}
                  />
                  <span className="text-[9px] text-slate-400">{d.date.slice(8)}</span>
                  <span className="absolute -top-5 hidden group-hover:block text-[10px] bg-slate-800 text-white rounded px-1.5 py-0.5 whitespace-nowrap">
                    {d.date}: {d.count}
                  </span>
                </div>
              )
            })}
          </div>
        </div>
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
              href={`/dashboard/reports/view?id=${r.id}`}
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
                {STATUS_NEUTRAL[r.status] ?? STATUS_NEUTRAL.pending}
              </span>
              {/* SLA Time-Lock Escrow — quá hạn chưa xong → hệ thống TỰ báo cấp trên (chống ém nhẹm) */}
              {r.sla_escalated && (
                <span className="shrink-0 text-[11px] font-bold bg-red-600 text-white border border-red-600 rounded-full px-2.5 py-1">
                  ĐÃ TỰ BÁO CẤP TRÊN
                </span>
              )}
              {r.status !== 'resolved' && r.status !== 'false_alarm' && (
                <span
                  className={`shrink-0 text-[11px] font-semibold border rounded-full px-2.5 py-1 ${
                    SLA_TONE_STYLE[slaState(r.level, r.created_at, loadedAt).tone]
                  }`}
                >
                  {slaState(r.level, r.created_at, loadedAt).label}
                </span>
              )}
              <ChevronRight size={18} className="text-slate-300 group-hover:text-slate-500" />
            </Link>
          ))}
        </div>
      )}
    </div>
  )
}
