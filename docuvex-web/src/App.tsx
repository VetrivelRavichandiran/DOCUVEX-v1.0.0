import { useState } from 'react'
import { Nav } from '@/components/Nav'
import { Converter } from '@/components/Converter'
import { HistoryPage } from '@/components/HistoryPage'
import { ConvertersPage } from '@/components/ConvertersPage'
import { StatsBar } from '@/components/StatsBar'
import { Footer } from '@/components/Footer'

type Tab = 'upload' | 'url' | 'text' | 'history' | 'converters'

export default function App() {
  const [tab, setTab] = useState<Tab>('upload')

  return (
    <div className="min-h-screen bg-ink-50">
      <Nav
        active={tab}
        onTab={setTab}
        stats={{ queued: 0, processing: 0 }}
      />

      <main className="mx-auto max-w-6xl px-4 py-8 sm:px-6">
        {tab !== 'converters' && <StatsBar />}

        {tab === 'upload' || tab === 'url' || tab === 'text' ? (
          <Converter />
        ) : tab === 'history' ? (
          <HistoryPage />
        ) : (
          <ConvertersPage />
        )}
      </main>

      <Footer />
    </div>
  )
}
