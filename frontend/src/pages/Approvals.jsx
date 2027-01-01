// Approvals — human approval gate. Demo items; decisions + undo stored
// locally. Nothing publishes, files or sends without your approval.
import { useState } from 'react'
import { DEMO_APPROVALS } from '../data/demo.js'
import { store } from '../services/storage.js'
import EmptyState from '../components/EmptyState.jsx'
import Toast from '../components/Toast.jsx'

export default function Approvals() {
  const [done, setDone] = useState(() => store.get('approvals', {}))
  const [last, setLast] = useState(null) // {id, value} for undo
  const [toast, setToast] = useState('')

  const save = (next) => { setDone(next); store.set('approvals', next) }
  const decide = (a, value) => {
    save({ ...done, [a.id]: value })
    setLast({ id: a.id, value })
    setToast(`${value === 'approved' ? 'Approved' : 'Rejected'}: ${a.title}`)
  }
  const undo = () => {
    if (!last) return
    const next = { ...done }
    delete next[last.id]
    save(next); setLast(null); setToast('Decision undone')
  }

  const pending = DEMO_APPROVALS.filter((a) => !done[a.id])
  const decided = DEMO_APPROVALS.filter((a) => done[a.id])
  const counts = [
    [pending.length, 'Pending'],
    [decided.filter((a) => done[a.id] === 'approved').length, 'Approved'],
    [decided.filter((a) => done[a.id] === 'rejected').length, 'Rejected'],
  ]

  return (
    <>
      <p className="muted" style={{ marginTop: 0 }}>
        Nothing publishes, files or sends without your approval.{' '}
        <span className="pill pill-demo">Demo items</span>
      </p>

      <div className="stat-strip stagger">
        {counts.map(([num, label]) => (
          <div className="card stat-tile" key={label}><b>{num}</b><span>{label}</span></div>
        ))}
        {last && (
          <div className="card stat-tile" style={{ display: 'grid', placeItems: 'center' }}>
            <button className="btn btn-ghost btn-sm" onClick={undo}>↩ Undo last decision</button>
          </div>
        )}
      </div>

      {pending.length ? (
        <div className="bento stagger">
          {pending.map((a) => (
            <article className="card span-6 doc-card" key={a.id}>
              <div style={{ display: 'flex', gap: '.5rem', flexWrap: 'wrap', alignItems: 'center' }}>
                <span className="avatar avatar-sm" aria-hidden>{a.member[0]}</span>
                <strong>{a.member}</strong>
                <span className="tag">Risk: {a.risk}</span>
                <span className="pill pill-demo">Demo</span>
              </div>
              <h3 style={{ margin: 0 }}>{a.title}</h3>
              <p className="muted" style={{ margin: 0 }}>{a.detail}</p>
              <details>
                <summary className="small" style={{ cursor: 'pointer', fontWeight: 650 }}>What changes if you approve</summary>
                <div className="approval-diff" style={{ marginTop: '.6rem' }}>
                  <div className="del">− Waiting: {a.title} is drafted but not acted on.</div>
                  <div className="add">+ Approved: {a.member} proceeds — {a.detail}</div>
                  <div className="muted small" style={{ marginTop: '.4rem' }}>
                    Rejecting sends it back with no external action taken.
                  </div>
                </div>
              </details>
              <div className="doc-actions">
                <button className="btn btn-sm" onClick={() => decide(a, 'approved')}>Approve</button>
                <button className="btn btn-ghost btn-sm" onClick={() => decide(a, 'rejected')}>Reject</button>
              </div>
            </article>
          ))}
        </div>
      ) : (
        <div style={{ marginTop: 'var(--space-2)' }}>
          <EmptyState title="All caught up" hint="No approvals waiting. Decisions are saved on this device — undo above if you change your mind." />
        </div>
      )}

      {decided.length > 0 && (
        <section className="card" style={{ marginTop: 'var(--space-2)' }}>
          <div className="card-head"><h3>Decided</h3><span className="pill">{decided.length}</span></div>
          <ul className="mini-list">
            {decided.map((a) => (
              <li key={a.id}>
                <span className="tick" aria-hidden>{done[a.id] === 'approved' ? '✓' : '✕'}</span>
                <span style={{ flex: 1 }}><strong>{a.title}</strong>
                  <span className="muted small"> · {a.member}</span></span>
                <span className={`pill ${done[a.id] === 'approved' ? 'pill-ok' : ''}`}>{done[a.id]}</span>
              </li>
            ))}
          </ul>
        </section>
      )}
      <Toast message={toast} />
    </>
  )
}
