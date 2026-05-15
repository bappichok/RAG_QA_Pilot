/**
 * API client — fetch + EventSource wrappers for the QA Copilot backend.
 */

export interface Message {
  role: 'user' | 'assistant';
  content: string;
}

export interface SourceCard {
  id: number;
  collection: string;
  type: 'code' | 'testcase' | 'pdf' | 'jira' | 'unknown';
  score: number;
  snippet: string;
  // Code
  path?: string;
  start_line?: number;
  end_line?: number;
  symbol?: string;
  kind?: string;
  // Test case
  tc_id?: string;
  jira_id?: string;
  summary?: string;
  module?: string;
  priority?: string;
  severity?: string;
  // PDF
  doc_title?: string;
  page?: number;
  section?: string;
  // JIRA
  status?: string;
}

export interface SourcesPayload {
  sources: SourceCard[];
  collections: string[];
  rewritten_query: string;
}

export interface HealthResponse {
  status: string;
  collections: Record<string, number>;
  total_chunks: number;
  error?: string;
}

const API_BASE = import.meta.env.VITE_API_URL || '';

/**
 * Stream a chat response via SSE.
 * Calls onToken for each streamed token, onSources when source metadata arrives, onDone when complete.
 */
export function streamChat(
  query: string,
  sessionId: string,
  history: Message[],
  sourceFilter: string[] | null,
  callbacks: {
    onToken: (token: string) => void;
    onSources: (payload: SourcesPayload) => void;
    onDone: () => void;
    onError: (err: string) => void;
  },
): AbortController {
  const controller = new AbortController();

  const body = JSON.stringify({
    query,
    session_id: sessionId,
    history,
    source_filter: sourceFilter,
  });

  fetch(`${API_BASE}/api/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body,
    signal: controller.signal,
  })
    .then(async (response) => {
      if (!response.ok) {
        callbacks.onError(`HTTP ${response.status}: ${response.statusText}`);
        return;
      }

      const reader = response.body?.getReader();
      if (!reader) {
        callbacks.onError('No response body');
        return;
      }

      const decoder = new TextDecoder();
      let buffer = '';

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop() || '';

        let eventType = '';
        let eventData = '';

        for (const line of lines) {
          if (line.startsWith('event: ')) {
            eventType = line.slice(7).trim();
          } else if (line.startsWith('data: ')) {
            eventData += (eventData ? '\n' : '') + line.slice(6);
          } else if (line.trim() === '') {
            // Empty line marks end of event
            if (eventType === 'token') {
              try {
                callbacks.onToken(JSON.parse(eventData));
              } catch (e) {
                callbacks.onToken(eventData);
              }
            } else if (eventType === 'sources') {
              try {
                callbacks.onSources(JSON.parse(eventData));
              } catch (e) {
                console.warn('Failed to parse sources:', e);
              }
            } else if (eventType === 'done') {
              callbacks.onDone();
            }
            eventType = '';
            eventData = '';
          }
        }
      }

      callbacks.onDone();
    })
    .catch((err) => {
      if (err.name !== 'AbortError') {
        callbacks.onError(err.message);
      }
    });

  return controller;
}

/**
 * Fetch health status.
 */
export async function fetchHealth(): Promise<HealthResponse> {
  const res = await fetch(`${API_BASE}/api/health`);
  return res.json();
}

/**
 * Trigger ingest for a specific source.
 */
export async function triggerIngest(source: string): Promise<Record<string, unknown>> {
  const res = await fetch(`${API_BASE}/api/ingest/${source}`, { method: 'POST' });
  return res.json();
}

/**
 * Upload a document to a specific collection using raw body payload.
 */
export async function uploadDocument(file: File, collection: string): Promise<Record<string, unknown>> {
  const res = await fetch(`${API_BASE}/api/upload/${collection}?filename=${encodeURIComponent(file.name)}`, {
    method: 'POST',
    headers: { 'Content-Type': file.type || 'application/octet-stream' },
    body: file,
  });
  return res.json();
}
