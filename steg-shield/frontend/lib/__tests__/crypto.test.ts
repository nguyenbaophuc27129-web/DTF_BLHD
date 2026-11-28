/**
 * Test lib/crypto.ts — đối chiếu vector chuẩn (khớp Python hashlib).
 * Chạy: npm test
 */
import { describe, it, expect } from 'vitest'
import {
  toBase64, fromBase64, toHex, sha256Hex,
  deriveKeyBits, deriveAesSecret,
  encryptJson, decryptJson, encryptBytes, decryptBytes,
} from '../crypto'

const encoder = new TextEncoder()

describe('sha256Hex', () => {
  it('khớp vector chuẩn SHA-256 ("abc")', async () => {
    expect(await sha256Hex(encoder.encode('abc'))).toBe(
      'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad'
    )
  })

  it('khớp vector chuẩn SHA-256 (rỗng)', async () => {
    expect(await sha256Hex(new Uint8Array(0))).toBe(
      'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'
    )
  })
})

describe('deriveKeyBits (PBKDF2-SHA256)', () => {
  // Vector chuẩn RFC 7914 / stackexchange: password="password", salt="salt"
  it('khớp vector chuẩn 1 vòng', async () => {
    const bits = await deriveKeyBits('password', toBase64(encoder.encode('salt')), 1)
    expect(toHex(bits)).toBe(
      '120fb6cffcf8b32c43e7225256c4f837a86548c92ccc35480805987cb70be17b'
    )
  })

  it('khớp vector chuẩn 4096 vòng', async () => {
    const bits = await deriveKeyBits('password', toBase64(encoder.encode('salt')), 4096)
    expect(toHex(bits)).toBe(
      'c5e478d59288c841aa530db6845c4c8d962893a001ce4e11a4963873aa98134a'
    )
  })

  it('cùng mã + salt → cùng challenge (server bcrypt đối chiếu được)', async () => {
    const a = await deriveAesSecret('MA-BAO-MAT-2026', 'YWJjZGVmZ2hpamtsbW5vcA==')
    const b = await deriveAesSecret('MA-BAO-MAT-2026', 'YWJjZGVmZ2hpamtsbW5vcA==')
    expect(a.challenge).toBe(b.challenge)
    expect(a.challenge).toHaveLength(64)
  })

  it('mã khác → challenge khác', async () => {
    const a = await deriveAesSecret('MA-01', 'YWJjZGVmZ2hpamtsbW5vcA==')
    const b = await deriveAesSecret('MA-02', 'YWJjZGVmZ2hpamtsbW5vcA==')
    expect(a.challenge).not.toBe(b.challenge)
  })
})

describe('AES-256-GCM encrypt/decrypt', () => {
  it('vòng encryptJson → decryptJson giữ nguyên dữ liệu tiếng Việt', async () => {
    const { key } = await deriveAesSecret('secret', 'c2FsdDEyMzQ1Njc4')
    const evidence = {
      messages: ['Mày chết với tao', 'Hẹn cổng trường 4h30 😈'],
      description: 'Bị đánh ở sau nhà thể chất',
      images: ['data:image/jpeg;base64,/9j/4AAQ'],
      audios: ['data:audio/webm;base64,GkXfo59ChoEBQveBAULygQ8='],
      contact: 'Em muốn nhờ cô Mai GVCN hỗ trợ, SĐT 0912345678',
    }
    const encrypted = await encryptJson(key, evidence)
    const decrypted = await decryptJson<typeof evidence>(key, encrypted)
    expect(decrypted).toEqual(evidence)
  })

  it('gói tin có trường contact và audio giữ nguyên tính bảo mật client-side', async () => {
    const { key } = await deriveAesSecret('matkhau-thpt-dvt', 'c2FsdDIwMjYxMTA0')
    const payload = {
      contact: 'Liên hệ qua Zalo mẹ: 0988776655',
      audios: ['data:audio/webm;base64,voice-data-16kbps'],
    }
    const encrypted = await encryptJson(key, payload)
    // Không chứa chuỗi nhạy cảm dạng plaintext trong ciphertext
    const textDecoder = new TextDecoder()
    const rawCiphertext = textDecoder.decode(encrypted)
    expect(rawCiphertext.includes('0988776655')).toBe(false)
    expect(rawCiphertext.includes('Zalo')).toBe(false)
    const decrypted = await decryptJson<typeof payload>(key, encrypted)
    expect(decrypted.contact).toBe('Liên hệ qua Zalo mẹ: 0988776655')
  })

  it('sai khóa → giải mã phải fail', async () => {
    const k1 = (await deriveAesSecret('đúng', 'c2FsdDEyMzQ1Njc4')).key
    const k2 = (await deriveAesSecret('sai', 'c2FsdDEyMzQ1Njc4')).key
    const payload = await encryptJson(k1, { x: 1 })
    await expect(decryptJson(k2, payload)).rejects.toThrow()
  })

  it('mỗi lần mã hóa IV khác nhau → ciphertext khác nhau', async () => {
    const { key } = await deriveAesSecret('secret', 'c2FsdDEyMzQ1Njc4')
    const a = await encryptBytes(key, encoder.encode('same'))
    const b = await encryptBytes(key, encoder.encode('same'))
    expect(Array.from(a)).not.toEqual(Array.from(b))
  })

  it('tham nhũng 1 byte → giải mã fail (phát hiện giả mạo)', async () => {
    const { key } = await deriveAesSecret('secret', 'c2FsdDEyMzQ1Njc4')
    const payload = await encryptJson(key, { important: true })
    payload[payload.length - 1] ^= 0xff
    await expect(decryptJson(key, payload)).rejects.toThrow()
  })
})

describe('byte helpers', () => {
  it('toBase64/fromBase64 vòng lại khớp', () => {
    const bytes = new Uint8Array([0, 1, 2, 250, 251, 255])
    expect(Array.from(fromBase64(toBase64(bytes)))).toEqual(Array.from(bytes))
  })
})
