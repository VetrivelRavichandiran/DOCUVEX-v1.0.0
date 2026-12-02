import { Shield, Zap } from 'lucide-react'

export function Footer() {
  return (
    <footer className="mt-12 border-t border-ink-200 bg-gradient-to-b from-white to-ink-50">
      <div className="mx-auto max-w-6xl px-4 py-8 sm:px-6">
        <div className="grid gap-6 sm:grid-cols-3">
          <div>
            <p className="text-base font-700 text-ink-900">DOCUVEX</p>
            <p className="mt-1 text-xs text-ink-500">Professional Document Intelligence</p>
            <p className="mt-3 text-xs text-ink-400">
              Convert documents to clean, structure-preserving Markdown for LLMs and text analysis pipelines.
            </p>
          </div>
          <div>
            <p className="text-xs font-600 uppercase tracking-wider text-ink-400">Capabilities</p>
            <ul className="mt-3 space-y-1.5 text-xs text-ink-600">
              <li className="flex items-center gap-2"><Zap size={12} className="text-brand-500" /> PDF, DOCX, PPTX, XLSX</li>
              <li className="flex items-center gap-2"><Zap size={12} className="text-brand-500" /> Images & HTML</li>
              <li className="flex items-center gap-2"><Zap size={12} className="text-brand-500" /> CSV, JSON, XML</li>
            </ul>
          </div>
          <div>
            <p className="text-xs font-600 uppercase tracking-wider text-ink-400">Enterprise Ready</p>
            <ul className="mt-3 space-y-1.5 text-xs text-ink-600">
              <li className="flex items-center gap-2"><Shield size={12} className="text-emerald-500" /> Private host blocking</li>
              <li className="flex items-center gap-2"><Shield size={12} className="text-emerald-500" /> Async job queue</li>
              <li className="flex items-center gap-2"><Shield size={12} className="text-emerald-500" /> REST API + SDK</li>
            </ul>
          </div>
        </div>
        <div className="mt-6 flex flex-col items-center justify-between gap-3 border-t border-ink-100 pt-4 sm:flex-row">
          <p className="text-xs text-ink-400">
            © 2026 DOCUVEX Team. MIT Licensed.
          </p>
          <p className="text-xs text-ink-400">
            Built for LLM pipelines and text analysis
          </p>
        </div>
      </div>
    </footer>
  )
}
