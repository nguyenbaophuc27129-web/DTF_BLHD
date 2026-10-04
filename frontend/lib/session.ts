/**
 * STEG-SHIELD — Phiên đăng nhập dashboard giáo viên.
 *
 * - JWT + user: localStorage (sống qua reload)
 * - Mã bảo mật trường: sessionStorage key 'steg-teacher-secret'
 *   (tên có 'steg' → PanicProvider tự xóa khi bật panic mode)
 * - CryptoKey phái sinh: giữ trong bộ nhớ module (mất khi reload → nhập lại mã)
 */
import { deriveAesSecret } from './crypto'

const TOKEN_KEY = 'steg-teacher-token'
const USER_KEY = 'steg-teacher-user'
const SECRET_KEY = 'steg-teacher-secret'

export function saveSession(token: string, user: unknown) {
  localStorage.setItem(TOKEN_KEY, token)
  localStorage.setItem(USER_KEY, JSON.stringify(user))
}

export function getToken(): string | null {
  if (typeof window === 'undefined') return null
  return localStorage.getItem(TOKEN_KEY)
}

export function getUser(): { id: string; email: string; full_name: string; role: string } | null {
  if (typeof window === 'undefined') return null
  const raw = localStorage.getItem(USER_KEY)
  return raw ? JSON.parse(raw) : null
}

export function clearSession() {
  localStorage.removeItem(TOKEN_KEY)
  localStorage.removeItem(USER_KEY)
  sessionStorage.removeItem(SECRET_KEY)
}

// ===== MÃ BẢO MẬT TRƯỜNG (phiên trình duyệt) =====

export function saveTeacherSecret(code: string) {
  sessionStorage.setItem(SECRET_KEY, code)
}

export function getTeacherSecret(): string | null {
  if (typeof window === 'undefined') return null
  return sessionStorage.getItem(SECRET_KEY)
}

let cachedKey: CryptoKey | null = null

/** Lấy AES key của trường: từ mã đã lưu hoặc yêu cầu nhập lại (callback). */
export async function ensureSchoolKey(
  slug: string,
  kdfSalt: string,
  askSecret: () => Promise<string>
): Promise<CryptoKey | null> {
  if (cachedKey) return cachedKey
  const saved = getTeacherSecret()
  const code = saved ?? (await askSecret())
  if (!code) return null
  cachedKey = (await deriveAesSecret(code, kdfSalt)).key
  saveTeacherSecret(code)
  return cachedKey
}

export function resetCachedKey() {
  cachedKey = null
}
