/**
 * STEG-SHIELD — Client-side Steganography (LSB + Canvas API)
 *
 * Container tự định nghĩa SGSH:
 *   magic "SGSH" (4 byte) + độ dài payload (4 byte big-endian) + payload
 * Payload = IV (12B) || ciphertext+tag (AES-GCM) — xem lib/crypto.ts
 *
 * Nhúng LSB-first vào kênh R, G, B của từng pixel (bỏ qua alpha,
 * alpha luôn khóa 255 → ảnh PNG đục, không bị browser làm hỏng).
 * CHỈ dùng PNG: JPEG làm mất bit LSB.
 */
import { concatBytes, fromBase64 } from './crypto'

export const SGSH_MAGIC = new Uint8Array([0x53, 0x47, 0x53, 0x48]) // "SGSH"
const HEADER_BYTES = 8 // magic 4 + length 4

// ===================== CONTAINER (pure — test được trong Node) =====================

export function wrapContainer(payload: Uint8Array): Uint8Array {
  const out = new Uint8Array(HEADER_BYTES + payload.length)
  out.set(SGSH_MAGIC, 0)
  new DataView(out.buffer).setUint32(4, payload.length, false) // big-endian
  out.set(payload, HEADER_BYTES)
  return out
}

/** Số byte payload tối đa chèn được vào ảnh w×h (kênh RGB). */
export function estimateCapacity(width: number, height: number): number {
  return Math.floor((width * height * 3) / 8) - HEADER_BYTES
}

/**
 * Đọc header từ chuỗi bit LSB của ImageData.
 * Trả về payload, hoặc null nếu không tìm thấy magic "SGSH" (ảnh rác).
 */
export function unwrapContainerFromImageData(img: ImageData): Uint8Array | null {
  const headerBytes = extractBytes(img, HEADER_BYTES)
  for (let i = 0; i < 4; i++) {
    if (headerBytes[i] !== SGSH_MAGIC[i]) return null
  }
  const view = new DataView(headerBytes.buffer)
  const length = view.getUint32(4, false)
  if (length === 0 || length > estimateCapacity(img.width, img.height)) return null
  return extractBytes(img, HEADER_BYTES + length).subarray(HEADER_BYTES)
}

// ===================== LSB (pure — test được trong Node) =====================

/** Nhúng data (đã gồm header) vào ImageData qua LSB kênh R,G,B. */
export function embedIntoImageData(img: ImageData, data: Uint8Array): ImageData {
  const px = img.data
  const totalBits = data.length * 8
  if (totalBits > estimateCapacity(img.width, img.height) * 8) {
    throw new Error(
      `Dữ liệu (${data.length}B) vượt dung lượng ảnh (${estimateCapacity(img.width, img.height)}B)`
    )
  }
  let bitIndex = 0
  for (let i = 0; i < px.length && bitIndex < totalBits; i += 4) {
    for (let c = 0; c < 3; c++) {
      if (bitIndex >= totalBits) break
      const bit = (data[bitIndex >> 3] >> (7 - (bitIndex & 7))) & 1
      px[i + c] = (px[i + c] & 0xfe) | bit
      bitIndex++
    }
    px[i + 3] = 255 // alpha khóa đục
  }
  return img
}

/** Trích n byte đầu từ LSB kênh R,G,B. */
export function extractBytes(img: ImageData, byteCount: number): Uint8Array {
  const out = new Uint8Array(byteCount)
  const px = img.data
  const totalBits = byteCount * 8
  let bitIndex = 0
  for (let i = 0; i < px.length && bitIndex < totalBits; i += 4) {
    for (let c = 0; c < 3; c++) {
      if (bitIndex >= totalBits) break
      out[bitIndex >> 3] |= (px[i + c] & 1) << (7 - (bitIndex & 7))
      bitIndex++
    }
  }
  return out
}

// ===================== CANVAS (browser) =====================

export function loadImage(src: string): Promise<HTMLImageElement> {
  return new Promise((resolve, reject) => {
    const img = new Image()
    img.onload = () => resolve(img)
    img.onerror = () => reject(new Error('Không tải được ảnh'))
    img.src = src
  })
}

export function imageToImageData(img: HTMLImageElement): ImageData {
  const canvas = document.createElement('canvas')
  canvas.width = img.naturalWidth
  canvas.height = img.naturalHeight
  const ctx = canvas.getContext('2d', { willReadFrequently: true })
  if (!ctx) throw new Error('Canvas 2D không khả dụng')
  ctx.drawImage(img, 0, 0)
  return ctx.getImageData(0, 0, canvas.width, canvas.height)
}

function imageDataToPngDataUrl(img: ImageData): string {
  const canvas = document.createElement('canvas')
  canvas.width = img.width
  canvas.height = img.height
  const ctx = canvas.getContext('2d')
  if (!ctx) throw new Error('Canvas 2D không khả dụng')
  ctx.putImageData(img, 0, 0)
  return canvas.toDataURL('image/png') // PNG lossless → giữ nguyên LSB
}

export interface EmbedResult {
  /** Ảnh stego PNG (data URL) để submit */
  stegoDataUrl: string
  capacityBytes: number
  payloadBytes: number
}

/**
 * Nhúng payload (đã mã hóa) vào ảnh cover.
 * Trả về data URL PNG + thông tin dung lượng cho "đồng hồ".
 */
export async function embedPayloadIntoCover(
  coverSrc: string,
  payload: Uint8Array
): Promise<EmbedResult> {
  const img = await loadImage(coverSrc)
  const imageData = imageToImageData(img)
  const capacity = estimateCapacity(imageData.width, imageData.height)
  if (payload.length > capacity) {
    throw new Error(
      `Nội dung (${Math.ceil(payload.length / 1024)}KB) vượt dung lượng ảnh ` +
        `(${Math.floor(capacity / 1024)}KB). Hãy bớt ảnh/tin nhắn đính kèm.`
    )
  }
  const container = wrapContainer(payload)
  embedIntoImageData(imageData, container)
  return {
    stegoDataUrl: imageDataToPngDataUrl(imageData),
    capacityBytes: capacity,
    payloadBytes: payload.length,
  }
}

/**
 * Trích payload từ ảnh stego. Trả null nếu ảnh không chứa container SGSH
 * (ảnh rác / ảnh thường → dashboard báo "không có bằng chứng").
 */
export async function extractPayloadFromStego(stegoSrc: string): Promise<Uint8Array | null> {
  const img = await loadImage(stegoSrc)
  const imageData = imageToImageData(img)
  return unwrapContainerFromImageData(imageData)
}

// ===================== COMPRESS (browser) =====================

/**
 * Nén ảnh bằng chứng: cạnh dài ≤ maxDim, JPEG quality.
 * Trả về data URL JPEG — để nhúng vào payload trước khi mã hóa.
 */
export async function compressImage(
  file: Blob,
  maxDim = 720,
  quality = 0.7
): Promise<string> {
  const src = await new Promise<string>((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = () => resolve(reader.result as string)
    reader.onerror = () => reject(new Error('Không đọc được file'))
    reader.readAsDataURL(file)
  })
  const img = await loadImage(src)
  const scale = Math.min(1, maxDim / Math.max(img.naturalWidth, img.naturalHeight))
  const w = Math.max(1, Math.round(img.naturalWidth * scale))
  const h = Math.max(1, Math.round(img.naturalHeight * scale))
  const canvas = document.createElement('canvas')
  canvas.width = w
  canvas.height = h
  const ctx = canvas.getContext('2d')
  if (!ctx) throw new Error('Canvas 2D không khả dụng')
  ctx.drawImage(img, 0, 0, w, h)
  return canvas.toDataURL('image/jpeg', quality)
}

// ===================== HASH FILE (browser) =====================

/** SHA-256 hex của data URL (phần base64) — dùng cho image_sha256 khi submit. */
export async function sha256OfDataUrl(dataUrl: string): Promise<string> {
  const { fromBase64, sha256Hex } = await import('./crypto')
  const b64 = dataUrl.includes(',') ? dataUrl.split(',')[1] : dataUrl
  return sha256Hex(fromBase64(b64))
}

/** Chuyển data URL PNG thành Uint8Array (để tính hash/chia nhỏ). */
export function dataUrlToBytes(dataUrl: string): Uint8Array {
  const b64 = dataUrl.includes(',') ? dataUrl.split(',')[1] : dataUrl
  return fromBase64(b64)
}
