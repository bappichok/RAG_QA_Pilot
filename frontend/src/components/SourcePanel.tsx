import { useState } from 'react';
import { ChevronDown, ChevronUp, FileCode2, TestTube2, FileText, Bug, ExternalLink } from 'lucide-react';
import { SourceCard } from '../api/client';

interface SourcePanelProps {
  sources: SourceCard[];
}

const TYPE_CONFIG = {
  code: {
    icon: FileCode2,
    label: 'Code',
    color: 'text-violet-400',
    bg: 'bg-violet-500/10',
    border: 'border-violet-500/30',
  },
  testcase: {
    icon: TestTube2,
    label: 'Test Case',
    color: 'text-emerald-400',
    bg: 'bg-emerald-500/10',
    border: 'border-emerald-500/30',
  },
  pdf: {
    icon: FileText,
    label: 'Document',
    color: 'text-blue-400',
    bg: 'bg-blue-500/10',
    border: 'border-blue-500/30',
  },
  jira: {
    icon: Bug,
    label: 'JIRA Bug',
    color: 'text-amber-400',
    bg: 'bg-amber-500/10',
    border: 'border-amber-500/30',
  },
  unknown: {
    icon: FileText,
    label: 'Source',
    color: 'text-gray-500',
    bg: 'bg-gray-100',
    border: 'border-gray-200',
  },
};

function PriorityBadge({ priority }: { priority: string }) {
  const cls = {
    P0: 'badge-p0',
    P1: 'badge-p1',
    P2: 'badge-p2',
    P3: 'badge-p3',
  }[priority] || 'badge-p3';

  return <span className={`px-1.5 py-0.5 rounded text-xs font-medium ${cls}`}>{priority}</span>;
}

function StatusBadge({ status }: { status: string }) {
  const normalized = status.toLowerCase().replace(/\s+/g, '-');
  const cls = {
    open: 'badge-open',
    'in-progress': 'badge-in-progress',
    'in progress': 'badge-in-progress',
    resolved: 'badge-resolved',
    closed: 'badge-resolved',
  }[normalized] || 'bg-gray-200 text-gray-700';

  return <span className={`px-1.5 py-0.5 rounded text-xs font-medium ${cls}`}>{status}</span>;
}

function SourceCardItem({ source }: { source: SourceCard }) {
  const [expanded, setExpanded] = useState(false);
  const config = TYPE_CONFIG[source.type] || TYPE_CONFIG.unknown;
  const Icon = config.icon;

  return (
    <div
      id={`source-card-${source.id}`}
      className={`glass-card-hover border ${config.border} overflow-hidden animate-slide-in`}
    >
      {/* Header */}
      <button
        onClick={() => setExpanded(!expanded)}
        className="w-full flex items-center gap-3 p-3 text-left"
      >
        <div className={`w-8 h-8 rounded-lg ${config.bg} flex items-center justify-center flex-shrink-0`}>
          <Icon className={`w-4 h-4 ${config.color}`} />
        </div>
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2">
            <span className={`text-xs font-medium ${config.color}`}>[{source.id}]</span>
            <span className="text-xs text-gray-400">{config.label}</span>
            {source.priority && <PriorityBadge priority={source.priority} />}
            {source.status && <StatusBadge status={source.status} />}
          </div>
          <p className="text-sm text-gray-800 truncate mt-0.5">
            {source.type === 'code' && `${source.symbol || ''} — ${source.path || ''}`}
            {source.type === 'testcase' && `${source.tc_id} — ${source.summary || ''}`}
            {source.type === 'pdf' && `${source.doc_title || ''} — p.${source.page}`}
            {source.type === 'jira' && `${source.jira_id} — ${source.summary || ''}`}
          </p>
        </div>
        {expanded ? (
          <ChevronUp className="w-4 h-4 text-gray-400 flex-shrink-0" />
        ) : (
          <ChevronDown className="w-4 h-4 text-gray-400 flex-shrink-0" />
        )}
      </button>

      {/* Expanded body */}
      {expanded && (
        <div className="px-3 pb-3 border-t border-gray-100 pt-2 space-y-2 animate-fade-in">
          {/* Metadata chips */}
          <div className="flex flex-wrap gap-1.5 text-xs">
            {source.type === 'code' && (
              <>
                {source.kind && <span className="bg-surface-800 px-2 py-0.5 rounded">{source.kind}</span>}
                {source.start_line && (
                  <span className="bg-surface-800 px-2 py-0.5 rounded">
                    L{source.start_line}–{source.end_line}
                  </span>
                )}
              </>
            )}
            {source.type === 'testcase' && (
              <>
                {source.module && <span className="bg-surface-800 px-2 py-0.5 rounded">{source.module}</span>}
                {source.jira_id && <span className="bg-surface-800 px-2 py-0.5 rounded">{source.jira_id}</span>}
                {source.severity && <span className="bg-surface-800 px-2 py-0.5 rounded">{source.severity}</span>}
              </>
            )}
            {source.type === 'pdf' && (
              <>
                {source.section && <span className="bg-surface-800 px-2 py-0.5 rounded">{source.section}</span>}
              </>
            )}
            {source.type === 'jira' && (
              <>
                {source.jira_id && <span className="bg-surface-800 px-2 py-0.5 rounded">{source.jira_id}</span>}
              </>
            )}
            <span className="bg-gray-100 px-2 py-0.5 rounded text-gray-500">
              Score: {source.score}
            </span>
          </div>

          {/* Snippet */}
          {source.snippet && (
            <pre className="bg-gray-50 border border-gray-200 rounded-lg p-3 text-xs font-mono text-gray-600 overflow-x-auto max-h-48 whitespace-pre-wrap">
              {source.snippet}
            </pre>
          )}
        </div>
      )}
    </div>
  );
}

export default function SourcePanel({ sources }: SourcePanelProps) {
  if (sources.length === 0) {
    return (
      <div className="h-full flex items-center justify-center text-gray-400 text-sm px-4 text-center">
        <div>
          <ExternalLink className="w-8 h-8 mx-auto mb-2 opacity-30" />
          <p>Source citations will appear here when you ask a question.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="h-full overflow-y-auto p-3 space-y-2">
      <h3 className="text-xs font-semibold text-gray-400 uppercase tracking-wider px-1 mb-2">
        Sources ({sources.length})
      </h3>
      {sources.map((source) => (
        <SourceCardItem key={source.id} source={source} />
      ))}
    </div>
  );
}
