/**
 * STEG-SHIELD — PanicOverlay
 * Toàn màn hình "lớp học trực tuyến" giả, che hoàn toàn nội dung trước đó.
 * KHÔNG có nút thoát nhìn thấy — chỉ thoát bằng combo (Ctrl+Shift+X / F1)
 * qua PanicProvider. Giao diện phải vô hại nếu giáo viên nhìn vào.
 */
'use client'

import { useState } from 'react'

const TABS = [
  { id: 'study', label: '📚 Học tập' },
  { id: 'assignments', label: '📝 Bài tập' },
  { id: 'schedule', label: '📅 Thời khóa biểu' },
] as const

export default function PanicOverlay() {
  const [tab, setTab] = useState<(typeof TABS)[number]['id']>('study')

  return (
    <div className="fixed inset-0 z-[9999] bg-gray-50 overflow-auto">
      {/* Header */}
      <header className="bg-white shadow-md">
        <div className="container mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <div className="w-12 h-12 bg-blue-600 rounded-full flex items-center justify-center">
              <span className="text-white text-lg font-bold">D</span>
            </div>
            <div>
              <h1 className="text-lg font-bold text-gray-800">THPT Dương Văn Thì</h1>
              <p className="text-sm text-gray-600">Cổng học trực tuyến</p>
            </div>
          </div>
          <div className="text-sm text-gray-500">
            Xin chào, học sinh lớp 11A4
          </div>
        </div>
      </header>

      <div className="container mx-auto px-4 py-8 max-w-4xl">
        {/* Tabs */}
        <div className="flex gap-2 mb-6">
          {TABS.map((t) => (
            <button
              key={t.id}
              onClick={() => setTab(t.id)}
              className={`px-6 py-3 rounded-lg font-semibold transition ${
                tab === t.id ? 'bg-blue-600 text-white' : 'bg-white text-gray-600 hover:bg-gray-100'
              }`}
            >
              {t.label}
            </button>
          ))}
        </div>

        <div className="bg-white rounded-lg shadow-md p-8 min-h-[400px]">
          {tab === 'study' && (
            <div className="space-y-4">
              <h2 className="text-xl font-bold mb-4">Nội dung học tập hôm nay</h2>
              <div className="p-4 bg-blue-50 rounded-lg">
                <h3 className="font-semibold">Toán — Đại số 11</h3>
                <p className="text-sm text-gray-600 mt-2">
                  Bài tập về nhà: Chương 4, bài 1–5. Nộp qua zalo lớp trước thứ 5.
                </p>
              </div>
              <div className="p-4 bg-green-50 rounded-lg">
                <h3 className="font-semibold">Ngữ văn 11</h3>
                <p className="text-sm text-gray-600 mt-2">Đọc thêm tác phẩm: Chí Phèo (Nam Cao).</p>
              </div>
              <div className="p-4 bg-orange-50 rounded-lg">
                <h3 className="font-semibold">Vật lý 11</h3>
                <p className="text-sm text-gray-600 mt-2">
                  Xem video bài "Động học chất điểm", làm BT 1a–1e SGK tr.58.
                </p>
              </div>
            </div>
          )}
          {tab === 'assignments' && (
            <div className="space-y-4">
              <h2 className="text-xl font-bold mb-4">Bài tập cần nộp</h2>
              <div className="p-4 border border-gray-200 rounded-lg flex justify-between items-center">
                <div>
                  <p className="font-medium">Bài tập Toán — Chương 4</p>
                  <p className="text-sm text-gray-500">Hạn: thứ 5 tuần này</p>
                </div>
                <span className="text-xs bg-yellow-100 text-yellow-700 px-2 py-1 rounded">Chưa nộp</span>
              </div>
              <div className="p-4 border border-gray-200 rounded-lg flex justify-between items-center">
                <div>
                  <p className="font-medium">Lý thuyết Văn — Chí Phèo</p>
                  <p className="text-sm text-gray-500">Hạn: thứ 6 tuần này</p>
                </div>
                <span className="text-xs bg-yellow-100 text-yellow-700 px-2 py-1 rounded">Chưa nộp</span>
              </div>
            </div>
          )}
          {tab === 'schedule' && (
            <div className="space-y-2">
              <h2 className="text-xl font-bold mb-4">Thời khóa biểu lớp 11A4</h2>
              {[
                'Thứ 2: Toán – Văn – Anh – Lý – Sinh',
                'Thứ 3: Sử – Địa – Toán – GDCD – TD',
                'Thứ 4: Văn – Hoá – Anh – Tin – HĐTN',
                'Thứ 5: Toán – Lý – Hoá – Văn – Anh',
                'Thứ 6: Sinh – Sử – Toán – CN – SHL',
              ].map((row) => (
                <div key={row} className="p-3 bg-gray-50 rounded-lg text-sm text-gray-700">
                  {row}
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
