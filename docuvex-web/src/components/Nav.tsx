import { useState } from 'react'
import { clsx } from 'clsx'
import {
  FileUp,
  Globe,
  Type,
  History,
  Settings,
  ChevronRight,
  Zap,
  FileText,
} from 'lucide-react'

type Tab = 'upload' | 'url' | 'text' | 'history' | 'converters'

interface NavProps {
  active: Tab
  onTab: (t: Tab) => void
  stats: { queued: number; processing: number }
}

export function Nav({ active, onTab, stats }: NavProps) {
  const items: { id: Tab; label: string; icon: React.ReactNode; badge?: number }[] = [
    { id: 'upload', label: 'Convert', icon: <Zap size={18} /> },
    { id: 'history', label: 'History', icon: <History size={18} />, badge: stats.queued + stats.processing },
    { id: 'converters', label: 'Converters', icon: <Settings size={18} /> },
  ]

  return (
    <nav className="sticky top-0 z-40 surface border-b border-ink-200">
      <div className="mx-auto max-w-6xl px-4 sm:px-6">
        <div className="flex h-16 items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-brand-500 to-brand-700 text-white shadow-md">
              <FileText size={20} strokeWidth={2.2} />
            </div>
            <div>
              <div className="flex items-baseline gap-2">
                <span className="text-xl font-800 tracking-tight text-ink-900">DOCUVEX</span>
                <span className="rounded-md bg-brand-50 px-2 py-0.5 text-[10px] font-600 uppercase tracking-wider text-brand-700">
                  Pro
                </span>
              </div>
              <p className="text-[10px] font-500 text-ink-400 -mt-0.5">Professional Document Intelligence</p>
            </div>
          </div>

          <div className="flex items-center gap-1">
            {items.map((item) => (
              <button
                key={item.id}
                onClick={() => onTab(item.id)}
                className={clsx(
                  'group flex items-center gap-2 rounded-lg px-3.5 py-2 text-sm font-500 transition-colors',
                  active === item.id
                    ? 'bg-brand-50 text-brand-700'
                    : 'text-ink-600 hover:bg-ink-100 hover:text-ink-900'
                )}
              >
                {item.icon}
                {item.label}
                {item.badge ? (
                  <span className="ml-0.5 flex h-5 min-w-5 items-center justify-center rounded-full bg-brand-600 px-1.5 text-[11px] font-600 text-white">
                    {item.badge}
                  </span>
                ) : null}
              </button>
            ))}
          </div>
        </div>
      </div>
    </nav>
  )
}
