import { useState, useRef, useEffect, useCallback } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { Send, Loader2, Bot, User, Sparkles, Trash2 } from 'lucide-react';
import { streamChat, Message, SourcesPayload, SourceCard } from '../api/client';

interface ChatPaneProps {
  sourceFilter: string[] | null;
  onSourcesReceived: (sources: SourceCard[]) => void;
  onScrollToSource: number | null;
}

interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
  sources?: SourceCard[];
  isStreaming?: boolean;
}

export default function ChatPane({ sourceFilter, onSourcesReceived }: ChatPaneProps) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);
  const abortRef = useRef<AbortController | null>(null);
  const sessionId = useRef(`session-${Date.now()}`);

  const scrollToBottom = useCallback(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [messages, scrollToBottom]);

  const handleSubmit = useCallback(async () => {
    const query = input.trim();
    if (!query || isLoading) return;

    setInput('');
    setIsLoading(true);

    // Add user message
    const userMsg: ChatMessage = { role: 'user', content: query };
    setMessages(prev => [...prev, userMsg]);

    // Add empty assistant message (will be streamed into)
    const assistantMsg: ChatMessage = { role: 'assistant', content: '', isStreaming: true };
    setMessages(prev => [...prev, assistantMsg]);

    // Build history for API
    const history: Message[] = messages.map(m => ({ role: m.role, content: m.content }));
    history.push({ role: 'user', content: query });

    abortRef.current = streamChat(
      query,
      sessionId.current,
      history,
      sourceFilter,
      {
        onToken: (token) => {
          setMessages(prev => {
            const updated = [...prev];
            const last = updated[updated.length - 1];
            if (last.role === 'assistant') {
              last.content += token;
            }
            return [...updated];
          });
        },
        onSources: (payload: SourcesPayload) => {
          onSourcesReceived(payload.sources);
          setMessages(prev => {
            const updated = [...prev];
            const last = updated[updated.length - 1];
            if (last.role === 'assistant') {
              last.sources = payload.sources;
            }
            return [...updated];
          });
        },
        onDone: () => {
          setMessages(prev => {
            const updated = [...prev];
            const last = updated[updated.length - 1];
            if (last.role === 'assistant') {
              last.isStreaming = false;
            }
            return [...updated];
          });
          setIsLoading(false);
        },
        onError: (err) => {
          setMessages(prev => {
            const updated = [...prev];
            const last = updated[updated.length - 1];
            if (last.role === 'assistant') {
              last.content = `⚠️ Error: ${err}`;
              last.isStreaming = false;
            }
            return [...updated];
          });
          setIsLoading(false);
        },
      },
    );
  }, [input, isLoading, messages, sourceFilter, onSourcesReceived]);

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  const handleClearChat = () => {
    if (abortRef.current) {
      abortRef.current.abort();
    }
    setMessages([]);
    onSourcesReceived([]);
    setIsLoading(false);
  };

  // Render citation [n] as clickable chips
  const renderContent = (content: string, sources?: SourceCard[]) => {
    // Replace [n] with citation markers
    const parts = content.split(/(\[\d+\])/g);
    return parts.map((part, i) => {
      const match = part.match(/^\[(\d+)\]$/);
      if (match && sources) {
        const num = parseInt(match[1]);
        const source = sources.find(s => s.id === num);
        if (source) {
          const chipClass = {
            code: 'citation-chip-code',
            testcase: 'citation-chip-testcase',
            pdf: 'citation-chip-pdf',
            jira: 'citation-chip-jira',
            unknown: 'citation-chip-code',
          }[source.type];
          return (
            <button
              key={i}
              className={`citation-chip ${chipClass}`}
              onClick={() => onSourcesReceived(sources)}
              title={source.snippet?.slice(0, 100)}
            >
              {num}
            </button>
          );
        }
      }
      // Render markdown for non-citation parts
      if (part.trim()) {
        return (
          <span key={i} className="markdown-body inline">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>{part}</ReactMarkdown>
          </span>
        );
      }
      return null;
    });
  };

  return (
    <div className="flex flex-col h-full">
      {/* Messages area */}
      <div className="flex-1 overflow-y-auto px-4 py-6 space-y-6">
        {messages.length === 0 && (
          <div className="flex flex-col items-center justify-center h-full text-center space-y-6 animate-fade-in">
            <div className="w-20 h-20 rounded-2xl bg-gradient-to-br from-accent-blue to-accent-violet flex items-center justify-center shadow-lg shadow-accent-blue/20">
              <Sparkles className="w-10 h-10 text-white" />
            </div>
            <div>
              <h2 className="text-2xl font-bold text-gray-900 mb-2">QA Copilot</h2>
              <p className="text-gray-500 max-w-md">
                Ask me about test cases, Selenium/Playwright code, VWO documentation, or JIRA bugs.
                I'll find the answer with citations.
              </p>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 max-w-lg w-full">
              {[
                'List all P0 Blocker test cases for Admin',
                'How does Playwright handle login fixtures?',
                'What does the PRD say about auth flow?',
                'Show open bugs related to login',
              ].map((q) => (
                <button
                  key={q}
                  onClick={() => { setInput(q); }}
                  className="glass-card-hover px-4 py-3 text-left text-sm text-gray-600 hover:text-gray-900"
                >
                  {q}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((msg, i) => (
          <div key={i} className={`flex gap-3 animate-fade-in ${msg.role === 'user' ? 'justify-end' : ''}`}>
            {msg.role === 'assistant' && (
              <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-accent-blue to-accent-violet flex items-center justify-center flex-shrink-0 mt-1">
                <Bot className="w-4 h-4 text-white" />
              </div>
            )}
            <div className={`max-w-[80%] ${
              msg.role === 'user'
                ? 'bg-blue-50 border border-blue-100 rounded-2xl rounded-br-md px-4 py-3'
                : 'glass-card px-4 py-3 text-gray-800'
            }`}>
              {msg.role === 'user' ? (
                <p className="text-gray-800 font-medium">{msg.content}</p>
              ) : (
                <div className={`markdown-body ${msg.isStreaming ? 'streaming-cursor' : ''}`}>
                  {msg.sources && msg.sources.length > 0
                    ? renderContent(msg.content, msg.sources)
                    : <ReactMarkdown remarkPlugins={[remarkGfm]}>{msg.content}</ReactMarkdown>
                  }
                </div>
              )}
            </div>
            {msg.role === 'user' && (
              <div className="w-8 h-8 rounded bg-gray-100 flex items-center justify-center flex-shrink-0 mt-1">
                <User className="w-4 h-4 text-gray-500" />
              </div>
            )}
          </div>
        ))}
        <div ref={messagesEndRef} />
      </div>

      {/* Input area */}
      <div className="border-t border-gray-200 p-4">
        <div className="glass-card flex items-end gap-2 p-2">
          <button
            onClick={handleClearChat}
            disabled={messages.length === 0}
            className="w-10 h-10 rounded hover:bg-rose-50 text-gray-400 hover:text-rose-500 disabled:opacity-30 flex items-center justify-center transition-colors"
            title="Clear Chat"
          >
            <Trash2 className="w-5 h-5" />
          </button>
          <textarea
            ref={inputRef}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Ask about test cases, code, docs, or bugs..."
            className="flex-1 bg-transparent border-none outline-none resize-none text-gray-800 placeholder-gray-400 px-2 py-2 max-h-32 min-h-[40px] font-sans"
            rows={1}
            disabled={isLoading}
          />
          <button
            onClick={handleSubmit}
            disabled={isLoading || !input.trim()}
            className="w-10 h-10 rounded bg-emerald-500 hover:bg-emerald-600 disabled:bg-gray-100 disabled:text-gray-300 flex items-center justify-center transition-colors"
          >
            {isLoading ? (
              <Loader2 className="w-5 h-5 animate-spin" />
            ) : (
              <Send className="w-5 h-5 text-white" />
            )}
          </button>
        </div>
      </div>
    </div>
  );
}
