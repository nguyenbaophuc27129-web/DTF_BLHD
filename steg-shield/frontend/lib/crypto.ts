/**
 * STEG-SHIELD — Zero-Knowledge Crypto (client-side)
 *
 * AES-256-GCM + PBKDF2-SHA256 (150.000 vòng) qua WebCrypto.
 * Khóa phái sinh từ MÃ BẢO MẬT TRƯỜNG + salt công khai → hoàn toàn
 * trên máy học sinh. Server không bao giờ thấy bản rõ hay mã bảo mật:
 * chỉ nhận `challenge` = SHA-256 hex của AES key để đối chiếu bcrypt.
 *
 * Phải khớp backend: scripts/seed_pilot.py (hashlib.pbkdf2_hmac).
 */

export const KDF_ITERATIONS = 150_000
const IV_BYTES = 12

const textEncoder = new TextEncoder()
const textDecoder = new TextDecoder()

// ===================== BYTE HELPERS =====================

export function toBase64(bytes: Uint8Array): string {
  let binary = ''
  const CHUNK = 0x8000
  for (let i = 0; i < bytes.length; i += CHUNK) {
    binary += String.fromCharCode(...bytes.subarray(i, i + CHUNK))
  }
  return btoa(binary)
}

export function fromBase64(b64: string): Uint8Array {
  const binary = atob(b64)
  const out = new Uint8Array(binary.length)
  for (let i = 0; i < binary.length; i++) out[i] = binary.charCodeAt(i)
  return out
}

export function toHex(bytes: Uint8Array): string {
  return Array.from(bytes)
    .map((b) => b.toString(16).padStart(2, '0'))
    .join('')
}

export function concatBytes(...parts: Uint8Array[]): Uint8Array {
  const total = parts.reduce((n, p) => n + p.length, 0)
  const out = new Uint8Array(total)
  let offset = 0
  for (const p of parts) {
    out.set(p, offset)
    offset += p.length
  }
  return out
}

// ===================== HASH =====================

export async function sha256Hex(data: Uint8Array): Promise<string> {
  const digest = await crypto.subtle.digest('SHA-256', data as unknown as BufferSource)
  return toHex(new Uint8Array(digest))
}

// ===================== KEY DERIVATION =====================

/**
 * PBKDF2-SHA256 → 32 byte AES key (raw bits).
 */
export async function deriveKeyBits(
  secret: string,
  saltB64: string,
  iterations: number = KDF_ITERATIONS
): Promise<Uint8Array> {
  const baseKey = await crypto.subtle.importKey(
    'raw',
    textEncoder.encode(secret) as unknown as BufferSource,
    'PBKDF2',
    false,
    ['deriveBits']
  )
  const bits = await crypto.subtle.deriveBits(
    { name: 'PBKDF2', hash: 'SHA-256', salt: fromBase64(saltB64) as unknown as BufferSource, iterations },
    baseKey,
    256
  )
  return new Uint8Array(bits)
}

export async function importAesKey(bits: Uint8Array): Promise<CryptoKey> {
  return crypto.subtle.importKey(
    'raw',
    bits as unknown as BufferSource,
    { name: 'AES-GCM' },
    false,
    ['encrypt', 'decrypt']
  )
}

export interface DerivedSecret {
  key: CryptoKey
  /** SHA-256 hex của raw key bits — gửi server để xác minh, không lộ mã */
  challenge: string
}

/**
 * Phái sinh AES key từ mã bảo mật + salt, kèm challenge xác minh.
 */
export async function deriveAesSecret(
  secret: string,
  saltB64: string,
  iterations: number = KDF_ITERATIONS
): Promise<DerivedSecret> {
  const bits = await deriveKeyBits(secret, saltB64, iterations)
  const key = await importAesKey(bits)
  const challenge = await sha256Hex(bits)
  return { key, challenge }
}

// ===================== AES-256-GCM =====================

/**
 * Mã hóa bytes: output = IV (12B) || ciphertext+tag (WebCrypto mặc định).
 */
export async function encryptBytes(
  key: CryptoKey,
  plaintext: Uint8Array
): Promise<Uint8Array> {
  const iv = crypto.getRandomValues(new Uint8Array(IV_BYTES))
  const ct = new Uint8Array(
    await crypto.subtle.encrypt(
      { name: 'AES-GCM', iv: iv as unknown as BufferSource },
      key,
      plaintext as unknown as BufferSource
    )
  )
  return concatBytes(iv, ct)
}

export async function decryptBytes(
  key: CryptoKey,
  payload: Uint8Array
): Promise<Uint8Array> {
  if (payload.length <= IV_BYTES) throw new Error('Dữ liệu mã hóa quá ngắn')
  const iv = payload.subarray(0, IV_BYTES)
  const ct = payload.subarray(IV_BYTES)
  const pt = await crypto.subtle.decrypt(
    { name: 'AES-GCM', iv: iv as unknown as BufferSource },
    key,
    ct as unknown as BufferSource
  )
  return new Uint8Array(pt)
}

export async function encryptJson(key: CryptoKey, value: unknown): Promise<Uint8Array> {
  return encryptBytes(key, textEncoder.encode(JSON.stringify(value)))
}

export async function decryptJson<T = unknown>(
  key: CryptoKey,
  payload: Uint8Array
): Promise<T> {
  const pt = await decryptBytes(key, payload)
  return JSON.parse(textDecoder.decode(pt)) as T
}
