import { useState, useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import {
  FileUp,
  Globe,
  Type,
  Upload,
  Link2,
  FileText,
  Loader2,
  CheckCircle2,
  XCircle,
  ArrowRight,
  Sparkles,
} from 'lucide-react'
import { clsx } from 'clsx'
import { apiClient, type JobInfo } from '@/lib/api'
import { MarkdownView } from './MarkdownView'

type Mode = 'upload' | 'url' | 'text'

const MAX_SIZE = 50 * 1024 * 1024

export function Converter() {
  const [mode, setMode] = useState<Mode>('upload')
  const [url, setUrl] = useState('')
  const [text, setText] = useState('')
  const [file, setFile] = useState<File | null>(null)
  const [job, setJob] = useState<JobInfo | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)

  const onDrop = useCallback((accepted: File[]) => {
    if (accepted[0]) {
      setFile(accepted[0])
      setError(null)
    }
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
      'application/vnd.openxmlformats-officedocument.presentationml.presentation': ['.pptx'],
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx'],
      'text/html': ['.html', '.htm'],
      'text/csv': ['.csv'],
      'application/json': ['.json'],
      'text/xml': ['.xml'],
      'image/*': ['.jpg', '.jpeg', '.png', '.gif', '.webp'],
      'application/zip': ['.zip'],
    },
    maxSize: MAX_SIZE,
    multiple: false,
  })

  async function handleSubmit() {
    setError(null)
    setLoading(true)
    setJob(null)
    try {
      let j: JobInfo
      if (mode === 'upload' && file) {
        j = await apiClient.submitFile(file)
      } else if (mode === 'url' && url) {
        j = await apiClient.submitUrl(url)
      } else if (mode === 'text' && text.trim()) {
        const res = await apiClient.convertText(text)
        // Text is synchronous — render directly
        setJob({
          id: 'text',
          status: 'completed',
          filename: null,
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString(),
          started_at: null,
          completed_at: null,
          source_format: res.source_format,
          converter_used: res.converter_used,
          metadata: res.metadata,
          warnings: res.warnings,
          error: null,
          output_path: null,
        } as JobInfo)
        ;(window as any).__textResult = res
        setLoading(false)
        return
      } else {
        setError('Please provide content to convert')
        setLoading(false)
        return
      }
      setJob(j)
      pollJob(j.id)
    } catch (e: any) {
      setError(e.message || 'Conversion failed')
    } finally {
      if (mode !== 'text') setLoading(false)
    }
  }

  async function pollJob(id: string) {
    const poll = async () => {
      try {
        const r = await apiClient.job(id)
        setJob(r.job)
        if (r.job.status === 'completed' || r.job.status === 'failed' || r.job.status === 'cancelled') {
          setLoading(false)
          return
        }
        setTimeout(poll, 800)
      } catch {
        setLoading(false)
      }
    }
    poll()
  }

  const modes: { id: Mode; label: string; desc: string; icon: React.ReactNode }[] = [
    { id: 'upload', label: 'Upload File', desc: 'PDF, DOCX, PPTX, XLSX, images, and more', icon: <Upload size={18} /> },
    { id: 'url', label: 'From URL', desc: 'Web pages, articles, YouTube videos', icon: <Globe size={18} /> },
    { id: 'text', label: 'Paste Text', desc: 'Convert raw text instantly', icon: <Type size={18} /> },
  ]

  return (
    <div className="animate-fade-in">
      {/* Hero */}
      <div className="mb-8 text-center">
        <h1 className="text-3xl font-700 tracking-tight text-ink-900 sm:text-4xl">
          Convert documents to clean Markdown
        </h1>
        <p className="mx-auto mt-3 max-w-2xl text-ink-600">
          Extract structure-preserving Markdown from PDFs, Word docs, slides, spreadsheets, images, and web pages — ready for LLMs and text analysis.
        </p>
      </div>

      {/* Mode tabs */}
      <div className="mb-6 flex justify-center gap-2">
        {modes.map((m) => (
          <button
            key={m.id}
            onClick={() => {
              setMode(m.id)
              setError(null)
            }}
            className={clsx(
              'flex items-center gap-2 rounded-lg px-4 py-2.5 text-sm font-500 transition-all',
              mode === m.id
                ? 'bg-brand-600 text-white shadow-sm'
                : 'bg-white text-ink-600 border border-ink-200 hover:border-ink-300'
            )}
          >
            {m.icon}
            {m.label}
          </button>
        ))}
      </div>

      <div className="grid gap-6 lg:grid-cols-5">
        {/* Input panel */}
        <div className="card p-6 lg:col-span-2">
          {mode === 'upload' && (
            <div>
              <div
                {...getRootProps()}
                className={clsx(
                  'flex min-h-64 cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed p-8 text-center transition-colors',
                  isDragActive
                    ? 'border-brand-400 bg-brand-50'
                    : 'border-ink-300 hover:border-ink-400 hover:bg-ink-50'
                )}
              >
                <input {...getInputProps()} />
                {file ? (
                  <div className="flex items-center gap-3">
                    <div className="flex h-12 w-12 items-center justify-center rounded-lg bg-brand-100 text-brand-700">
                      <FileText size={24} />
                    </div>
                    <div className="text-left">
                      <p className="font-600 text-ink-900">{file.name}</p>
                      <p className="text-sm text-ink-500">
                        {(file.size / 1024).toFixed(1)} KB
                      </p>
                    </div>
                  </div>
                ) : (
                  <>
                    <div className="mb-3 flex h-14 w-14 items-center justify-center rounded-2xl bg-brand-50 text-brand-600">
                      <FileUp size={28} />
                    </div>
                    <p className="font-600 text-ink-900">
                      {isDragActive ? 'Drop it here' : 'Drop a file or click to browse'}
                    </p>
                    <p className="mt-1.5 text-sm text-ink-500">
                      PDF, DOCX, PPTX, XLSX, images, HTML, CSV, JSON, ZIP
                    </p>
                  </>
                )}
              </div>
            </div>
          )}

          {mode === 'url' && (
            <div>
              <label className="mb-2 block text-sm font-600 text-ink-700">Document URL</label>
              <div className="relative">
                <Link2 className="absolute left-3.5 top-1/2 -translate-y-1/2 text-ink-400" size={18} />
                <input
                  type="url"
                  value={url}
                  onChange={(e) => setUrl(e.target.value)}
                  placeholder="https://example.com/article or YouTube URL"
                  className="input pl-10"
                />
              </div>
              <p className="mt-2 text-sm text-ink-500">
                Web pages, articles, Wikipedia, YouTube transcripts
              </p>
            </div>
          )}

          {mode === 'text' && (
            <div>
              <label className="mb-2 block text-sm font-600 text-ink-700">Text content</label>
              <textarea
                value={text}
                onChange={(e) => setText(e.target.value)}
                placeholder="Paste your text here..."
                rows={12}
                className="input font-mono text-sm resize-y"
              />
            </div>
          )}

          {error && (
            <div className="mt-4 flex items-start gap-2 rounded-lg bg-rose-50 p-3 text-sm text-rose-700">
              <XCircle size={18} className="mt-0.5 shrink-0" />
              <span>{error}</span>
            </div>
          )}

          <button
            onClick={handleSubmit}
            disabled={
              loading ||
              (mode === 'upload' && !file) ||
              (mode === 'url' && !url) ||
              (mode === 'text' && !text.trim())
            }
            className="btn-primary mt-5 w-full"
          >
            {loading ? (
              <>
                <Loader2 size={18} className="animate-spin" />
                Processing…
              </>
            ) : (
              <>
                <Sparkles size={18} />
                Convert to Markdown
                <ArrowRight size={18} />
              </>
            )}
          </button>
        </div>

        {/* Output panel */}
        <div className="card min-h-[400px] p-0 lg:col-span-3">
          {job && job.status === 'completed' ? (
            <MarkdownView job={job} />
          ) : job && (job.status === 'queued' || job.status === 'processing') ? (
            <div className="flex h-full min-h-[400px] flex-col items-center justify-center text-center">
              <Loader2 size={36} className="animate-spin text-brand-500" />
              <p className="mt-4 font-600 text-ink-900">
                {job.status === 'queued' ? 'Queued for conversion' : 'Converting…'}
              </p>
              <p className="mt-1 text-sm text-ink-500">
                {job.filename || job.source_format || 'Processing'}
              </p>
            </div>
          ) : job && job.status === 'failed' ? (
            <div className="flex h-full min-h-[400px] flex-col items-center justify-center text-center">
              <XCircle size={40} className="text-rose-500" />
              <p className="mt-4 font-600 text-ink-900">Conversion failed</p>
              <p className="mt-1 max-w-sm text-sm text-ink-500">{job.error}</p>
            </div>
          ) : (
            <div className="flex h-full min-h-[400px] flex-col items-center justify-center text-center">
              <div className="mb-3 flex h-16 w-16 items-center justify-center rounded-2xl bg-ink-100 text-ink-400">
                <FileText size={32} />
              </div>
              <p className="font-600 text-ink-700">Markdown output will appear here</p>
              <p className="mt-1 text-sm text-ink-500">
                Upload a file, paste a URL, or enter text to begin
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
