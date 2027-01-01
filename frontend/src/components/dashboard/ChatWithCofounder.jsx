// ChatWithCofounder — pick ONE cofounder, go straight into 1:1 chat.
// Tile click = open chat preselected; quick prompt = open + auto-ask;
// mini composer = choose member, type, send into chat.
import { useState } from 'react'
import { TEAM, memberById } from '../../data/team.js'
import { store } from '../../services/storage.js'
import StatusPill from '../StatusPill.jsx'

export function openChat(memberId, prompt = '') {
  if (prompt) store.set('chatDraft', { member: memberId, text: prompt })
  location.hash = `#/app/chat?member=${memberId}`
}

export default function ChatWithCofounder() {
  const [selected, setSelected] = useState('meera')
  const [text, setText] = useState('')
  const member = memberById(selected)

  return (
    <section aria-label="Chat with one cofounder">
      <div className="card-head" style={{ marginBottom: 0 }}>
        <h3>💬 Chat with one cofounder</h3>
        <span className="pill">1:1 only · no group chat</span>
        <a className="dash-next" href="#/app/chat">Open Chat →</a>
      </div>
      <p className="muted small">Pick one specialist — you land directly in a private chat with them, your idea profile already shared.</p>

      <div className="cofounder-grid stagger">
        {TEAM.map((m) => (
          <button key={m.id} type="button"
            className={`cofounder-tile ${selected === m.id ? 'selected' : ''}`}
            onClick={() => setSelected(m.id)}
            onDoubleClick={() => openChat(m.id)}
            aria-pressed={selected === m.id}
            title={`Select ${m.name} — double-click to open chat`}>
            <span className="avatar" aria-hidden>{m.name[0]}</span>
            <strong>{m.name}</strong>
            <span className="role">{m.role}</span>
            <StatusPill status={m.status} />
            <span className="quick" role="link" tabIndex={0}
              onClick={(e) => { e.stopPropagation(); openChat(m.id, m.quick) }}
              onKeyDown={(e) => { if (e.key === 'Enter') openChat(m.id, m.quick) }}>
              “{m.quick}” →
            </span>
          </button>
        ))}
      </div>

      <form className="mini-composer" onSubmit={(e) => { e.preventDefault(); openChat(selected, text.trim()) }}>
        <select aria-label="Choose cofounder" value={selected} onChange={(e) => setSelected(e.target.value)}>
          {TEAM.map((m) => <option key={m.id} value={m.id}>{m.name} · {m.role}</option>)}
        </select>
        <input value={text} onChange={(e) => setText(e.target.value)}
          placeholder={`Ask ${member.name} anything about your idea…`} aria-label={`Message ${member.name}`} />
        <button className="btn btn-sm" type="submit">Chat with {member.name} →</button>
      </form>
    </section>
  )
}
