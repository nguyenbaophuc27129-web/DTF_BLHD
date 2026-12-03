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
  /** Mã truy vết 2 chiều (VD "K7R-4XZ") — học sinh lưu để hỏi tiến độ vẫn ẩn danh */
  tracking_code: string | null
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
  target_class?: string | null
  sla_due_at?: string | null
  sla_escalated?: boolean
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

export interface AnalysisResult {
  level: string
  confidence: number
  violence_type: string
  risk_factors: string[]
  sentiment_score: number
  recommendation: string
  key_phrases: string[]
  outcome?: { escalated: boolean; dispatched_to: string[] }
}

export interface DecodedEvidence {
  v?: number
  messages?: string[]
  images?: string[]
  audios?: string[]
  contact?: string
  description?: string
  submitted_at?: string
  pre_triage?: { level: number | null; confidence: number; keywords: string[] }
}

export interface ReportStats {
  total: number
  by_level: Record<string, number>
  by_status: Record<string, number>
  escalated_count: number
  /** SLA quá hạn chưa xong (đã tự escalate bởi Time-Lock Escrow) */
  sla_overdue?: number
  sla_escalated?: number
  trend: { date: string; count: number }[]
}

export interface VerifyResponse {
  exists: boolean
  submitted_at?: string
  level?: number | null
  school_name?: string | null
  message: string
}

export interface TrackResponse {
  exists: boolean
  code?: string
  status?: string
  /** Nhãn TRUNG TÍNH (không chữ "bạo lực") — khớp STATUS_NEUTRAL backend */
  status_label?: string
  level?: number | null
  evidence_count?: number
  submitted_at?: string
  sla_due_at?: string | null
  sla_overdue?: boolean
  sla_escalated?: boolean
  message: string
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

  // ===== PUBLIC VERIFY (zero-knowledge existence proof — không cần token) =====

  async verifyByHash(sha256Hex: string): Promise<VerifyResponse> {
    return this.request<VerifyResponse>(`/api/v1/verify/${sha256Hex.trim().toLowerCase()}`)
  }

  // ===== TRACKING CODE (mã truy vết 2 chiều — học sinh hỏi tiến độ vẫn ẩn danh) =====

  async trackByCode(code: string): Promise<TrackResponse> {
    return this.request<TrackResponse>(
      `/api/v1/track/${encodeURIComponent(code.trim().toUpperCase())}`
    )
  }

  async addEvidenceByCode(
    code: string,
    imageSha256: string,
    stegoImage: string
  ): Promise<{ ok: boolean; evidence_count: number }> {
    return this.request(`/api/v1/track/${encodeURIComponent(code.trim().toUpperCase())}/evidence`, {
      method: 'POST',
      body: JSON.stringify({ image_sha256: imageSha256, stego_image: stegoImage }),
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

  async getReportStats(token: string): Promise<ReportStats> {
    return this.authedRequest<ReportStats>('/api/v1/reports/stats', token)
  }

  async getReport(token: string, reportId: string): Promise<ReportDetailResponse> {
    return this.authedRequest<ReportDetailResponse>(
      `/api/v1/reports/${reportId}`,
      token
    )
  }

  async analyzeReportServer(
    token: string,
    reportId: string,
    evidence: { messages: string[]; description?: string | null }
  ): Promise<AnalysisResult> {
    return this.authedRequest<AnalysisResult>(
      `/api/v1/reports/${reportId}/analyze`,
      token,
      { method: 'POST', body: JSON.stringify(evidence) }
    )
  }

  async updateReportStatus(token: string, reportId: string, status: string) {
    return this.authedRequest(`/api/v1/reports/${reportId}/status`, token, {
      method: 'PATCH',
      body: JSON.stringify({ status }),
    })
  }

  async submitFeedback(
    token: string,
    reportId: string,
    body: {
      is_correct: boolean
      suggested_level?: number | null
      comment?: string | null
      sample_text?: string | null
      contribute_text?: boolean
    }
  ) {
    return this.authedRequest(`/api/v1/reports/${reportId}/feedback`, token, {
      method: 'POST',
      body: JSON.stringify(body),
    })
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
