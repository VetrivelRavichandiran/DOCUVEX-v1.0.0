import { useState, useEffect } from 'react'
import ReactMarkdown from 'react-markdown'
import {
  Copy,
  Check,
  Download,
  FileText,
  Loader2,
  Clock,
  Cpu,
} from 'lucide-react'
import { clsx } from 'clsx'
import type { JobInfo, JobResult } from '@/lib/api'
import { apiClient } from '@/lib/api'

interface Props {
  job: JobInfo
}

export function MarkdownView({ job }: Props) {
  const [copied, setCopied] = useState(false)
  const [result, setResult] = useState<JobResult | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let cancelled = false
    apiClient
      .job(job.id)
      .then((r) => {
        if (!cancelled) {
          setResult(r)
          setLoading(false)
        }
      })
      .catch(() => {
        if (!cancelled) {
          setResult(null)
          setLoading(false)
        }
      })
    return () => {
      cancelled = true
    }
  }, [job.id])

  const md = result?.markdown ?? ''
  const meta = (result?.job?.metadata ?? job.metadata) as Record<string, unknown>

  // Typed metadata accessors
  const metaPages = typeof meta.pages === 'number' ? meta.pages : undefined
  const metaTables = typeof meta.tables === 'number' ? meta.tables : undefined
  const metaSlides = typeof meta.slides === 'number' ? meta.slides : undefined
  const metaRows = typeof meta.rows === 'number' ? meta.rows : undefined
  const metaEntries = typeof meta.entries === 'number' ? meta.entries : undefined

  async function handleCopy() {
    await navigator.clipboard.writeText(md)
    setCopied(true)
    setTimeout(() => setCopied(false), 1500)
  }

  function handleDownload() {
    const blob = new Blob([md], { type: 'text/markdown' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `${(job.filename || 'document').replace(/\.[^.]+$/, '')}.md`
    a.click()
    URL.revokeObjectURL(url)
  }

  if (loading) {
    return (
      <div className="flex h-full min-h-[400px] flex-col items-center justify-center">
        <Loader2 size={28} className="animate-spin text-brand-500" />
        <p className="mt-3 text-sm text-ink-500">Loading result…</p>
      </div>
    )
  }

  return (
    <div className="flex h-full min-h-[400px] flex-col">
      {/* Toolbar */}
      <div className="flex items-center justify-between border-b border-ink-200 px-5 py-3">
        <div className="flex items-center gap-3">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-emerald-50 text-emerald-600">
            <Check size={18} />
          </div>
          <div>
            <p className="text-sm font-600 text-ink-900">Conversion complete</p>
            <p className="text-xs text-ink-500">
              {job.source_format ?? 'unknown format'} · {job.converter_used ?? 'converter'}
            </p>
          </div>
        </div>
        <div className="flex items-center gap-2">
          <button onClick={handleCopy} className="btn-ghost px-3 py-1.5 text-xs">
            {copied ? <Check size={16} /> : <Copy size={16} />}
            {copied ? 'Copied' : 'Copy'}
          </button>
          <button onClick={handleDownload} className="btn-ghost px-3 py-1.5 text-xs">
            <Download size={16} />
            Download
          </button>
        </div>
      </div>

      {/* Metadata bar */}
      {(metaPages || metaTables || metaSlides || metaRows || metaEntries) && (
        <div className="flex flex-wrap gap-2 border-b border-ink-100 px-5 py-2.5">
          {metaPages && (
            <span className="badge-info flex items-center gap-1">
              <FileText size={12} /> {metaPages} pages
            </span>
          )}
          {metaTables && (
            <span className="badge-info flex items-center gap-1">
              <Cpu size={12} /> {metaTables} tables
            </span>
          )}
          {metaSlides && (
            <span className="badge-info flex items-center gap-1">
              <FileText size={12} /> {metaSlides} slides
            </span>
          )}
          {metaRows && (
            <span className="badge-info flex items-center gap-1">
              <Clock size={12} /> {metaRows} rows
            </span>
          )}
          {metaEntries && (
            <span className="badge-info flex items-center gap-1">
              <FileText size={12} /> {metaEntries} entries
            </span>
          )}
        </div>
      )}

      {/* Markdown content */}
      <div className="flex-1 overflow-y-auto p-6">
        <div className="markdown-body prose prose-ink max-w-none">
          <ReactMarkdown>{md}</ReactMarkdown>
        </div>
      </div>
    </div>
  )
}
