export interface JobInfo {
  id: string
  status: 'queued' | 'processing' | 'completed' | 'failed' | 'cancelled'
  filename: string | null
  created_at: string
  updated_at: string
  started_at: string | null
  completed_at: string | null
  source_format: string | null
  converter_used: string | null
  metadata: Record<string, unknown>
  warnings: string[]
  error: string | null
  output_path: string | null
}

export interface JobResult {
  job: JobInfo
  markdown: string | null
  output_url: string | null
}

export interface ConversionResponse {
  markdown: string
  title: string | null
  source_format: string | null
  converter_used: string | null
  metadata: Record<string, unknown>
  warnings: string[]
  duration_ms: number
}

export interface ConverterInfo {
  name: string
  priority: number
  formats: string[]
}

export interface HealthResponse {
  status: string
  version: string
  converters: number
  uptime_seconds: number
}

export interface StatsResponse {
  total_jobs: number
  completed: number
  failed: number
  queued: number
  processing: number
}

const API_BASE = '/api'

async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      'Content-Type': 'application/json',
      ...init?.headers,
    },
  })
  if (!res.ok) {
    const text = await res.text().catch(() => '')
    throw new Error(text || `HTTP ${res.status}`)
  }
  return res.json()
}

export const apiClient = {
  health: () => api<HealthResponse>('/health'),
  stats: () => api<StatsResponse>('/stats'),
  converters: () => api<{ converters: ConverterInfo[] }>('/convert/converters'),

  convertText: (source: string) =>
    api<ConversionResponse>('/convert/text', {
      method: 'POST',
      body: JSON.stringify({ source_type: 'text', source }),
    }),

  submitUrl: (source: string) =>
    api<JobInfo>('/convert/url', {
      method: 'POST',
      body: JSON.stringify({ source_type: 'url', source }),
    }),

  submitFile: (file: File): Promise<JobInfo> => {
    const form = new FormData()
    form.append('file', file)
    return fetch(`${API_BASE}/convert/upload`, { method: 'POST', body: form }).then((r) => {
      if (!r.ok) throw new Error('Upload failed')
      return r.json()
    })
  },

  job: (id: string) => api<JobResult>(`/convert/jobs/${id}`),
  jobs: (limit = 50) => api<JobInfo[]>(`/convert/jobs?limit=${limit}`),
  cancelJob: (id: string) =>
    api<JobInfo>(`/convert/jobs/${id}/cancel`, { method: 'POST' }),
}
