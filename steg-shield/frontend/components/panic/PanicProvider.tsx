/**
 * STEG-SHIELD — PanicProvider (2.0)
 *
 * Chế độ hoảng loạn toàn cục: hoạt động trên MỌI trang (mount ở app/layout.tsx).
 *  - Kích hoạt máy tính: Ctrl+Shift+X hoặc F1
 *  - Kích hoạt điện thoại: Chạm 3 ngón tay giữ 800ms (Touch Gesture)
 *  - KHÔNG tự tắt — Thoát: kích hoạt lại chính combo/cử chỉ đó
 *  - Xóa vết: history.replaceState về trang học tập giả, đổi title,
 *    xóa sessionStorage của portal
 */
'use client'

import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'
import PanicOverlay from './PanicOverlay'

interface PanicContextValue {
  isActive: boolean
  activate: () => void
  deactivate: () => void
}

const PanicContext = createContext<PanicContextValue>({
  isActive: false,
  activate: () => {},
  deactivate: () => {},
})

export const usePanic = () => useContext(PanicContext)

/** URL + title "vô hại" khi bật panic — trỏ về trang chủ trường */
const FAKE_PATH = '/'
const FAKE_TITLE = 'THPT Dương Văn Thì - Lớp học trực tuyến'
const SITE_TITLE = 'THPT Dương Văn Thì'
const TOUCH_HOLD_MS = 800 // Giữ 3 ngón 800ms để tránh kích hoạt nhầm khi vuốt

export default function PanicProvider({ children }: { children: React.ReactNode }) {
  const [isActive, setIsActive] = useState(false)
  const savedRef = useRef<{ path: string; title: string } | null>(null)
  const touchTimerRef = useRef<NodeJS.Timeout | null>(null)
  const isActiveRef = useRef(isActive)
  isActiveRef.current = isActive

  const cleanTraces = useCallback(() => {
    // Xóa toàn bộ dấu vết portal trong sessionStorage
    try {
      const toRemove: string[] = []
      for (let i = 0; i < sessionStorage.length; i++) {
        const k = sessionStorage.key(i)
        if (k && /portal|steg|secure/i.test(k)) toRemove.push(k)
      }
      toRemove.forEach((k) => sessionStorage.removeItem(k))
    } catch {
      /* private mode */
    }
    // URL → trang học tập giả (không thêm entry lịch sử)
    try {
      window.history.replaceState(null, FAKE_TITLE, FAKE_PATH)
    } catch {
      /* ignore */
    }
    document.title = FAKE_TITLE
  }, [])

  const activate = useCallback(() => {
    if (isActiveRef.current) return
    savedRef.current = {
      path: window.location.pathname + window.location.search,
      title: document.title,
    }
    cleanTraces()
    setIsActive(true)
  }, [cleanTraces])

  const deactivate = useCallback(() => {
    setIsActive(false)
    document.title = savedRef.current?.title || SITE_TITLE
    try {
      window.history.replaceState(null, '', savedRef.current?.path || '/')
    } catch {
      /* ignore */
    }
  }, [])

  // 1. Phím tắt máy tính (Ctrl+Shift+X, F1)
  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      const key = e.key.toLowerCase()
      const combo = e.ctrlKey && e.shiftKey && key === 'x'
      const f1 = e.key === 'F1'
      if (!combo && !f1) return
      e.preventDefault()
      e.stopPropagation()
      if (isActiveRef.current) deactivate()
      else activate()
    }
    window.addEventListener('keydown', onKeyDown, true) // capture: ưu tiên trước mọi handler
    return () => window.removeEventListener('keydown', onKeyDown, true)
  }, [activate, deactivate])

  // 2. Cử chỉ cảm ứng 3 ngón điện thoại (U4 — Cam kết Top 30)
  useEffect(() => {
    const clearTimer = () => {
      if (touchTimerRef.current) {
        clearTimeout(touchTimerRef.current)
        touchTimerRef.current = null
      }
    }

    const onTouchStart = (e: TouchEvent) => {
      if (e.touches.length === 3) {
        clearTimer()
        touchTimerRef.current = setTimeout(() => {
          if (isActiveRef.current) {
            deactivate()
          } else {
            activate()
          }
          clearTimer()
        }, TOUCH_HOLD_MS)
      } else {
        clearTimer()
      }
    }

    const onTouchEnd = (e: TouchEvent) => {
      if (e.touches.length < 3) {
        clearTimer()
      }
    }

    const onTouchCancel = () => {
      clearTimer()
    }

    window.addEventListener('touchstart', onTouchStart, { passive: true })
    window.addEventListener('touchend', onTouchEnd, { passive: true })
    window.addEventListener('touchcancel', onTouchCancel, { passive: true })

    return () => {
      clearTimer()
      window.removeEventListener('touchstart', onTouchStart)
      window.removeEventListener('touchend', onTouchEnd)
      window.removeEventListener('touchcancel', onTouchCancel)
    }
  }, [activate, deactivate])

  return (
    <PanicContext.Provider value={{ isActive, activate, deactivate }}>
      {children}
      {isActive && <PanicOverlay />}
    </PanicContext.Provider>
  )
}
