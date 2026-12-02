import { useEffect, useState } from 'react'
import {
  History,
  CheckCircle2,
  XCircle,
  Loader2,
  Clock,
  Ban,
  ChevronRight,
  FileText,
  Download,
} from 'lucide-react'
import { clsx } from 'clsx'
import { apiClient, type JobInfo } from '@/lib/api'
import { MarkdownView } from './MarkdownView'

const STATUS_META: Record<
  JobInfo['status'],
  { icon: React.ReactNode; label: string; cls: string }
> = {
  queued: { icon: <Clock size={14} />, label: 'Queued', cls: 'badge-warn' },
  processing: { icon: <Loader2 size={14} className="animate-spin" />, label: 'Processing', cls: 'badge-info' },
  completed: { icon: <CheckCircle2 size={14} />, label: 'Completed', cls: 'badge-success' },
  failed: { icon: <XCircle size={14} />, label: 'Failed', cls: 'badge-error' },
  cancelled: { icon: <Ban size={14} />, label: 'Cancelled', cls: 'badge-warn' },
}

export function HistoryPage() {
  const [jobs, setJobs] = useState<JobInfo[]>([])
  const [selected, setSelected] = useState<JobInfo | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    apiClient
      .jobs(100)
      .then((j) => {
        setJobs(j)
        setLoading(false)
      })
      .catch(() => setLoading(false))
  }, [])

  return (
    <div className="animate-fade-in">
      <div className="mb-6">
        <h1 className="text-2xl font-700 tracking-tight text-ink-900">Conversion History</h1>
        <p className="mt-1 text-ink-600">Recent conversion jobs and their results.</p>
      </div>

      <div className="grid gap-6 lg:grid-cols-5">
        {/* Job list */}
        <div className="card overflow-hidden lg:col-span-2">
          {loading ? (
            <div className="flex h-64 items-center justify-center">
              <Loader2 size={24} className="animate-spin text-brand-500" />
            </div>
          ) : jobs.length === 0 ? (
            <div className="flex h-64 flex-col items-center justify-center text-center">
              <History size={32} className="text-ink-300" />
              <p className="mt-3 font-600 text-ink-700">No conversions yet</p>
              <p className="text-sm text-ink-500">Converted documents will appear here</p>
            </div>
          ) : (
            <ul className="divide-y divide-ink-100">
              {jobs.map((j) => {
                const s = STATUS_META[j.status]
                const active = selected?.id === j.id
                return (
                  <li key={j.id}>
                    <button
                      onClick={() => setSelected(j)}
                      className={clsx(
                        'flex w-full items-center gap-3 px-4 py-3.5 text-left transition-colors',
                        active ? 'bg-brand-50' : 'hover:bg-ink-50'
                      )}
                    >
                      <div
                        className={clsx(
                          'flex h-9 w-9 shrink-0 items-center justify-center rounded-lg',
                          j.status === 'completed'
                            ? 'bg-emerald-50 text-emerald-600'
                            : j.status === 'failed'
                            ? 'bg-rose-50 text-rose-600'
                            : 'bg-ink-100 text-ink-500'
                        )}
                      >
                        <FileText size={18} />
                      </div>
                      <div className="min-w-0 flex-1">
                        <p className="truncate text-sm font-600 text-ink-900">
                          {j.filename || j.source_format || 'Conversion'}
                        </p>
                        <p className="text-xs text-ink-500">
                          {new Date(j.created_at).toLocaleString()}
                        </p>
                      </div>
                      <span className={clsx(s.cls, 'shrink-0')}>{s.label}</span>
                      <ChevronRight size={16} className="shrink-0 text-ink-400" />
                    </button>
                  </li>
                )
              })}
            </ul>
          )}
        </div>

        {/* Detail */}
        <div className="lg:col-span-3">
          {selected ? (
            <MarkdownView job={selected} />
          ) : (
            <div className="card flex h-full min-h-[400px] flex-col items-center justify-center text-center">
              <ChevronRight size={32} className="text-ink-300" />
              <p className="mt-3 font-600 text-ink-700">Select a job to view results</p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
