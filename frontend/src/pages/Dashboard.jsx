// Dashboard — arranged just like the prototype dashboard:
//   span7 readiness score ring + breakdown | span5 this week's founder tasks
//   span8 readiness trend chart            | span4 team activity bars
//   span4 competitor watch | span4 funding radar | span4 legal checklist
//   (newer) chat with one cofounder, full width
//   span7 recent items                     | span5 activity log
//   span12 approvals waiting banner
// Idea entry, Full Idea Report, backend pill and demo/guest session kept.
import { useEffect, useState } from 'react'
import { DEMO_APPROVALS, DEMO_DOCS, DEMO_REPORTS } from '../data/demo.js'
import ChatWithCofounder from '../components/dashboard/ChatWithCofounder.jsx'
import ReadinessScore from '../components/dashboard/ReadinessScore.jsx'
import FounderTasks from '../components/dashboard/FounderTasks.jsx'
import ReadinessTrend from '../components/dashboard/ReadinessTrend.jsx'
import TeamActivity from '../components/dashboard/TeamActivity.jsx'
import WatchWidgets from '../components/dashboard/WatchWidgets.jsx'
import RecentActivity from '../components/dashboard/RecentActivity.jsx'
import IdeaForm from '../components/IdeaForm.jsx'
import { probeBackend, getProjectAgentRuns, getProjectDocuments } from '../services/api.js'
import { getProfile, hasOwnProfile } from '../services/profile.js'
import { getSession } from '../services/auth.js'
import { store, getProjectId } from '../services/storage.js'

export default function Dashboard() {
  const session = getSession()
  const [profile, setProfile] = useState(getProfile)
  const [editing, setEditing] = useState(!hasOwnProfile())
  const [backend, setBackend] = useState(null)
  const [runs, setRuns] = useState(undefined)
  const [docs, setDocs] = useState(undefined)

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
  const hour = new Date().getHours()
  const greeting = hour < 12 ? 'Good morning' : hour < 17 ? 'Good afternoon' : 'Good evening'

  return (
    <>
      <section className="card glass hero-strip">
        <p className="eyebrow">{greeting}, {name}{session?.type === 'demo' ? ' (demo)' : session?.type === 'guest' ? ' (guest)' : ''} — here is where {profile.name} stands.</p>
        <h2>{profile.name}</h2>
        <p className="muted" style={{ maxWidth: 720, margin: 0 }}>{profile.pitch}</p>
        <div className="chips" style={{ marginBottom: 0 }}>
          {[profile.sector, profile.location, profile.stage].filter(Boolean)
            .map((c) => <span className="chip" key={c}>{c}</span>)}
          {profile.isDemo && <span className="pill pill-demo">Demo idea + demo research seeded — enter yours to replace</span>}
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

      <div className="bento stagger">
        <ReadinessScore score={score} isDemo={profile.isDemo || score == null} />
        <FounderTasks />
        <ReadinessTrend />
        <TeamActivity runs={shownRuns.length} reports={shownDocs.length} approvals={pending.length} />
        <WatchWidgets profileName={profile.name} />

        <article className="card glass span-12 dash-card">
          <ChatWithCofounder />
        </article>

        <RecentActivity runs={shownRuns} docs={shownDocs} pending={pending.length} />

        <article className="card span-12 approvals-banner dash-card">
          <div style={{ display:'flex', gap:18, alignItems:'center', flexWrap:'wrap' }}>
            <span className="avatar" style={{ width:52, height:52, fontSize:22 }} aria-hidden>🛡</span>
            <div style={{ flex:1, minWidth:230 }}>
              <h3 style={{ marginBottom:4 }}>{pending.length} actions are waiting for your approval</h3>
              <p className="muted small" style={{ margin:0 }}>Your team drafted them; nothing has been sent or filed. Review, edit or reject in one place.</p>
            </div>
            <a className="btn" href="#/app/approvals">Review approvals →</a>
          </div>
        </article>
      </div>
    </>
  )
}
