// Reports — agent run history from the backend; labelled demo runs offline.
// Timeline list, download runs as JSON, jump back into chat with the owner.
import { useEffect, useState } from 'react'
import { getProjectAgentRuns } from '../services/api.js'
import { DEMO_REPORTS } from '../data/demo.js'
import { getProjectId, store } from '../services/storage.js'
import { listFeedback } from '../services/api.js'
import EmptyState from '../components/EmptyState.jsx'
import Loader from '../components/Loader.jsx'

// Which cofounder owns which backend agent (for the chat link).
const AGENT_MEMBER = [
  [/research/, 'aarav', 'Aarav'],
  [/validation/, 'meera', 'Meera'],
  [/planning/, 'kabir', 'Kabir'],
  [/legal/, 'ananya', 'Ananya'],
  [/marketing/, 'sana', 'Sana'],
  [/rag|assistant/, 'kabir', 'Kabir'],
]
const ownerOf = (agentId = '') =>
  AGENT_MEMBER.find(([re]) => re.test(agentId))?.slice(1) || ['vikram', 'Vikram']

export default function Reports() {
  const [runs, setRuns] = useState(undefined) // undefined = loading, null = demo fallback
  const [feedback,setFeedback]=useState(()=>store.get('feedback',[]))
  useEffect(()=>{listFeedback().then(f=>{if(f?.length)setFeedback(f)}).catch(()=>{})},[])
  useEffect(() => {
    getProjectAgentRuns(getProjectId()).then(setRuns).catch(() => setRuns(null))
  }, [])
  const shown = runs ?? DEMO_REPORTS
  const live = Array.isArray(runs)

  const download = () => {
    const blob = new Blob([JSON.stringify(shown, null, 2)], { type: 'application/json' })
    const a = document.createElement('a')
    a.href = URL.createObjectURL(blob)
    a.download = 'startpilot-agent-runs.json'
    a.click(); URL.revokeObjectURL(a.href)
  }

  return (
    <>
      <div className="toolbar" style={{ marginTop: 0 }}>
        <span className="muted">Agent runs for project <code>{getProjectId()}</code></span>
        {runs !== undefined && (
          <span className={`pill ${live ? 'pill-ok' : 'pill-demo'}`}>
            {live ? 'Live run history' : 'Demo runs — backend offline'}
          </span>
        )}
        <span style={{ flex: 1 }} />
        <a className="btn btn-sm" href="#/app/report">Full Idea Report →</a>
        <button className="btn btn-ghost btn-sm" onClick={download} disabled={!shown.length}>
          ⬇ Download runs (JSON)
        </button>
      </div>

      {runs === undefined ? (
        <div className="card" aria-label="Loading agent runs">
          <Loader label="Loading agent runs…" />
          {[62, 84, 45, 70].map((w) => (
            <div className="skeleton" key={w} style={{ height: 18, width: `${w}%`, margin: '.8rem 0' }} />
          ))}
        </div>
      ) : shown.length ? (
        <section className="card stagger">
          <ul className="timeline">
            {shown.map((r) => {
              const [memberId, memberName] = ownerOf(r.agent_id)
              return (
                <li key={r.run_id}>
                  <div style={{ display: 'flex', gap: '.6rem', flexWrap: 'wrap', alignItems: 'center' }}>
                    <strong>{r.agent_id}</strong>
                    <span className={`pill ${r.status === 'completed' ? 'pill-ok' : ''}`}>{r.status}</span>
                    {!live && <span className="pill pill-demo">Demo</span>}
                    <span style={{ flex: 1 }} />
                    <a className="btn btn-ghost btn-sm" href={`#/app/chat?member=${memberId}`}>
                      Chat with {memberName}
                    </a>
                  </div>
                  <p className="muted small" style={{ margin: '.35rem 0 0' }}>
                    Run {r.run_id}
                    {r.started_at ? ` · ${new Date(r.started_at).toLocaleString()}` : ''}
                    {r.finished_at ? ` → ${new Date(r.finished_at).toLocaleTimeString()}` : ''}
                  </p>
                  {r.result && (
                    <details style={{ marginTop: '.5rem' }}>
                      <summary className="small" style={{ cursor: 'pointer', fontWeight: 650 }}>Structured result</summary>
                      <pre className="small approval-diff" style={{ whiteSpace: 'pre-wrap', marginTop: '.6rem' }}>
                        {JSON.stringify(r.result, null, 2).slice(0, 3000)}
                      </pre>
                    </details>
                  )}
                </li>
              )
            })}
          </ul>
        </section>
      ) : (
        <EmptyState title="No agent runs yet"
          hint="Ask a cofounder in Chat or run the Full Idea Report — runs will appear here." />
      )}
      <section className="card"><h2>Teammate feedback</h2>
        {feedback.length?<ul className="mini-list">{feedback.slice(0,20).map((f,i)=><li key={f.id||i}>{f.helpful?'👍':'👎'} <strong>{f.teammate}</strong>{f.note?` — ${f.note}`:''} <span className="muted small">{f.created_at||f.at||''}</span></li>)}</ul>
        :<p className="muted small">No feedback yet — rate Aarav, Meera, Kabir, Ananya or Sana after a result or chat reply.</p>}
      </section>
    </>
  )
}
