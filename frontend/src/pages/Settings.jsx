// Settings — account/session, startup profile, project ID, backend status,
// and your local data (export/delete). Bento cards, all real local state.
import { useEffect, useState } from 'react'
import { store, getProjectId, setProjectId } from '../services/storage.js'
import { getSession, signOut } from '../services/auth.js'
import { getProfile, seedDemoData } from '../services/profile.js'
import { probeBackend } from '../services/api.js'
import Toast from '../components/Toast.jsx'

export default function Settings() {
  const [pid, setPid] = useState(getProjectId())
  const [toast, setToast] = useState('')
  const [backend, setBackend] = useState(null) // null = checking
  const session = getSession()
  const profile = getProfile()

  useEffect(() => { probeBackend().then((r) => setBackend(r.connected)) }, [])

  const exportData = () => {
    const blob = new Blob([JSON.stringify(store.exportAll(), null, 2)], { type: 'application/json' })
    const a = document.createElement('a')
    a.href = URL.createObjectURL(blob)
    a.download = 'startpilot-data.json'
    a.click(); URL.revokeObjectURL(a.href)
  }
  const wipe = () => {
    if (confirm('Delete all local StartPilot data on this device?')) {
      store.clearAll(); setToast('Local data deleted'); location.hash = '#/'
    }
  }
  const accountLine = !session ? 'Not signed in'
    : session.type === 'guest' ? 'Guest — browsing without an account'
    : session.type === 'demo' ? `${session.name} · demo account (${session.startup || 'CampusKart'})`
    : `${session.name} · ${session.email} (demo session — backend auth not connected yet)`

  return (
    <>
      <div className="bento stagger" style={{ marginTop: 0 }}>
        <section className="card span-6 doc-card">
          <h3 style={{ margin: 0 }}>Account</h3>
          <p className="muted" style={{ margin: 0 }}>{accountLine}</p>
          <div className="doc-actions">
            <button className="btn btn-ghost btn-sm"
              onClick={() => { signOut(); location.hash = '#/signin' }}>Sign out</button>
          </div>
        </section>

        <section className="card span-6 doc-card">
          <div className="card-head" style={{ marginBottom: 0 }}>
            <h3>Startup profile</h3>
            {profile.isDemo && <span className="pill pill-demo">Demo idea</span>}
          </div>
          <p style={{ margin: 0 }}><strong>{profile.name}</strong></p>
          <p className="muted small" style={{ margin: 0 }}>{profile.pitch}</p>
          <p className="muted small" style={{ margin: 0 }}>
            {profile.sector} · {profile.stage} · {profile.location}
          </p>
          <div className="doc-actions">
            <a className="btn btn-ghost btn-sm" href="#/app/dashboard">Edit on Dashboard</a>
            <a className="btn btn-sm" href="#/app/report">Full Idea Report →</a>
          </div>
        </section>

        <section className="card span-6 doc-card">
          <h3 style={{ margin: 0 }}>Project</h3>
          <label className="field" style={{ margin: 0 }}>
            <span>Project ID (used for Library, Chat runs, Reports)</span>
            <input className="input" value={pid} onChange={(e) => setPid(e.target.value)} />
          </label>
          <div className="doc-actions">
            <button className="btn btn-sm"
              onClick={() => { setProjectId(pid); setToast('Project ID saved') }}>Save</button>
          </div>
        </section>

        <section className="card span-6 doc-card">
          <div className="card-head" style={{ marginBottom: 0 }}>
            <h3>Backend</h3>
            <span className={`pill ${backend ? 'pill-ok' : backend === false ? 'pill-demo' : ''}`}>
              {backend === null ? 'Checking…' : backend ? 'Connected' : 'Offline — demo mode'}
            </span>
          </div>
          <p className="muted small" style={{ margin: 0 }}>
            {backend
              ? 'Health and agent capabilities answered. Chat, Library and Reports use live data.'
              : 'Chat, Library and Reports fall back to clearly labelled demo data until the backend answers.'}
          </p>
          <p className="muted small" style={{ margin: 0 }}>
            API keys belong in Vercel Environment Variables, never in chat or GitHub.
          </p>
          <div className="doc-actions">
            <button className="btn btn-ghost btn-sm"
              onClick={() => { setBackend(null); probeBackend().then((r) => setBackend(r.connected)) }}>
              Re-check backend
            </button>
          </div>
        </section>

        <section className="card span-12 doc-card">
          <h3 style={{ margin: 0 }}>Your data</h3>
          <p className="muted" style={{ margin: 0 }}>
            Export or delete everything StartPilot stores on this device — profile, chats,
            approvals, saved headlines and settings.
          </p>
          <div className="doc-actions">
            <button className="btn btn-ghost btn-sm" onClick={exportData}>Export JSON</button>
            <button className="btn btn-ghost btn-sm"
              onClick={() => { seedDemoData(true); setToast('Demo idea + research re-seeded'); location.hash = '#/app/dashboard' }}>
              Reset demo data</button>
            <button className="btn btn-sm" onClick={wipe}>Delete local data</button>
          </div>
        </section>
      </div>
      <Toast message={toast} />
    </>
  )
}
