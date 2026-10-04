/**
 * STEG-SHIELD — Trang kiểm tra stego client-side (dev only)
 *
 * Test vòng đời thật trong browser: cover PNG → mã hóa → nhúng LSB →
 * data URL PNG → trích LSB → giải mã → so sánh.
 * Mở: http://localhost:3001/dev/stego-test
 */
'use client'

import { useState } from 'react'
import { deriveAesSecret, encryptJson, decryptJson } from '@/lib/crypto'
import { embedPayloadIntoCover, extractPayloadFromStego, estimateCapacity } from '@/lib/stego'

const COVERS = ['/covers/cover-baitap.png', '/covers/cover-tkb.png', '/covers/cover-ghichu.png']

interface TestLog {
  name: string
  ok: boolean
  detail: string
}

export default function StegoTestPage() {
  const [running, setRunning] = useState(false)
  const [logs, setLogs] = useState<TestLog[]>([])
  const [stegoPreview, setStegoPreview] = useState<string | null>(null)

  const addLog = (name: string, ok: boolean, detail: string) =>
    setLogs((prev) => [...prev, { name, ok, detail }])

  const runTest = async (cover: string) => {
    setRunning(true)
    setLogs([])
    setStegoPreview(null)
    try {
      // 1. Load + capacity
      const capacity = estimateCapacity(1200, 900)
      addLog('Capacity 1200×900', capacity > 0, `${capacity} bytes (~${Math.floor(capacity / 1024)}KB)`)

      // 2. Encrypt payload mẫu (tiếng Việt + emoji + ảnh nhỏ giả)
      const t0 = performance.now()
      const { key, challenge } = await deriveAesSecret('MA-TEST', 'c2FsdDEyMzQ1Njc4')
      const payload = {
        messages: ['Test tiếng Việt có dấu: ĐÀ LẠT đẹp quá! 😈 1234567890'],
        images: ['data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQABAAD...'],
        description: 'Mô tả sự việc test vòng đời LSB + AES-GCM',
      }
      const ciphertext = await encryptJson(key, payload)
      addLog('Mã hóa AES-GCM', true, `${ciphertext.length} bytes, challenge=${challenge.slice(0, 12)}…`)

      // 3. Nhúng
      const { stegoDataUrl, payloadBytes } = await embedPayloadIntoCover(cover, ciphertext)
      setStegoPreview(stegoDataUrl)
      addLog('Nhúng LSB vào cover', true, `${payloadBytes}B payload, ảnh stego ${Math.round(stegoDataUrl.length / 1024)}KB data URL`)

      // 4. Trích (qua data URL — giống dashboard sẽ làm với signed URL)
      const extracted = await extractPayloadFromStego(stegoDataUrl)
      if (!extracted) {
        addLog('Trích container SGSH', false, 'Không tìm thấy magic SGSH!')
        return
      }
      addLog('Trích container SGSH', true, `${extracted.length} bytes`)

      // 5. So sánh byte
      const sameBytes =
        extracted.length === ciphertext.length &&
        extracted.every((b, i) => b === ciphertext[i])
      addLog('Bytes khớp tuyệt đối', sameBytes, sameBytes ? 'OK' : 'LEAK — LSB bị hỏng!')
      if (!sameBytes) return

      // 6. Giải mã
      const decoded = await decryptJson<typeof payload>(key, extracted)
      const match = JSON.stringify(decoded) === JSON.stringify(payload)
      addLog('Giải mã AES + so nội dung', match, match ? 'ROUND-TRIP PASS ✓' : 'Nội dung lệch!')
      addLog('Tổng thời gian', true, `${Math.round(performance.now() - t0)} ms`)
    } catch (err: any) {
      addLog('LỖI', false, err.message || String(err))
    } finally {
      setRunning(false)
    }
  }

  return (
    <div className="min-h-screen bg-slate-950 text-white p-8">
      <h1 className="text-2xl font-bold mb-2">🧪 Stego Client-Side Test</h1>
      <p className="text-slate-400 mb-6">
        Chạy vòng đời đầy đủ trên browser: PBKDF2 → AES-GCM → nhúng LSB Canvas → PNG → trích → giải mã.
      </p>

      <div className="flex gap-3 mb-6">
        {COVERS.map((cover) => (
          <button
            key={cover}
            disabled={running}
            onClick={() => runTest(cover)}
            className="px-4 py-2 bg-blue-600 hover:bg-blue-700 disabled:opacity-50 rounded-lg text-sm font-medium"
          >
            Test {cover.split('/').pop()}
          </button>
        ))}
      </div>

      <div className="space-y-2 max-w-2xl font-mono text-sm">
        {logs.map((log, i) => (
          <div
            key={i}
            className={`px-4 py-2 rounded border ${
              log.ok
                ? 'bg-green-950/50 border-green-800 text-green-300'
                : 'bg-red-950/50 border-red-800 text-red-300'
            }`}
          >
            {log.ok ? '✓' : '✗'} <strong>{log.name}</strong> — {log.detail}
          </div>
        ))}
      </div>

      {stegoPreview && (
        <div className="mt-6">
          <p className="text-slate-400 mb-2 text-sm">Ảnh stego (nhìn như bài tập bình thường):</p>
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src={stegoPreview} alt="stego" className="max-w-md rounded border border-slate-700" />
        </div>
      )}
    </div>
  )
}
