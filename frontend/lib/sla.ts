/**
 * STEG-SHIELD — SLA countdown (đồng hồ hạn xử lý trên dashboard)
 *
 * SLA tự cam kết theo Cải tiến 2 (CAI_TIEN_BAN_DE_XUAT): hạn xử lý
 *   Cấp 1: 24h · Cấp 2: 48h · Cấp 3: 48h · Cấp 4: 24h (khẩn)
 * (Hạn TIẾP NHẬN 2h/2h/1h/ngay đã bảo đảm bằng điều phối tự động <60s.)
 *
 * Thuần logic để vitest — component chỉ render.
 */

export const SLA_XU_LY_GIO: Record<number, number> = { 1: 24, 2: 48, 3: 48, 4: 24 }

export type SlaTone = 'ok' | 'warn' | 'over'

export interface SlaState {
  tone: SlaTone
  /** Số giờ còn lại (âm = quá hạn) */
  hoursLeft: number
  /** Tổng SLA theo cấp (giờ) */
  totalHours: number
  /** Tỷ lệ thời gian còn lại 0..1 */
  ratioLeft: number
  /** Chữ gọn hiển thị trên chip */
  label: string
}

export function slaState(
  level: number | null | undefined,
  createdAtISO: string,
  now: Date = new Date()
): SlaState {
  const totalHours = SLA_XU_LY_GIO[level ?? 1] ?? 24
  const created = new Date(createdAtISO).getTime()
  const deadline = created + totalHours * 3600_000
  const hoursLeft = (deadline - now.getTime()) / 3600_000
  const ratioLeft = hoursLeft / totalHours

  const abs = Math.abs(hoursLeft)
  const pretty = abs >= 1 ? `${Math.floor(abs)}h` : `${Math.max(1, Math.round(abs * 60))}'`

  let tone: SlaTone = 'ok'
  if (hoursLeft <= 0) tone = 'over'
  else if (ratioLeft < 0.25) tone = 'warn'

  return {
    tone,
    hoursLeft,
    totalHours,
    ratioLeft,
    label: hoursLeft > 0 ? `Còn ${pretty}` : `Quá hạn ${pretty}`,
  }
}

export const SLA_TONE_STYLE: Record<SlaTone, string> = {
  ok: 'bg-green-50 text-green-700 border-green-200',
  warn: 'bg-amber-50 text-amber-700 border-amber-200',
  over: 'bg-red-50 text-red-700 border-red-200',
}
