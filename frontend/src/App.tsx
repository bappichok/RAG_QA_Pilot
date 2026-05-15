import { useState, useCallback } from 'react';
import { Sparkles, PanelRightClose, PanelRightOpen } from 'lucide-react';
import ChatPane from './components/ChatPane';
import SourcePanel from './components/SourcePanel';
import SourceFilter from './components/SourceFilter';
import IngestStatus from './components/IngestStatus';
import { SourceCard } from './api/client';

export default function App() {
  const [sourceFilter, setSourceFilter] = useState<string[] | null>(null);
  const [sources, setSources] = useState<SourceCard[]>([]);
  const [showSources, setShowSources] = useState(true);
  const [scrollToSource, setScrollToSource] = useState<number | null>(null);

  const handleSourcesReceived = useCallback((newSources: SourceCard[]) => {
    setSources(newSources);
    setShowSources(true);
  }, []);

  return (
    <div className="h-screen flex flex-col bg-gray-50 font-sans text-gray-800">
      {/* Top bar */}
      <header className="h-14 border-b border-gray-200 bg-white flex items-center justify-between px-4 flex-shrink-0 z-10 shadow-sm">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded bg-emerald-500 flex items-center justify-center">
            <Sparkles className="w-4 h-4 text-white" />
          </div>
          <div>
            <h1 className="text-sm font-bold text-gray-900 leading-tight">QA Copilot</h1>
            <p className="text-xs text-emerald-600 font-medium">Chapter 09 — Capstone Project</p>
          </div>
        </div>
        <button
          onClick={() => setShowSources(!showSources)}
          className="p-2 rounded hover:bg-gray-100 transition-colors text-gray-400 hover:text-gray-600"
          title={showSources ? 'Hide sources' : 'Show sources'}
        >
          {showSources ? <PanelRightClose className="w-5 h-5" /> : <PanelRightOpen className="w-5 h-5" />}
        </button>
      </header>

      {/* Main content */}
      <div className="flex-1 flex overflow-hidden">
        {/* Left sidebar — filters + ingest status */}
        <aside className="w-56 border-r border-gray-200 bg-white flex-shrink-0 flex flex-col overflow-y-auto p-3 space-y-6">
          <SourceFilter selected={sourceFilter} onChange={setSourceFilter} />
          <div className="border-t border-gray-100 pt-4">
            <IngestStatus />
          </div>
        </aside>

        {/* Center — chat */}
        <main className="flex-1 min-w-0 bg-gray-50">
          <ChatPane
            sourceFilter={sourceFilter}
            onSourcesReceived={handleSourcesReceived}
            onScrollToSource={scrollToSource}
          />
        </main>

        {/* Right panel — source cards */}
        {showSources && (
          <aside className="w-80 border-l border-gray-200 bg-white flex-shrink-0 overflow-hidden">
            <SourcePanel sources={sources} />
          </aside>
        )}
      </div>
    </div>
  );
}
