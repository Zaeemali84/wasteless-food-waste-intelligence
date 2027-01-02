import React, { useState } from 'react'
import { Send, ExternalLink, AlertTriangle, ShieldAlert, Database } from 'lucide-react'
import { postAssistant } from '../api/client'
import { Badge } from '../components/Badge'

const SUGGESTED_QUESTIONS = [
  'How should leftovers be stored safely?',
  'What is the total food waste and model MAE in the dataset?',
  'Which waste category produces the highest total waste?',
  'What practical portion-planning strategies reduce cafeteria waste?',
]

function renderInline(text) {
  const parts = String(text).split(/(\*\*[^*]+\*\*|`[^`]+`|\*[^*]+\*)/g)
  return parts.map((part, i) => {
    if (part.startsWith('**') && part.endsWith('**')) {
      return <strong key={i}>{part.slice(2, -2)}</strong>
    }
    if (part.startsWith('`') && part.endsWith('`')) {
      return (
        <code
          key={i}
          style={{
            background: 'rgba(15, 23, 42, 0.08)',
            padding: '1px 5px',
            borderRadius: 4,
            fontSize: '0.84em',
          }}
        >
          {part.slice(1, -1)}
        </code>
      )
    }
    if (part.startsWith('*') && part.endsWith('*') && part.length > 2) {
      return <em key={i}>{part.slice(1, -1)}</em>
    }
    return <React.Fragment key={i}>{part}</React.Fragment>
  })
}

function MarkdownMessage({ text }) {
  const lines = String(text || '').split('\n')
  const blocks = []
  let listItems = []
  let listType = null

  const flushList = () => {
    if (!listItems.length) return
    const Tag = listType === 'ol' ? 'ol' : 'ul'
    blocks.push(
      <Tag key={`list-${blocks.length}`} style={{ margin: '6px 0', paddingLeft: 20 }}>
        {listItems.map((item, idx) => (
          <li key={idx} style={{ marginBottom: 3 }}>
            {renderInline(item)}
          </li>
        ))}
      </Tag>
    )
    listItems = []
    listType = null
  }

  lines.forEach((rawLine, idx) => {
    const line = rawLine.trim()
    if (!line) {
      flushList()
      return
    }
    if (/^#{1,4}\s+/.test(line)) {
      flushList()
      blocks.push(
        <div
          key={`h-${idx}`}
          style={{ fontWeight: 700, fontSize: '0.96rem', margin: '10px 0 4px' }}
        >
          {renderInline(line.replace(/^#{1,4}\s+/, ''))}
        </div>
      )
      return
    }
    if (/^[-*]\s+/.test(line)) {
      if (listType !== 'ul') flushList()
      listType = 'ul'
      listItems.push(line.replace(/^[-*]\s+/, ''))
      return
    }
    if (/^\d+\.\s+/.test(line)) {
      if (listType !== 'ol') flushList()
      listType = 'ol'
      listItems.push(line.replace(/^\d+\.\s+/, ''))
      return
    }
    flushList()
    blocks.push(
      <p key={`p-${idx}`} style={{ margin: '5px 0' }}>
        {renderInline(line)}
      </p>
    )
  })
  flushList()
  return <div>{blocks}</div>
}

export default function AiAssistant() {
  const [question, setQuestion] = useState('')
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)

  const sendQuestion = async (text) => {
    const q = (text || question).trim()
    if (!q || loading) return

    setMessages((prev) => [...prev, { role: 'user', text: q }])
    setQuestion('')
    setLoading(true)

    try {
      const res = await postAssistant(q)
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          text: res.answer,
          sources: res.sources || [],
          usedAnalyticsTool: res.used_analytics_tool,
          insufficientEvidence: res.insufficient_evidence,
          disclaimer: res.disclaimer,
        },
      ])
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          error: true,
          text: `Error reaching assistant endpoint: ${err.message}`,
          sources: [],
        },
      ])
    } finally {
      setLoading(false)
    }
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    sendQuestion(question)
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>AI Knowledge Assistant (RAG)</h1>
          <p>
            Grounded in LangChain + prebuilt FAISS over USDA, FDA, EPA, FAO guides and the
            WasteLess data dictionary. Exact dataset numbers come from deterministic analytics
            functions, never LLM guesses.
          </p>
        </div>
        <Badge type="recommendation">Grounded RAG</Badge>
      </div>

      <div className="notice-banner" style={{ background: '#fffbeb', borderColor: '#fde68a', color: '#92400e' }}>
        <ShieldAlert size={18} style={{ flexShrink: 0, marginTop: 2 }} />
        <span>
          <strong>Disclaimer:</strong> This assistant provides supporting educational knowledge
          only — it is <strong>not food-safety certification</strong>. Always follow local health
          authority regulations.
        </span>
      </div>

      <div className="card" style={{ marginBottom: 16 }}>
        <div style={{ fontSize: '0.82rem', fontWeight: 600, color: 'var(--text-muted)', marginBottom: 8 }}>
          Suggested questions:
        </div>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
          {SUGGESTED_QUESTIONS.map((sq) => (
            <button
              key={sq}
              type="button"
              className="btn btn-secondary btn-sm"
              onClick={() => sendQuestion(sq)}
              disabled={loading}
            >
              {sq}
            </button>
          ))}
        </div>
      </div>

      <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
        <div style={{ minHeight: 280, maxHeight: 500, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: 12 }}>
          {messages.length === 0 && (
            <div className="state-box" style={{ borderStyle: 'dashed' }}>
              <p style={{ margin: 0, color: 'var(--text-muted)' }}>
                Ask a question about food safety, cold storage, portion planning, waste reduction,
                or exact dataset statistics.
              </p>
            </div>
          )}

          {messages.map((msg, idx) => (
            <div
              key={idx}
              style={{
                alignSelf: msg.role === 'user' ? 'flex-end' : 'flex-start',
                maxWidth: msg.role === 'user' ? '78%' : '92%',
                background: msg.role === 'user' ? 'var(--primary)' : msg.error ? '#fef2f2' : 'var(--surface-muted)',
                color: msg.role === 'user' ? '#fff' : msg.error ? '#991b1b' : 'var(--text)',
                border: msg.role === 'user' ? 'none' : '1px solid var(--border)',
                borderRadius: 12,
                padding: '12px 15px',
                fontSize: '0.89rem',
                whiteSpace: 'pre-wrap',
              }}
            >
              {msg.role === 'assistant' && !msg.error && (
                <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap', marginBottom: 8 }}>
                  {msg.usedAnalyticsTool && (
                    <Badge type="measured">
                      <Database size={11} style={{ marginRight: 4 }} /> Analytics Verified
                    </Badge>
                  )}
                  {msg.insufficientEvidence && (
                    <Badge type="warning">
                      <AlertTriangle size={11} style={{ marginRight: 4 }} /> Insufficient Evidence
                    </Badge>
                  )}
                  {!msg.insufficientEvidence && <Badge type="recommendation">RAG Answer</Badge>}
                </div>
              )}

              <div>
                {msg.role === 'assistant' && !msg.error ? (
                  <MarkdownMessage text={msg.text} />
                ) : (
                  msg.text
                )}
              </div>

              {msg.sources && msg.sources.length > 0 && (
                <div
                  style={{
                    marginTop: 12,
                    paddingTop: 10,
                    borderTop: '1px solid var(--border)',
                    fontSize: '0.79rem',
                  }}
                >
                  <strong style={{ display: 'block', marginBottom: 6 }}>Sources Cited:</strong>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
                    {msg.sources.map((src, sIdx) => (
                      <div key={sIdx} style={{ background: '#fff', padding: '7px 10px', borderRadius: 8, border: '1px solid var(--border)' }}>
                        <div style={{ fontWeight: 600, display: 'flex', alignItems: 'center', gap: 6 }}>
                          <span>{src.title}</span>
                          {src.url && src.url.startsWith('http') && (
                            <a href={src.url} target="_blank" rel="noreferrer" style={{ color: 'var(--primary)' }}>
                              <ExternalLink size={12} />
                            </a>
                          )}
                        </div>
                        <div style={{ color: 'var(--text-muted)', marginTop: 2 }}>{src.snippet}</div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {msg.disclaimer && (
                <div style={{ marginTop: 8, fontSize: '0.73rem', color: 'var(--text-muted)' }}>
                  {msg.disclaimer}
                </div>
              )}
            </div>
          ))}

          {loading && (
            <div style={{ fontSize: '0.84rem', color: 'var(--text-muted)', fontStyle: 'italic' }}>
              Retrieving evidence and generating grounded response...
            </div>
          )}
        </div>

        <form onSubmit={handleSubmit} style={{ display: 'flex', gap: 8 }}>
          <input
            type="text"
            className="search-input"
            style={{ paddingLeft: 12, maxWidth: 'none', flex: 1 }}
            placeholder="Ask about food storage, safety, waste reduction, or dataset stats..."
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            disabled={loading}
          />
          <button type="submit" className="btn btn-primary" disabled={loading || question.trim().length < 2}>
            <Send size={15} /> Send
          </button>
        </form>
      </div>
    </div>
  )
}
