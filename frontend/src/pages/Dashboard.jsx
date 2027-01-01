// Dashboard — hero greeting, KPI counters, chat-with-cofounder, bento grid:
// score ring, next actions, agent activity, approvals, library, pulse, roadmap.
// Live data where the backend answers; demo fallbacks are always labelled.
import { useEffect, useState } from 'react'
import { TEAM } from '../data/team.js'
import { DEMO_APPROVALS, DEMO_DOCS, DEMO_NEXT_ACTIONS, DEMO_PULSE, DEMO_REPORTS } from '../data/demo.js'
import ChatWithCofounder from '../components/dashboard/ChatWithCofounder.jsx'
import IdeaForm from '../components/IdeaForm.jsx'
import useCountUp from '../hooks/useCountUp.js'
import { probeBackend, getProjectAgentRuns, getProjectDocuments } from '../services/api.js'
import { getProfile, hasOwnProfile } from '../services/profile.js'
import { getSession } from '../services/auth.js'
import { store, getProjectId } from '../services/storage.js'

function Kpi({ value, label, sub }) {
  const [ref, shown] = useCountUp(value ?? 0)
  return (
    <div className="card spotlight kpi-card" ref={ref}>
      <p className="kpi-num grad-text grad-anim">{value == null ? '—' : shown}</p>
      <p style={{ margin: '.35rem 0 0', fontWeight: 650 }}>{label}</p>
      {sub && <p className="kpi-sub">{sub}</p>}
    </div>
  )
}

const ROADMAP = [
  ['Days 1–30 · Prove it', 'Interview 30 target customers, price-test one offer, shortlist competitors and check your name (trademark + domain).'],
  ['Days 31–60 · Build the wedge', 'Ship the smallest MVP for the sharpest pain, onboard 10 pilot users by hand, measure repeat use — not signups.'],
  ['Days 61–90 · Earn the next step', 'Convert pilots to paid or grant-ready traction, apply to an incubator/scheme, decide: persevere, pivot, or park.'],
]

export default function Dashboard() {
  const session = getSession()
  const [profile, setProfile] = useState(getProfile)
  const [editing, setEditing] = useState(!hasOwnProfile())
  const [backend, setBackend] = useState(null) // null = checking
  const [runs, setRuns] = useState(undefined) // undefined = loading, null = demo fallback
  const [docs, setDocs] = useState(undefined)
  const [checked, setChecked] = useState(() => store.get('nextActions', []))

  useEffect(() => {
    probeBackend().then((r) => setBackend(r.connected))
    const pid = getProjectId()
    getProjectAgentRuns(pid).then(setRuns).catch(() => setRuns(null))
    getProjectDocuments(pid)
      .then((d) => setDocs(d.map((x) => ({
        id: x.id || x.doc_id, title: x.title || x.file_name || 'Document',
        type: (x.file_name || '').split('.').pop()?.toUpperCase() || 'DOC',
        folder: x.folder_id || 'Library', updated: x.created_at || '',
      }))))
      .catch(() => setDocs(null))
  }, [])

  const score = store.get('lastScore', null)
  const decisions = store.get('approvals', {})
  const pending = DEMO_APPROVALS.filter((a) => !decisions[a.id])
  const shownRuns = runs ?? DEMO_REPORTS
  const shownDocs = docs ?? DEMO_DOCS
  const name = session?.name || 'Guest'
  const toggleAction = (item) => {
    const next = checked.includes(item) ? checked.filter((x) => x !== item) : [...checked, item]
    setChecked(next); store.set('nextActions', next)
  }

  return (
    <>
      <section className="card glass hero-strip">
        <p className="eyebrow">{session?.type === 'guest' ? 'Welcome, Guest' : `Welcome back, ${name}`}</p>
        <h2>{profile.name}</h2>
        <p className="muted" style={{ maxWidth: 720, margin: 0 }}>{profile.pitch}</p>
        <div className="chips" style={{ marginBottom: 0 }}>
          {[profile.sector, profile.stage, profile.location].filter(Boolean)
            .map((c) => <span className="chip" key={c}>{c}</span>)}
          {profile.isDemo && <span className="pill pill-demo">Demo idea — enter yours below</span>}
          <span className={`pill ${backend ? 'pill-ok' : backend === false ? 'pill-demo' : ''}`}>
            {backend === null ? 'Checking backend…' : backend ? 'Backend connected' : 'Demo mode — backend offline'}
          </span>
        </div>
        <div className="hero-actions">
          <a className="btn btn-sm" href="#/app/report">Full Idea Report →</a>
          <button className="btn btn-ghost btn-sm" onClick={() => setEditing((v) => !v)} aria-expanded={editing}>
            {editing ? 'Hide idea form' : hasOwnProfile() ? '✎ Edit idea' : '✎ Enter your idea'}
          </button>
          <a className="btn btn-ghost btn-sm" href="#/app/team">Meet your team</a>
        </div>
        {editing && (
          <div className="msg-in" style={{ marginTop: '1.2rem', position: 'relative', zIndex: 1 }}>
            <IdeaForm onSaved={(saved) => { setProfile(saved); setEditing(false) }} />
          </div>
        )}
      </section>

      <div className="kpi-row stagger">
        <Kpi value={score} label="Validation score" sub={score == null ? 'Run the Full Idea Report' : 'Last report, out of 100'} />
        <Kpi value={TEAM.filter((m) => m.status === 'Working').length} label="Cofounders working" sub={`of ${TEAM.length} on your team`} />
        <Kpi value={pending.length} label="Approvals pending" sub="Demo items, saved locally" />
        <Kpi value={shownDocs.length} label="Documents" sub={docs ? 'Live RAG library' : 'Demo library'} />
        <Kpi value={shownRuns.length} label="Agent runs" sub={runs ? 'Live run history' : 'Demo runs'} />
      </div>

      <div className="glass" style={{ padding: '1.4rem 1.5rem', marginTop: 'var(--space-2)' }}>
        <ChatWithCofounder />
      </div>

      <div className="bento stagger">
        <article className="card span-4" style={{ textAlign: 'center' }}>
          <div className="card-head"><h3>Validation score</h3></div>
          <div className="score-ring" style={{ '--p': score ?? 0 }} role="img"
            aria-label={score == null ? 'No validation score yet' : `Validation score ${score} of 100`}>
            <span><b>{score ?? '—'}</b><br /><small>{score == null ? 'no score yet' : '/ 100'}</small></span>
          </div>
          <p className="muted small">{score == null
            ? 'Run the Full Idea Report and your score lands here.'
            : 'From your last Full Idea Report run.'}</p>
          <a className="btn btn-ghost btn-sm" href="#/app/report">{score == null ? 'Get my score' : 'Re-run report'}</a>
        </article>

        <article className="card span-8">
          <div className="card-head">
            <h3>Next actions</h3><span className="pill">{checked.length}/{DEMO_NEXT_ACTIONS.length} done</span>
          </div>
          <div style={{ display: 'grid', gap: '.65rem' }}>
            {DEMO_NEXT_ACTIONS.map((item) => (
              <label className={`check-item ${checked.includes(item) ? 'done' : ''}`} key={item}>
                <input type="checkbox" checked={checked.includes(item)} onChange={() => toggleAction(item)} />
                <span>{item}</span>
              </label>
            ))}
          </div>
          <p className="muted small" style={{ marginBottom: 0 }}>Starter checklist — ticks are saved on this device.</p>
        </article>

        <article className="card span-7">
          <div className="card-head">
            <h3>Recent agent activity</h3>
            {runs === null && <span className="pill pill-demo">Demo runs</span>}
            <a className="btn btn-ghost btn-sm" href="#/app/reports">All reports</a>
          </div>
          {runs === undefined ? (
            <div aria-label="Loading agent activity">
              {[62, 84, 45].map((w) => <div className="skeleton" key={w} style={{ height: 16, width: `${w}%`, margin: '.7rem 0' }} />)}
            </div>
          ) : shownRuns.length ? (
            <ul className="mini-list">
              {shownRuns.slice(0, 5).map((r) => (
                <li key={r.run_id}>
                  <span className="tick" aria-hidden>✓</span>
                  <span style={{ flex: 1 }}><strong>{r.agent_id}</strong>
                    <span className="muted small"> · {r.started_at ? new Date(r.started_at).toLocaleString() : ''}</span></span>
                  <span className={`pill ${r.status === 'completed' ? 'pill-ok' : ''}`}>{r.status}</span>
                </li>
              ))}
            </ul>
          ) : <p className="muted">No agent runs yet — ask a cofounder above to start one.</p>}
        </article>

        <article className="card span-5">
          <div className="card-head">
            <h3>Approvals waiting</h3><span className="pill pill-demo">Demo items</span>
          </div>
          {pending.length ? (
            <ul className="mini-list">
              {pending.map((a) => (
                <li key={a.id}><span className="tick" aria-hidden>!</span>
                  <span><strong>{a.title}</strong><span className="muted small"> · {a.member} · Risk: {a.risk}</span></span></li>
              ))}
            </ul>
          ) : <p className="muted">All caught up — nothing waiting on you.</p>}
          <a className="btn btn-ghost btn-sm" href="#/app/approvals" style={{ marginTop: '.9rem' }}>Review approvals</a>
        </article>

        <article className="card span-5">
          <div className="card-head">
            <h3>Library</h3>
            {docs === null && <span className="pill pill-demo">Demo docs</span>}
            <a className="btn btn-ghost btn-sm" href="#/app/library">Open library</a>
          </div>
          {docs === undefined ? (
            <div aria-label="Loading documents">
              {[70, 52].map((w) => <div className="skeleton" key={w} style={{ height: 16, width: `${w}%`, margin: '.7rem 0' }} />)}
            </div>
          ) : shownDocs.length ? (
            <ul className="mini-list">
              {shownDocs.slice(0, 4).map((d) => (
                <li key={d.id}><span className="tick" aria-hidden>{String(d.type || 'DOC').slice(0, 1)}</span>
                  <span><strong>{d.title}</strong><span className="muted small"> · {d.folder}</span></span></li>
              ))}
            </ul>
          ) : <p className="muted">No documents yet — upload one to ground your team’s answers.</p>}
        </article>

        <article className="card span-7">
          <div className="card-head">
            <h3>Startup Pulse highlights</h3><span className="pill pill-demo">Demo headlines</span>
            <a className="btn btn-ghost btn-sm" href="#/app/pulse">Open Pulse</a>
          </div>
          <ul className="mini-list">
            {DEMO_PULSE.slice(0, 3).map((p) => (
              <li key={p.id}><span className="tick" aria-hidden>•</span>
                <span><strong>{p.title}</strong><span className="muted small"> · {p.cat} · {p.time}</span></span></li>
            ))}
          </ul>
        </article>

        <article className="card span-12">
          <div className="card-head">
            <h3>Your 30 / 60 / 90 roadmap</h3>
            <a className="btn btn-ghost btn-sm" href="#/app/chat?member=kabir">Plan it with Kabir</a>
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit,minmax(230px,1fr))', gap: '1.4rem' }}>
            {ROADMAP.map(([title, body]) => (
              <ul className="timeline" key={title}><li><strong>{title}</strong>
                <p className="muted small" style={{ margin: '.35rem 0 0' }}>{body}</p></li></ul>
            ))}
          </div>
        </article>
      </div>
    </>
  )
}
