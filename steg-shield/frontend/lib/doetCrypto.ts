/**
 * STEG-SHIELD — Kênh vượt cấp Sở GD&ĐT (hybrid RSA-OAEP, client-side)
 *
 * Hồ sơ tố cáo cán bộ/giáo viên/BGH: AES-256-GCM key NGẪU NHIÊN (không phái
 * sinh từ mã trường) bọc RSA-2048-OAEP(SHA-256) bằng KHÓA CÔNG KHAI của Sở.
 * Server chỉ giữ wrapped_key + ảnh stego → vẫn mù; trường không thể đọc.
 *
 * Phải khớp backend: tests/test_doet_channel.py + scripts/check_doet_channel.py
 * (cryptography OAEP mgf=MGF1-SHA256).
 */

import { concatBytes, fromBase64, toBase64 } from './crypto'

const IV_BYTES = 12

const textEncoder = new TextEncoder()
const textDecoder = new TextDecoder()

export interface DoetPublicKeyResponse {
  public_key_pem: string
  alg: 'RSA-OAEP-256'
  key_id: string
}

export interface DoetSealed {
  /** IV||ciphertext+tag base64 — nhúng SGSH vào ảnh như luồng thường */
  cipherB64: string
  /** AES key bọc RSA-OAEP base64 — gửi server, server không giải được */
  wrappedKeyB64: string
}

/** Tải khóa công khai Sở GD&ĐT (endpoint công khai, không cần đăng nhập). */
export async function fetchDoetPublicKey(
  apiUrl: string
): Promise<DoetPublicKeyResponse> {
  const res = await fetch(`${apiUrl}/api/v1/doet/public-key`)
  if (!res.ok) throw new Error('Không tải được khóa công khai Sở GD&ĐT')
  return (await res.json()) as DoetPublicKeyResponse
}

function importRsaPublicKey(pem: string): Promise<CryptoKey> {
  const body = pem
    .replace(/-----BEGIN PUBLIC KEY-----/, '')
    .replace(/-----END PUBLIC KEY-----/, '')
    .replace(/\s+/g, '')
  return crypto.subtle.importKey(
    'spki', // RSA public key: chuẩn WebCrypto chỉ nhận SPKI DER (không 'raw')
    fromBase64(body) as unknown as BufferSource,
    { name: 'RSA-OAEP', hash: 'SHA-256' },
    false,
    ['encrypt']
  )
}

function importRsaPrivateKey(pem: string): Promise<CryptoKey> {
  const body = pem
    .replace(/-----BEGIN PRIVATE KEY-----/, '')
    .replace(/-----END PRIVATE KEY-----/, '')
    .replace(/\s+/g, '')
  return crypto.subtle.importKey(
    'pkcs8', // RSA private key: chuẩn WebCrypto chỉ nhận PKCS8 DER
    fromBase64(body) as unknown as BufferSource,
    { name: 'RSA-OAEP', hash: 'SHA-256' },
    false,
    ['decrypt']
  )
}

/**
 * Mã hóa payload cho Sở GD&ĐT:
 *   1. AES key ngẫu nhiên 32 byte (KHÔNG phái sinh từ mã trường)
 *   2. AES-256-GCM (IV 12B trước ciphertext — cùng layout lib/crypto.ts)
 *   3. Bọc AES key bằng RSA-OAEP-256 khóa công khai Sở
 */
export async function encryptForDoet(
  payload: unknown,
  publicPem: string
): Promise<DoetSealed> {
  const aesKeyBits = crypto.getRandomValues(new Uint8Array(32))
  const aesKey = await crypto.subtle.importKey(
    'raw',
    aesKeyBits as unknown as BufferSource,
    { name: 'AES-GCM' },
    false,
    ['encrypt']
  )
  const iv = crypto.getRandomValues(new Uint8Array(IV_BYTES))
  const ct = new Uint8Array(
    await crypto.subtle.encrypt(
      { name: 'AES-GCM', iv: iv as unknown as BufferSource },
      aesKey,
      textEncoder.encode(JSON.stringify(payload)) as unknown as BufferSource
    )
  )
  const wrapped = new Uint8Array(
    await crypto.subtle.encrypt(
      { name: 'RSA-OAEP' },
      await importRsaPublicKey(publicPem),
      aesKeyBits as unknown as BufferSource
    )
  )
  return {
    cipherB64: toBase64(concatBytes(iv, ct)),
    wrappedKeyB64: toBase64(wrapped),
  }
}

/**
 * Thanh tra Sở giải mã: private PEM (PKCS8) → unwrap AES key → AES-GCM decrypt.
 * PEM chỉ nằm trong RAM browser — không bao giờ gửi server.
 */
export async function decryptDoetPayload<T = unknown>(
  cipherB64: string,
  wrappedKeyB64: string,
  privatePem: string
): Promise<T> {
  const priv = await importRsaPrivateKey(privatePem)
  const aesKeyBits = new Uint8Array(
    await crypto.subtle.decrypt(
      { name: 'RSA-OAEP' },
      priv,
      fromBase64(wrappedKeyB64) as unknown as BufferSource
    )
  )
  const aesKey = await crypto.subtle.importKey(
    'raw',
    aesKeyBits as unknown as BufferSource,
    { name: 'AES-GCM' },
    false,
    ['decrypt']
  )
  const sealed = fromBase64(cipherB64)
  if (sealed.length <= IV_BYTES) throw new Error('Dữ liệu mã hóa quá ngắn')
  const pt = await crypto.subtle.decrypt(
    { name: 'AES-GCM', iv: sealed.subarray(0, IV_BYTES) as unknown as BufferSource },
    aesKey,
    sealed.subarray(IV_BYTES) as unknown as BufferSource
  )
  return JSON.parse(textDecoder.decode(pt)) as T
}
