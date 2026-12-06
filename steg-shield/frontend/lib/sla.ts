/**
 * STEG-SHIELD — SLA countdown (đồng hồ hạn xử lý trên dashboard)
 *
 * SLA tự cam kết theo ma trận nghiệp vụ góp ý 03/12 (khớp backend SLA_XU_LY_GIO):
 *   Cấp 1: 24h · Cấp 2: 12h · Cấp 3: 2h · Cấp 4: 2h
 * L4: điều phối TỨC THỜI (<15s) — SLA 2h = hạn BGH xác nhận hành động đầu tiên /
 * bàn giao Công an. Quá hạn → Time-Lock Escrow tự báo cấp trên (SO_GDDT).
 *
 * Thuần logic để vitest — component chỉ render.
 */

export const SLA_XU_LY_GIO: Record<number, number> = { 1: 24, 2: 12, 3: 2, 4: 2 }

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
