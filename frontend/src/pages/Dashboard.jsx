// Dashboard — clean hierarchy (dashboard-kit principles, Warm Editorial):
//   title row + primary actions
//   KPI row: 4 equal cards (readiness / approvals / agent runs / library)
//   readiness trend ~75% | team activity + next action ~25%
//   score ring + founder tasks (equal halves)
//   competitor / funding / legal watch trio
//   chat with one cofounder, recent + activity, approvals banner
// Every widget ends in a next-action link. Idea entry, Full Idea Report,
// backend pill and demo/guest session kept; demo data stays labelled.
import { useEffect, useState } from 'react'
import { DEMO_APPROVALS, DEMO_DOCS, DEMO_REPORTS } from '../data/demo.js'
import KpiRow from '../components/dashboard/KpiRow.jsx'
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
      <section className="dash-head">
        <div className="dash-head-text">
          <p className="eyebrow">{greeting}, {name}
            {session?.type === 'demo' ? ' (demo)' : session?.type === 'guest' ? ' (guest)' : ''}
            {' '}— here is where your startup stands.</p>
          <h2 className="dash-title">{profile.name}</h2>
          <p className="muted dash-pitch">{profile.pitch}</p>
          <div className="chips dash-chips">
            {[profile.sector, profile.location, profile.stage].filter(Boolean)
              .map((c) => <span className="chip" key={c}>{c}</span>)}
            {profile.isDemo && <span className="pill pill-demo">Demo idea + demo research seeded — enter yours to replace</span>}
            <span className={`pill ${backend ? 'pill-ok' : backend === false ? 'pill-demo' : ''}`}>
              {backend === null ? 'Checking backend…' : backend ? 'Backend connected' : 'Demo mode — backend offline'}
            </span>
          </div>
        </div>
        <div className="dash-head-actions">
          <a className="btn btn-sm" href="#/app/report">Full Idea Report →</a>
          <button className="btn btn-ghost btn-sm" onClick={() => setEditing((v) => !v)} aria-expanded={editing}>
            {editing ? 'Hide idea form' : hasOwnProfile() ? '✎ Edit idea' : '✎ Enter your idea'}
          </button>
          <a className="btn btn-ghost btn-sm" href="#/app/team">Meet your team</a>
        </div>
      </section>
      {editing && (
        <div className="card glass msg-in dash-idea-form">
          <IdeaForm onSaved={(saved) => { setProfile(saved); setEditing(false) }} />
        </div>
      )}

      <KpiRow
        score={score ?? 72} scoreDemo={profile.isDemo || score == null}
        pending={pending.length}
        runs={shownRuns.length} runsDemo={runs == null} runsLoading={runs === undefined}
        docs={shownDocs.length} docsDemo={docs == null} docsLoading={docs === undefined}
      />

      <div className="bento dash-bento stagger">
        <ReadinessTrend />
        <TeamActivity runs={shownRuns.length} reports={shownDocs.length} approvals={pending.length} />

        <ReadinessScore score={score} isDemo={profile.isDemo || score == null} />
        <FounderTasks />

        <WatchWidgets profileName={profile.name} />

        <article className="card glass span-12 dash-card">
          <ChatWithCofounder />
        </article>

        <RecentActivity runs={shownRuns} docs={shownDocs} pending={pending.length} />

        <article className="card span-12 approvals-banner dash-card">
          <div className="dash-approvals">
            <span className="avatar dash-approvals-icon" aria-hidden>🛡</span>
            <div className="dash-approvals-text">
              <h3>{pending.length} actions are waiting for your approval</h3>
              <p className="muted small">Your team drafted them; nothing has been sent or filed. Review, edit or reject in one place.</p>
            </div>
            <a className="btn" href="#/app/approvals">Review approvals →</a>
          </div>
        </article>
      </div>
    </>
  )
}
