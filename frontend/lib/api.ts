/**
 * STEG-SHIELD — API Client
 * Giao tiếp với backend API (zero-knowledge: client mã hóa, server không đọc).
 */

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export interface SchoolPublic {
  slug: string
  name: string
  key_version: number
  kdf_salt: string
}

export interface SubmitZKResult {
  id: string
  status: string
  level: number | null
  dispatched_to: string[]
  created_at: string
}

export interface ReportListItem {
  id: string
  level: number | null
  pre_level: number | null
  status: string
  evidence_count: number
  is_anonymous: boolean
  created_at: string
}

export interface ReportDetailResponse {
  id: string
  level: number | null
  pre_level: number | null
  status: string
  evidence_count: number
  analysis: any
  image_sha256: string
  signed_url: string
  key_version: number | null
  created_at: string
}

class APIClient {
  private baseURL: string

  constructor(baseURL: string) {
    this.baseURL = baseURL
  }

  private async request<T = any>(endpoint: string, options?: RequestInit): Promise<T> {
    const url = `${this.baseURL}${endpoint}`
    let response: Response
    try {
      response = await fetch(url, {
        ...options,
        headers: {
          'Content-Type': 'application/json',
          ...options?.headers,
        },
      })
    } catch {
      throw new Error('Không kết nối được máy chủ. Kiểm tra mạng và thử lại.')
    }

    if (!response.ok) {
      // Backend trả detail tiếng Việt trong JSON {detail}
      let message = `Lỗi HTTP ${response.status}`
      try {
        const body = await response.json()
        if (body?.detail) message = body.detail
      } catch {
        /* giữ message mặc định */
      }
      const err = new Error(message) as Error & { status?: number }
      err.status = response.status
      throw err
    }
    return response.json()
  }

  private async authedRequest<T = any>(
    endpoint: string,
    token: string,
    options?: RequestInit
  ): Promise<T> {
    return this.request<T>(endpoint, {
      ...options,
      headers: { ...(options?.headers || {}), Authorization: `Bearer ${token}` },
    })
  }

  // ===== SCHOOL / SECRET GATE =====

  async getSchoolPublic(slug: string): Promise<SchoolPublic> {
    return this.request<SchoolPublic>(`/api/v1/schools/${slug}/public`)
  }

  async verifyChallenge(slug: string, challenge: string): Promise<{ ok: boolean }> {
    return this.request(`/api/v1/schools/${slug}/verify-challenge`, {
      method: 'POST',
      body: JSON.stringify({ challenge }),
    })
  }

  // ===== REPORTS (Zero-Knowledge submit — học sinh, không cần token) =====

  async submitReportZK(payload: {
    school_slug: string
    stego_image: string
    image_sha256: string
    challenge: string
    pre_level: number | null
    evidence_count: number
    client_meta?: Record<string, unknown>
  }): Promise<SubmitZKResult> {
    return this.request<SubmitZKResult>('/api/v1/reports/submit', {
      method: 'POST',
      body: JSON.stringify(payload),
    })
  }

  async getReports(token: string): Promise<ReportListItem[]> {
    return this.authedRequest<ReportListItem[]>('/api/v1/reports', token)
  }

  async getReport(token: string, reportId: string): Promise<ReportDetailResponse> {
    return this.authedRequest<ReportDetailResponse>(
      `/api/v1/reports/${reportId}`,
      token
    )
  }

  // ===== AI =====

  async analyzeReport(evidence: any) {
    return this.request('/api/v1/ai/analyze', {
      method: 'POST',
      body: JSON.stringify(evidence),
    })
  }

  // ===== AUTH =====

  async login(email: string, password: string): Promise<{ token: any; user: any }> {
    return this.request('/api/v1/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    })
  }

  async me(token: string) {
    return this.authedRequest('/api/v1/auth/me', token)
  }

  // ===== NOTIFICATIONS =====

  async getNotifications(token: string) {
    return this.authedRequest('/api/v1/notifications', token)
  }

  async markNotificationRead(token: string, notificationId: string) {
    return this.authedRequest(
      `/api/v1/notifications/${notificationId}/read`,
      token,
      { method: 'POST' }
    )
  }
}

export const api = new APIClient(API_URL)
