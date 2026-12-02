import { useEffect, useState } from 'react'
import { Puzzle, Cpu, Check } from 'lucide-react'
import { apiClient, type ConverterInfo } from '@/lib/api'

export function ConvertersPage() {
  const [converters, setConverters] = useState<ConverterInfo[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    apiClient
      .converters()
      .then((d) => {
        setConverters(d.converters)
        setLoading(false)
      })
      .catch(() => setLoading(false))
  }, [])

  return (
    <div className="animate-fade-in">
      <div className="mb-6">
        <h1 className="text-2xl font-700 tracking-tight text-ink-900">Converters</h1>
        <p className="mt-1 text-ink-600">
          Registered converters and the formats they support.
        </p>
      </div>

      {loading ? (
        <div className="flex h-64 items-center justify-center">
          <div className="h-8 w-8 animate-spin rounded-full border-2 border-brand-200 border-t-brand-600" />
        </div>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {converters.map((c) => (
            <div key={c.name} className="card p-5">
              <div className="mb-3 flex items-center gap-2.5">
                <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-brand-50 text-brand-600">
                  <Cpu size={18} />
                </div>
                <div>
                  <p className="text-sm font-600 text-ink-900">{c.name}</p>
                  <p className="text-xs text-ink-500">priority {c.priority}</p>
                </div>
              </div>
              {c.formats.length > 0 ? (
                <div className="flex flex-wrap gap-1.5">
                  {c.formats.map((f) => (
                    <span
                      key={f}
                      className="inline-flex items-center gap-1 rounded bg-ink-100 px-2 py-0.5 text-xs font-500 text-ink-700"
                    >
                      <Check size={11} /> {f}
                    </span>
                  ))}
                </div>
              ) : (
                <p className="text-xs text-ink-500">Auto-detect by content</p>
              )}
            </div>
          ))}
        </div>
      )}

      <div className="mt-8 card p-5">
        <div className="mb-3 flex items-center gap-2">
          <Puzzle size={18} className="text-brand-600" />
          <h2 className="text-sm font-600 text-ink-900">Extend DOCUVEX</h2>
        </div>
        <p className="text-sm text-ink-600">
          DOCUVEX supports custom converters and plugins. Register your own converter by implementing the{' '}
          <code className="rounded bg-ink-100 px-1.5 py-0.5 text-xs">DocumentConverter</code> interface
          and calling <code className="rounded bg-ink-100 px-1.5 py-0.5 text-xs">engine.register()</code>.
        </p>
      </div>
    </div>
  )
}
