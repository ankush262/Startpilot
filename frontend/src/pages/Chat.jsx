// Chat — ChatGPT-style 1:1 with one cofounder. No group chat.
// Aarav -> research agent, Meera -> full validation, others -> RAG assistant.
// Motion: clean empty state, composer focus glow, typing dots, message
// fade-in, and a gentle streaming reveal of each reply.
import { useEffect, useMemo, useRef, useState } from 'react'
import { TEAM, memberById } from '../data/team.js'
import { demoReply } from '../data/demo.js'
import { runResearch, runFullValidation, runRagAssistant, summarizeReport } from '../services/api.js'
import { getProjectId } from '../services/storage.js'
import { getProfile, profileContext } from '../services/profile.js'
import Markdown from '../components/Markdown.jsx'

async function askBackend(member, text) {
  const profile = getProfile()
  const project_id = getProjectId()
  const idea = `${profile.name}: ${profile.pitch} Problem: ${profile.problem} Solution: ${profile.solution}`
  const market = 'India'
  if (member.backend === 'research')
    return runResearch({ project_id, startup_idea: idea, target_market: market, target_customer: profile.customer || null, geography: profile.location, keywords: [text, profile.sector, profile.customer] })
  if (member.backend === 'validation')
    return runFullValidation({ project_id, startup_idea: idea, target_market: market, target_customer: profile.customer || null, geography: profile.location, problem_statement: `${profile.problem} Question: ${text}` })
  return runRagAssistant({ project_id, query: `As ${member.name} (${member.role}), answer in structured markdown with headings, bullets and a table where useful. Question: ${text}\n\nStartup profile:\n${profileContext(profile)}` })
}

// Reveals reply text progressively for a streaming feel (instant if reduced motion).
function StreamText({ text }) {
  const [shown, setShown] = useState('')
  useEffect(() => {
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) { setShown(text); return }
    setShown('')
    let i = 0
    const step = Math.max(2, Math.round(text.length / 90))
    const id = setInterval(() => {
      i = Math.min(text.length, i + step)
      setShown(text.slice(0, i))
      if (i >= text.length) clearInterval(id)
    }, 16)
    return () => clearInterval(id)
  }, [text])
  return <p style={{ whiteSpace: 'pre-wrap' }}>{shown}</p>
}

export default function Chat() {
  const initial = useMemo(() => memberById(new URLSearchParams(location.hash.split('?')[1] || '').get('member')), [])
  const [member, setMember] = useState(initial)
  const [messages, setMessages] = useState([])
  const [text, setText] = useState('')
  const [busy, setBusy] = useState(false)
  const endRef = useRef(null)

  useEffect(() => { endRef.current?.scrollIntoView({ behavior: 'smooth', block: 'end' }) }, [messages, busy])

  const send = async (e, preset) => {
    e?.preventDefault()
    const q = (preset || text).trim()
    if (!q || busy) return
    setText('')
    setMessages((m) => [...m, { from: 'user', text: q }])
    setBusy(true)
    try {
      const report = await askBackend(member, q)
      const s = summarizeReport(report)
      setMessages((m) => [...m, { from: 'ai', member, text: s.lines.join('\n\n'), citations: s.citations }])
    } catch {
      setMessages((m) => [...m, { from: 'ai', member, text: demoReply(member, q), demo: true }])
    }
    setBusy(false)
  }

  const composer = (
    <form className="composer glass" onSubmit={send}>
      <select aria-label="Choose cofounder" value={member.id}
        onChange={(e) => setMember(memberById(e.target.value))}>
        {TEAM.map((m) => <option key={m.id} value={m.id}>{m.name}</option>)}
      </select>
      <input value={text} onChange={(e) => setText(e.target.value)}
        placeholder={`Ask ${member.name}…`} aria-label={`Message ${member.name}`} autoFocus />
      <button className="send" disabled={busy || !text.trim()} aria-label="Send">↑</button>
    </form>
  )

  if (!messages.length) {
    return (
      <div className="chat-empty">
        <div>
          <span className="avatar" aria-hidden style={{ margin: '0 auto 1.1rem', width: 58, height: 58, fontSize: '1.25rem' }}>
            {member.name[0]}
          </span>
          <h1>Where should we begin?</h1>
          <p className="muted" style={{ marginTop: '.7rem' }}>
            1:1 with {member.name} · {member.role}
          </p>
        </div>
        {composer}
        <div className="chips" style={{ justifyContent: 'center', maxWidth: 780 }}>
          {['Give full detail report of my idea', 'Who are my competitors?', 'Legal steps in India', 'Funding options for my stage', 'How do I get first 100 users?'].map((q) => (
            <button key={q} className="chip" onClick={() => send(null, q)}>{q}</button>
          ))}
          <a className="chip" href="#/app/report" style={{ textDecoration: 'none' }}>📄 Open full report page</a>
        </div>
        <p className="muted small">Cited answers from your backend agents · demo reply if offline · information, not advice</p>
      </div>
    )
  }

  return (
    <>
      <div className="thread" aria-live="polite">
        {messages.map((m, i) => m.from === 'user' ? (
          <div className="msg-user msg-in" key={i}>{m.text}</div>
        ) : (
          <div className="msg-ai msg-in" key={i}>
            <div className="who">
              <span className="avatar avatar-sm" aria-hidden>{m.member.name[0]}</span>
              <strong>{m.member.name}</strong>
              <span className="muted small">{m.member.role}{m.demo ? ' · demo' : ''}</span>
            </div>
            <Markdown text={m.text} />
            {m.citations?.length > 0 && (
              <ul className="small">
                {m.citations.map((c, j) => (
                  <li key={j}>{c.url
                    ? <a href={c.url} target="_blank" rel="noreferrer">{c.title}</a>
                    : c.title}</li>
                ))}
              </ul>
            )}
          </div>
        ))}
        {busy && (
          <div className="msg-ai msg-in" aria-label={`${member.name} is working`}>
            <div className="who">
              <span className="avatar avatar-sm" aria-hidden>{member.name[0]}</span>
              <strong>{member.name}</strong>
              <span className="typing" aria-hidden><i /><i /><i /></span>
            </div>
          </div>
        )}
        <div ref={endRef} />
      </div>
      <div className="composer-dock">{composer}</div>
    </>
  )
}
