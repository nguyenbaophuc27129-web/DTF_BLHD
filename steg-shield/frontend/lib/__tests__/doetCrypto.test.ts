/**
 * Test lib/doetCrypto.ts — kênh vượt cấp Sở GD&ĐT (hybrid RSA-OAEP).
 * Sinh cặp khóa RSA trong test (WebCrypto), round-trip đầy đủ.
 * Chạy: npm test
 */
import { describe, it, expect } from 'vitest'
import { encryptForDoet, decryptDoetPayload } from '../doetCrypto'
import { toBase64 } from '../crypto'

function pemBody(b64: string, lineLen = 64): string {
  const lines: string[] = []
  for (let i = 0; i < b64.length; i += lineLen) lines.push(b64.slice(i, i + lineLen))
  return lines.join('\n')
}

async function genKeyPair(): Promise<{ publicPem: string; privatePem: string }> {
  const pair = await crypto.subtle.generateKey(
    { name: 'RSA-OAEP', modulusLength: 2048, publicExponent: new Uint8Array([1, 0, 1]), hash: 'SHA-256' },
    true,
    ['encrypt', 'decrypt']
  )
  const spki = await crypto.subtle.exportKey('spki', pair.publicKey)
  const pkcs8 = await crypto.subtle.exportKey('pkcs8', pair.privateKey)
  return {
    publicPem: `-----BEGIN PUBLIC KEY-----\n${pemBody(toBase64(new Uint8Array(spki)))}\n-----END PUBLIC KEY-----`,
    privatePem: `-----BEGIN PRIVATE KEY-----\n${pemBody(toBase64(new Uint8Array(pkcs8)))}\n-----END PRIVATE KEY-----`,
  }
}

describe('doetCrypto (kênh vượt cấp)', () => {
  it('round-trip: mã hóa bằng khóa công khai → giải mã bằng khóa riêng', async () => {
    const { publicPem, privatePem } = await genKeyPair()
    const payload = {
      noi_dung: 'Tố cáo giáo viên A ép học sinh nộp tiền quản lý lớp',
      emergency: true,
      n: 12345,
    }
    const sealed = await encryptForDoet(payload, publicPem)
    expect(sealed.wrappedKeyB64.length).toBeGreaterThan(300) // RSA-2048 = 256 byte → b64 ~344
    expect(sealed.cipherB64.length).toBeGreaterThan(0)

    const decoded = await decryptDoetPayload<typeof payload>(
      sealed.cipherB64,
      sealed.wrappedKeyB64,
      privatePem
    )
    expect(decoded).toEqual(payload)
  })

  it('khóa riêng SAI → ném lỗi (không giải được)', async () => {
    const a = await genKeyPair()
    const b = await genKeyPair()
    const sealed = await encryptForDoet({ secret: 'x' }, a.publicPem)
    await expect(
      decryptDoetPayload(sealed.cipherB64, sealed.wrappedKeyB64, b.privatePem)
    ).rejects.toThrow()
  })

  it('mỗi lần mã hóa sinh AES key + IV mới (khác ciphertext)', async () => {
    const { publicPem } = await genKeyPair()
    const s1 = await encryptForDoet({ same: 'payload' }, publicPem)
    const s2 = await encryptForDoet({ same: 'payload' }, publicPem)
    expect(s1.cipherB64).not.toBe(s2.cipherB64)
    expect(s1.wrappedKeyB64).not.toBe(s2.wrappedKeyB64)
  })
})
