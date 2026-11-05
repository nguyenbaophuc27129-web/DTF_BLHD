import { create } from 'zustand'

export interface AuthUser {
  id: string
  email: string
  full_name: string
  role: 'SUPER_ADMIN' | 'BGH' | 'GVCN' | string
  school_id: string
  assigned_class: string
}

interface AuthState {
  user: AuthUser | null
  token: string | null
  isLoading: boolean
  error: string | null
  login: (email: string, password: string) => Promise<{ success: boolean; error?: string }>
  register: (payload: { email: string; password: string; full_name: string; school_id?: string; role?: string; assigned_class?: string }) => Promise<{ success: boolean; error?: string }>
  logout: () => Promise<void>
  checkAuth: () => Promise<void>
}

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export const useAuthStore = create<AuthState>((set, get) => ({
  user: null,
  token: typeof window !== 'undefined' ? localStorage.getItem('steg_token') : null,
  isLoading: false,
  error: null,

  login: async (email, password) => {
    set({ isLoading: true, error: null })
    try {
      const res = await fetch(`${API_BASE}/api/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password })
      })
      const data = await res.json()
      if (!res.ok) {
        const errMsg = data.detail || 'Đăng nhập không thành công'
        set({ isLoading: false, error: errMsg })
        return { success: false, error: errMsg }
      }

      const token = data.access_token
      const user = data.user
      if (typeof window !== 'undefined') {
        localStorage.setItem('steg_token', token)
        localStorage.setItem('steg_user', JSON.stringify(user))
      }
      set({ token, user, isLoading: false, error: null })
      return { success: true }
    } catch (err: any) {
      const errMsg = err.message || 'Lỗi kết nối máy chủ'
      set({ isLoading: false, error: errMsg })
      return { success: false, error: errMsg }
    }
  },

  register: async (payload) => {
    set({ isLoading: true, error: null })
    try {
      const res = await fetch(`${API_BASE}/api/auth/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      })
      const data = await res.json()
      if (!res.ok) {
        const errMsg = data.detail || 'Đăng ký không thành công'
        set({ isLoading: false, error: errMsg })
        return { success: false, error: errMsg }
      }

      const token = data.access_token
      const user = data.user
      if (typeof window !== 'undefined') {
        localStorage.setItem('steg_token', token)
        localStorage.setItem('steg_user', JSON.stringify(user))
      }
      set({ token, user, isLoading: false, error: null })
      return { success: true }
    } catch (err: any) {
      const errMsg = err.message || 'Lỗi kết nối máy chủ'
      set({ isLoading: false, error: errMsg })
      return { success: false, error: errMsg }
    }
  },

  logout: async () => {
    const token = get().token
    if (token) {
      try {
        await fetch(`${API_BASE}/api/auth/logout`, {
          method: 'POST',
          headers: { Authorization: `Bearer ${token}` }
        })
      } catch (e) {
        // ignore logout network error
      }
    }
    if (typeof window !== 'undefined') {
      localStorage.removeItem('steg_token')
      localStorage.removeItem('steg_user')
    }
    set({ token: null, user: null })
  },

  checkAuth: async () => {
    if (typeof window === 'undefined') return
    const storedToken = localStorage.getItem('steg_token')
    if (!storedToken) {
      set({ user: null, token: null })
      return
    }

    try {
      const res = await fetch(`${API_BASE}/api/auth/me`, {
        headers: { Authorization: `Bearer ${storedToken}` }
      })
      if (res.ok) {
        const user = await res.json()
        set({ user, token: storedToken })
      } else {
        localStorage.removeItem('steg_token')
        localStorage.removeItem('steg_user')
        set({ user: null, token: null })
      }
    } catch (e) {
      // Offline or network error: fallback to cached user
      const storedUser = localStorage.getItem('steg_user')
      if (storedUser) {
        try {
          set({ user: JSON.parse(storedUser), token: storedToken })
        } catch {
          set({ user: null, token: null })
        }
      }
    }
  }
}))
