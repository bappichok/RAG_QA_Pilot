import { useEffect, useState } from 'react';
import { Database, RefreshCw, UploadCloud } from 'lucide-react';
import { fetchHealth, HealthResponse } from '../api/client';
import UploadModal from './UploadModal';

export default function IngestStatus() {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [showUpload, setShowUpload] = useState(false);

  const refresh = async () => {
    setLoading(true);
    try {
      const data = await fetchHealth();
      setHealth(data);
    } catch {
      setHealth(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { refresh(); }, []);

  const LABELS: Record<string, string> = {
    selenium_code: 'Selenium',
    playwright_code: 'Playwright',
    vwo_testcases: 'Test Cases',
    vwo_docs: 'VWO Docs',
    vwo_bugs: 'JIRA Bugs',
  };

  return (
    <>
      <div className="space-y-4">
        <div className="space-y-2">
          <div className="flex items-center justify-between">
            <h3 className="text-xs font-semibold text-gray-400 uppercase tracking-wider px-1">
              Knowledge Base
            </h3>
            <button
              onClick={refresh}
              disabled={loading}
              className="p-1 rounded hover:bg-gray-100 transition-colors"
            >
              <RefreshCw className={`w-3.5 h-3.5 text-gray-400 ${loading ? 'animate-spin' : ''}`} />
            </button>
          </div>

          {health?.collections ? (
            <div className="space-y-1">
              {Object.entries(health.collections).map(([key, count]) => (
                <div key={key} className="flex items-center justify-between px-2 py-1.5 rounded-lg bg-gray-50 hover:bg-gray-100 transition-colors">
                  <div className="flex items-center gap-2">
                    <Database className="w-3.5 h-3.5 text-gray-400" />
                    <span className="text-xs text-gray-600">{LABELS[key] || key}</span>
                  </div>
                  <span className={`text-xs font-mono ${count > 0 ? 'text-emerald-600' : 'text-gray-400'}`}>
                    {count}
                  </span>
                </div>
              ))}
              <div className="flex items-center justify-between px-2 py-1.5 rounded-lg bg-gray-100 border border-gray-200 mt-2">
                <span className="text-xs font-medium text-gray-700">Total</span>
                <span className="text-xs font-mono font-bold text-gray-900">{health.total_chunks}</span>
              </div>
            </div>
          ) : (
            <div className="text-xs text-gray-400 px-2">
              {loading ? 'Loading...' : 'Unable to connect to backend'}
            </div>
          )}
        </div>

        <button
          onClick={() => setShowUpload(true)}
          className="w-full flex items-center justify-center gap-2 px-3 py-2 bg-white border border-gray-200 hover:bg-gray-50 text-gray-700 text-sm font-medium rounded-lg transition-colors shadow-sm"
        >
          <UploadCloud className="w-4 h-4 text-emerald-500" />
          Upload Document
        </button>
      </div>

      {showUpload && (
        <UploadModal
          onClose={() => setShowUpload(false)}
          onSuccess={() => {
            setShowUpload(false);
            refresh();
          }}
        />
      )}
    </>
  );
}
