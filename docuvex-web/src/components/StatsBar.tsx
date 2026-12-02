import { useEffect, useState } from 'react'
import {
  Activity,
  CheckCircle2,
  XCircle,
  Clock,
  Loader2,
  Zap,
  Server,
} from 'lucide-react'
import { clsx } from 'clsx'
import { apiClient, type StatsResponse, type HealthResponse } from '@/lib/api'

export function StatsBar() {
  const [health, setHealth] = useState<HealthResponse | null>(null)
  const [stats, setStats] = useState<StatsResponse | null>(null)

  useEffect(() => {
    apiClient.health().then(setHealth)
    apiClient.stats().then(setStats)
    const id = setInterval(() => {
      apiClient.health().then(setHealth)
      apiClient.stats().then(setStats)
    }, 5000)
    return () => clearInterval(id)
  }, [])

  const cards = [
    {
      label: 'Status',
      value: health?.status === 'ok' ? 'Operational' : 'Unknown',
      icon: <Zap size={18} />,
      cls: health?.status === 'ok' ? 'bg-emerald-50 text-emerald-700' : 'bg-ink-100 text-ink-600',
    },
    {
      label: 'Converters',
      value: health ? String(health.converters) : '—',
      icon: <Server size={18} />,
      cls: 'bg-brand-50 text-brand-700',
    },
    {
      label: 'Completed',
      value: stats ? String(stats.completed) : '—',
      icon: <CheckCircle2 size={18} />,
      cls: 'bg-emerald-50 text-emerald-700',
    },
    {
      label: 'Failed',
      value: stats ? String(stats.failed) : '—',
      icon: <XCircle size={18} />,
      cls: 'bg-rose-50 text-rose-700',
    },
    {
      label: 'In Progress',
      value: stats ? String(stats.queued + stats.processing) : '—',
      icon: <Clock size={18} />,
      cls: 'bg-amber-50 text-amber-700',
    },
  ]

  return (
    <div className="mb-6 grid gap-3 sm:grid-cols-3 lg:grid-cols-5">
      {cards.map((c) => (
        <div key={c.label} className="card flex items-center gap-3 p-4">
          <div className={clsx('flex h-10 w-10 items-center justify-center rounded-lg', c.cls)}>
            {c.icon}
          </div>
          <div>
            <p className="text-xs font-500 text-ink-500">{c.label}</p>
            <p className="text-lg font-700 text-ink-900">{c.value}</p>
          </div>
        </div>
      ))}
    </div>
  )
}
