// Chat — ChatGPT-style 1:1 with one cofounder. No group chat.
// Aarav -> research agent, Meera -> full validation, others -> RAG assistant;
// labelled demo reply when the backend is offline. History persists per
// member (store 'chats'); a chatDraft from elsewhere auto-sends once on mount.
import { useEffect, useMemo, useRef, useState } from 'react'
import Logo from '../components/Logo.jsx'
import { DEMO_RESEARCH } from '../data/demoResearch.js'
import { TEAM, memberById } from '../data/team.js'
import { demoReply } from '../data/demo.js'
import { runResearch, runFullValidation, runPlanning, runLegal, generateLinkedInPost, runRagAssistant, summarizeReport } from '../services/api.js'
import Feedback from '../components/Feedback.jsx'
import { store, getProjectId } from '../services/storage.js'
import { getProfile, profileContext } from '../services/profile.js'
import Markdown from '../components/Markdown.jsx'
import Loader from '../components/Loader.jsx'

async function askBackend(member, text) {
  const profile = getProfile()
  const project_id = getProjectId()
  const idea = `${profile.name}: ${profile.pitch} Problem: ${profile.problem} Solution: ${profile.solution}`
  const market = 'India'
  if (member.backend === 'research')
    return runResearch({ project_id, startup_idea: idea, target_market: market, target_customer: profile.customer || null, geography: profile.location, keywords: [text, profile.sector, profile.customer] })
  if (member.backend === 'validation')
    return runFullValidation({ project_id, startup_idea: idea, target_market: market, target_customer: profile.customer || null, geography: profile.location, problem_statement: `${profile.problem} Question: ${text}` })
  const base={project_id,idea_name:profile.name,pitch:profile.pitch,problem:profile.problem,solution:profile.solution,customer:profile.customer,sector:profile.sector,stage:profile.stage,location:profile.location,revenue_model:profile.revenueModel,built_so_far:profile.built,team:profile.team,funding_need:profile.fundingNeed}
  if(member.backend==='planning') return runPlanning({...base,focus:/sprint/i.test(text)?'sprint':/roadmap|30/i.test(text)?'roadmap':/architect|stack|database/i.test(text)?'architecture':'mvp'})
  if(member.backend==='legal') return runLegal({...base,focus:/trademark|name/i.test(text)?'trademark':/contract/i.test(text)?'contracts':/privacy|dpdp/i.test(text)?'privacy':/compliance|gst|filing/i.test(text)?'compliance':'entity'})
  if(member.backend==='marketing') return generateLinkedInPost({topic:text,goal:'awareness',tone:'founder',audience:profile.customer||'founders in India',use_profile:true,profile:{...profile,revenue_model:profile.revenueModel,funding_need:profile.fundingNeed,built:profile.built}})
  return runRagAssistant({ project_id, query: `As ${member.name} (${member.role}), answer in structured markdown with headings, bullets and a table where useful. Question: ${text}\n\nStartup profile:\n${profileContext(profile)}` })
}

function MemberPicker({ member, onPick }) {
  return (
    <div className="member-picker" role="group" aria-label="Choose cofounder">
      {TEAM.map((m) => (
        <button key={m.id} type="button" aria-pressed={member.id === m.id}
          className={`member-chip ${member.id === m.id ? 'active' : ''}`} onClick={() => onPick(m)}>
          <span className="avatar" aria-hidden>{m.name[0]}</span>{m.name}
        </button>
      ))}
    </div>
  )
}

export default function Chat() {
  const initial = useMemo(() => memberById(new URLSearchParams(location.hash.split('?')[1] || '').get('member')), [])
  const [member, setMember] = useState(initial)
  const [chats, setChats] = useState(() => store.get('chats', {}))
  const [text, setText] = useState('')
  const [busyFor, setBusyFor] = useState(null)
  const endRef = useRef(null)
  const chatsRef = useRef(chats)
  const draftSent = useRef(false)

  const messages = chats[member.id] || []
  const busy = busyFor !== null

  const saveChats = (next) => { chatsRef.current = next; setChats(next); store.set('chats', next) }
  const append = (memberId, msg) => {
    const cur = chatsRef.current
    saveChats({ ...cur, [memberId]: [...(cur[memberId] || []), msg] })
  }

  useEffect(() => { endRef.current?.scrollIntoView({ behavior: 'smooth', block: 'end' }) }, [messages, busyFor, member.id])

  const send = async (preset, forMember = member) => {
    const q = String(preset ?? text).trim()
    if (!q || busyFor) return
    setText('')
    append(forMember.id, { from: 'user', text: q, memberId: forMember.id })
    setBusyFor(forMember.id)
    try {
      const report = await askBackend(forMember, q)
      const s = summarizeReport(report)
      append(forMember.id, { from: 'ai', text: s.lines.join('\n\n'), memberId: forMember.id, citations: s.citations })
    } catch {
      append(forMember.id, { from: 'ai', text: demoReply(forMember, q), memberId: forMember.id, demo: true })
    }
    setBusyFor(null)
  }

  // chatDraft (dashboard tiles, Pulse "Discuss", Library generate): auto-ask once.
  useEffect(() => {
    if (draftSent.current) return
    const draft = store.get('chatDraft', null)
    if (!draft?.text) return
    draftSent.current = true
    store.remove('chatDraft')
    if (draft.member === initial.id) send(draft.text, initial)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  const newChat = () => {
    const next = { ...chatsRef.current }
    delete next[member.id]
    saveChats(next)
  }

  const composer = (
    <form className="composer glass" onSubmit={(e) => { e.preventDefault(); send() }}>
      <input value={text} onChange={(e) => setText(e.target.value)}
        placeholder={`Ask ${member.name}…`} aria-label={`Message ${member.name}`} autoFocus />
      <button className="send" disabled={busy || !text.trim()} aria-label="Send">↑</button>
    </form>
  )

  const rail = (
    <aside className="card" aria-label="Chat history" style={{ padding: '1rem' }}>
      <div className="card-head" style={{ marginBottom: '.4rem' }}>
        <Logo variant="mark" className="chat-rail-logo" /><h3>Chats</h3>
        <button className="btn btn-ghost btn-sm" onClick={newChat} disabled={!messages.length}>
          + New chat
        </button>
      </div>
      {TEAM.map((m) => {
        const list = chats[m.id] || []
        const last = list[list.length - 1]
        return (
          <button key={m.id} type="button" onClick={() => setMember(m)}
            className={`history-item ${member.id === m.id ? 'active' : ''}`}
            aria-current={member.id === m.id || undefined}>
            <span style={{ display: 'flex', gap: '.5rem', alignItems: 'center' }}>
              <span className="avatar avatar-sm" aria-hidden>{m.name[0]}</span>
              <strong style={{ flex: 1 }}>{m.name}</strong>
              {list.length > 0 && <span className="pill">{list.length}</span>}
            </span>
            <span className="muted small" style={{ display: 'block', marginTop: '.25rem', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
              {last ? last.text.replace(/[#*`>|-]/g, '').slice(0, 48) : m.role}
            </span>
          </button>
        )
      })}
      <p className="muted small" style={{ margin: '.7rem 0 0' }}>History is saved on this device, per cofounder.</p>
    </aside>
  )

  const suggested = [...new Set([member.quick, ...(getProfile().isDemo ? DEMO_RESEARCH.chatPrompts : []), 'Give full detail report of my idea',
    'Who are my competitors?', 'Legal steps in India', 'Funding options for my stage',
    'How do I get first 100 users?'])]

  return (
    <div className="chat-layout">
      {rail}
      <div style={{ minWidth: 0 }}>
        {!messages.length ? (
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
            <MemberPicker member={member} onPick={setMember} />
            {composer}
            <div className="chips" style={{ justifyContent: 'center', maxWidth: 780 }}>
              {suggested.map((q) => (
                <button key={q} className="chip" onClick={() => send(q)} disabled={busy}>{q}</button>
              ))}
              <a className="chip" href="#/app/report" style={{ textDecoration: 'none' }}>📄 Open full report page</a>
            </div>
            <p className="muted small">Cited answers from your backend agents · demo reply if offline · information, not advice</p>
          </div>
        ) : (
          <>
            <MemberPicker member={member} onPick={setMember} />
            <div className="thread" aria-live="polite">
              {messages.map((m, i) => m.from === 'user' ? (
                <div className="msg-user msg-in" key={i}>{m.text}</div>
              ) : (
                <div className="msg-ai msg-in" key={i}>
                  <div className="who">
                    <span className="avatar avatar-sm" aria-hidden>{memberById(m.memberId).name[0]}</span>
                    <strong>{memberById(m.memberId).name}</strong>
                    <span className="muted small">{memberById(m.memberId).role}{m.demo ? ' · demo' : ''}</span>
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
                  <Feedback teammate={memberById(m.memberId).name} context={m.text.slice(0,120)} />
                </div>
              ))}
              {busyFor === member.id && (
                <div className="msg-ai msg-in">
                  <div className="who">
                    <span className="avatar avatar-sm" aria-hidden>{member.name[0]}</span>
                    <strong>{member.name}</strong>
                  </div>
                  <Loader size="sm" label={`${member.name} is working…`} />
                </div>
              )}
              <div ref={endRef} />
            </div>
            <div className="composer-dock">{composer}</div>
          </>
        )}
      </div>
    </div>
  )
}
