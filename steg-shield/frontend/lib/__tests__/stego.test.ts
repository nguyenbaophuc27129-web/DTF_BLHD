/**
 * Test lib/stego.ts — các hàm pure (container SGSH + LSB).
 * Vòng đời Canvas thật (nhúng→PNG→trích) test ở trang /dev/stego-test.
 * Chạy: npm test
 */
import { describe, it, expect } from 'vitest'
import {
  SGSH_MAGIC, wrapContainer, unwrapContainerFromImageData,
  embedIntoImageData, extractBytes, estimateCapacity,
} from '../stego'

/** Tạo ImageData giả trong Node (duck-type, chỉ dùng data/width/height). */
function fakeImageData(width: number, height: number) {
  return {
    data: new Uint8ClampedArray(width * height * 4),
    width,
    height,
    colorSpace: 'srgb' as const,
  } as unknown as ImageData
}

/** Tô màu nền để ảnh không toàn số 0 (giả lập ảnh cover thật). */
function fillPattern(img: ImageData) {
  for (let i = 0; i < img.data.length; i += 4) {
    img.data[i] = (i * 7) % 256
    img.data[i + 1] = (i * 13) % 256
    img.data[i + 2] = (i * 29) % 256
    img.data[i + 3] = 255
  }
}

describe('container SGSH', () => {
  it('header: magic + độ dài big-endian', () => {
    const payload = new Uint8Array(300).fill(0xab)
    const wrapped = wrapContainer(payload)
    expect(wrapped.length).toBe(8 + 300)
    expect(Array.from(wrapped.subarray(0, 4))).toEqual(Array.from(SGSH_MAGIC))
    expect((wrapped[4] << 24) | (wrapped[5] << 16) | (wrapped[6] << 8) | wrapped[7]).toBe(300)
  })
})

describe('estimateCapacity', () => {
  it('ảnh 1200×900 chứa được ~405.000 byte (~395KiB) — đủ bằng chứng + ảnh nén', () => {
    const cap = estimateCapacity(1200, 900)
    expect(cap).toBe(405_000 - 8)
    // Ảnh nén 720px JPEG 0.7 thường ≤150KB → base64 ~200KB + text: vẫn dư
    expect(cap).toBeGreaterThan(380 * 1024)
  })
})

describe('LSB embed/extract (pure)', () => {
  it('vòng nhúng → trích giữ nguyên dữ liệu', () => {
    const img = fakeImageData(1200, 900)
    fillPattern(img)
    const payload = new TextEncoder().encode('Bằng chứng bí mật: hẹn cổng trường 4h30!')
    const wrapped = wrapContainer(payload)
    embedIntoImageData(img, wrapped)
    const result = unwrapContainerFromImageData(img)
    expect(result).not.toBeNull()
    expect(new TextDecoder().decode(result!)).toBe(
      'Bằng chứng bí mật: hẹn cổng trường 4h30!'
    )
  })

  it('alpha luôn khóa 255 (ảnh đục, không lộ)', () => {
    const img = fakeImageData(100, 100)
    fillPattern(img)
    embedIntoImageData(img, wrapContainer(new Uint8Array(50).fill(1)))
    for (let i = 3; i < img.data.length; i += 4) {
      expect(img.data[i]).toBe(255)
    }
  })

  it('mỗi kênh chỉ thay đổi bit cuối (ảnh nhìn không khác)', () => {
    const before = fakeImageData(64, 64)
    fillPattern(before)
    const after = fakeImageData(64, 64)
    after.data.set(before.data)
    embedIntoImageData(after, wrapContainer(new Uint8Array(200).fill(0b10101010)))
    let maxDelta = 0
    for (let i = 0; i < before.data.length; i++) {
      maxDelta = Math.max(maxDelta, Math.abs(before.data[i] - after.data[i]))
    }
    expect(maxDelta).toBeLessThanOrEqual(1)
  })

  it('ảnh rác (không có SGSH) → trả null, không crash', () => {
    const img = fakeImageData(100, 100)
    fillPattern(img)
    expect(unwrapContainerFromImageData(img)).toBeNull()
  })

  it('payload sai độ dài (hỏng) → trả null', () => {
    const img = fakeImageData(100, 100)
    fillPattern(img)
    const wrapped = wrapContainer(new Uint8Array(50))
    wrapped[4] = 0xff // độ dài tối đa 4GB — vượt capacity → bị chặn
    embedIntoImageData(img, wrapped)
    expect(unwrapContainerFromImageData(img)).toBeNull()
  })

  it('extractBytes đọc lại đúng byte đã nhúng', () => {
    const img = fakeImageData(100, 100)
    fillPattern(img)
    const data = new Uint8Array([0x53, 0x47, 0x53, 0x48, 0, 0, 0, 5, 1, 2, 3, 4, 5])
    embedIntoImageData(img, data)
    expect(Array.from(extractBytes(img, data.length))).toEqual(Array.from(data))
  })

  it('nhúng quá dung lượng → throw lỗi rõ ràng', () => {
    const img = fakeImageData(10, 10) // capacity = 37 byte
    expect(() => embedIntoImageData(img, new Uint8Array(500))).toThrow(/vượt dung lượng/)
  })
})
