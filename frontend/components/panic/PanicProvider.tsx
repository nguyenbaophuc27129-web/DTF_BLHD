/**
 * STEG-SHIELD — PanicProvider (2.0)
 *
 * Chế độ hoảng loạn toàn cục: hoạt động trên MỌI trang (mount ở app/layout.tsx).
 *  - Kích hoạt: Ctrl+Shift+X hoặc F1
 *  - KHÔNG tự tắt (khác bản 1.0 có bug setTimeout 5s)
 *  - Thoát: nhấn lại chính combo đó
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

export default function PanicProvider({ children }: { children: React.ReactNode }) {
  const [isActive, setIsActive] = useState(false)
  const savedRef = useRef<{ path: string; title: string } | null>(null)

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
    if (isActive) return
    savedRef.current = {
      path: window.location.pathname + window.location.search,
      title: document.title,
    }
    cleanTraces()
    setIsActive(true)
  }, [isActive, cleanTraces])

  const deactivate = useCallback(() => {
    setIsActive(false)
    document.title = savedRef.current?.title || SITE_TITLE
    try {
      window.history.replaceState(null, '', savedRef.current?.path || '/')
    } catch {
      /* ignore */
    }
  }, [])

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      const key = e.key.toLowerCase()
      const combo = e.ctrlKey && e.shiftKey && key === 'x'
      const f1 = e.key === 'F1'
      if (!combo && !f1) return
      e.preventDefault()
      e.stopPropagation()
      if (isActive) deactivate()
      else activate()
    }
    window.addEventListener('keydown', onKeyDown, true) // capture: ưu tiên trước mọi handler
    return () => window.removeEventListener('keydown', onKeyDown, true)
  }, [isActive, activate, deactivate])

  return (
    <PanicContext.Provider value={{ isActive, activate, deactivate }}>
      {children}
      {isActive && <PanicOverlay />}
    </PanicContext.Provider>
  )
}
