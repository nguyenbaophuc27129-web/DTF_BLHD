/**
 * STEG-SHIELD — Dashboard layout
 * Bảo vệ route (không JWT → về login), header + hộp thư thông báo.
 */
'use client'

import { useState, useEffect, useCallback } from 'react'
import { useRouter, usePathname } from 'next/navigation'
import Link from 'next/link'
import { Bell, LogOut, ShieldCheck, RefreshCw } from 'lucide-react'
import { api } from '@/lib/api'
import { getToken, getUser, clearSession } from '@/lib/session'

interface NotificationItem {
  id: string
  title: string
  content: string
  type: string
  report_id: string | null
  is_read: boolean
  created_at: string
}

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  const router = useRouter()
  const pathname = usePathname()
  const [user, setUser] = useState<ReturnType<typeof getUser>>(null)
  const [notifications, setNotifications] = useState<NotificationItem[]>([])
  const [showNotif, setShowNotif] = useState(false)
  const [checked, setChecked] = useState(false)

  const isLoginPage = pathname.includes('/dashboard/login')

  const loadNotifications = useCallback(async () => {
    const token = getToken()
    if (!token) return
    try {
      setNotifications(await api.getNotifications(token))
    } catch {
      /* im lặng —Bell vẫn hiện */
    }
  }, [])

  useEffect(() => {
    if (isLoginPage) {
      setChecked(true)
      return
    }
    const token = getToken()
    if (!token) {
      router.replace('/dashboard/login')
      return
    }
    setUser(getUser())
    loadNotifications()
    setChecked(true)
  }, [isLoginPage, router, loadNotifications])

  // Đóng khay thông báo khi bấm ra ngoài
  useEffect(() => {
    if (!showNotif) return
    const close = () => setShowNotif(false)
    window.addEventListener('click', close)
    return () => window.removeEventListener('click', close)
  }, [showNotif])

  if (isLoginPage || !checked) {
    return isLoginPage ? children : (
      <div className="min-h-screen bg-slate-900 flex items-center justify-center text-slate-400">
        Đang kiểm tra phiên đăng nhập…
      </div>
    )
  }

  const unread = notifications.filter((n) => !n.is_read).length

  const handleMarkRead = async (id: string) => {
    const token = getToken()
    if (!token) return
    await api.markNotificationRead(token, id).catch(() => {})
    setNotifications((prev) => prev.map((n) => (n.id === id ? { ...n, is_read: true } : n)))
  }

  const handleLogout = () => {
    clearSession()
    router.replace('/dashboard/login')
  }

  return (
    <div className="min-h-screen bg-slate-100">
      {/* Header */}
      <header className="bg-slate-900 text-white sticky top-0 z-40">
        <div className="container mx-auto px-4 py-3 flex items-center justify-between gap-4">
          <div className="flex items-center gap-6">
            <Link href="/dashboard" className="flex items-center gap-2 font-semibold">
              <ShieldCheck className="text-blue-400" size={22} />
              STEG-SHIELD
            </Link>
            <nav className="hidden md:flex items-center gap-1 text-sm">
              <Link
                href="/dashboard"
                className={`px-3 py-1.5 rounded-lg ${
                  pathname === '/dashboard' ? 'bg-slate-800 text-white' : 'text-slate-300 hover:bg-slate-800'
                }`}
              >
                Báo cáo
              </Link>
              <Link
                href="/dashboard/stats"
                className={`px-3 py-1.5 rounded-lg ${
                  pathname.startsWith('/dashboard/stats') ? 'bg-slate-800 text-white' : 'text-slate-300 hover:bg-slate-800'
                }`}
              >
                Thống kê
              </Link>
            </nav>
          </div>

          <div className="flex items-center gap-3">
            {/* Notification bell */}
            <div className="relative" onClick={(e) => e.stopPropagation()}>
              <button
                onClick={() => setShowNotif((v) => !v)}
                className="relative p-2 rounded-lg hover:bg-slate-800"
                aria-label="Thông báo"
              >
                <Bell size={20} />
                {unread > 0 && (
                  <span className="absolute -top-0.5 -right-0.5 bg-red-500 text-white text-[10px] font-bold rounded-full min-w-[18px] h-[18px] flex items-center justify-center px-1">
                    {unread}
                  </span>
                )}
              </button>
              {showNotif && (
                <div className="absolute right-0 mt-2 w-96 max-h-[70vh] overflow-auto bg-white text-gray-800 rounded-xl shadow-2xl border border-slate-200">
                  <div className="flex items-center justify-between px-4 py-2.5 border-b border-slate-100">
                    <span className="font-semibold text-sm">Thông báo</span>
                    <button
                      onClick={loadNotifications}
                      className="text-slate-400 hover:text-slate-600"
                      aria-label="Làm mới"
                    >
                      <RefreshCw size={14} />
                    </button>
                  </div>
                  {notifications.length === 0 ? (
                    <p className="px-4 py-6 text-sm text-slate-400 text-center">Chưa có thông báo</p>
                  ) : (
                    notifications.map((n) => (
                      <button
                        key={n.id}
                        onClick={() => handleMarkRead(n.id)}
                        className={`w-full text-left px-4 py-3 border-b border-slate-50 hover:bg-slate-50 transition ${
                          n.is_read ? 'opacity-50' : ''
                        }`}
                      >
                        <div className="flex items-start gap-2">
                          {!n.is_read && <span className="mt-1.5 w-2 h-2 bg-blue-500 rounded-full shrink-0" />}
                          <div>
                            <p className="text-sm font-semibold">{n.title}</p>
                            <p className="text-xs text-gray-500 mt-0.5">{n.content}</p>
                            <p className="text-[10px] text-gray-400 mt-1">
                              {new Date(n.created_at).toLocaleString('vi-VN')}
                            </p>
                          </div>
                        </div>
                      </button>
                    ))
                  )}
                </div>
              )}
            </div>

            <div className="hidden sm:block text-sm">
              <span className="text-slate-300">{user?.full_name}</span>
              <span className="ml-2 text-[10px] uppercase bg-blue-600 px-2 py-0.5 rounded-full">
                {user?.role}
              </span>
            </div>
            <button
              onClick={handleLogout}
              className="p-2 rounded-lg hover:bg-slate-800 text-slate-300"
              aria-label="Đăng xuất"
            >
              <LogOut size={18} />
            </button>
          </div>
        </div>
      </header>

      <main className="container mx-auto px-4 py-6">{children}</main>
    </div>
  )
}
