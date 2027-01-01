// Dashboard — counter KPIs, team today, live capabilities with skeleton loading.
import { useEffect, useState } from 'react'
import { TEAM } from '../data/team.js'
import TeamCard from '../components/TeamCard.jsx'
import useCountUp from '../hooks/useCountUp.js'
import { getCapabilities } from '../services/api.js'
import { getProfile, hasOwnProfile } from '../services/profile.js'
import IdeaForm from '../components/IdeaForm.jsx'

function Kpi({ value, label }) {
  const [ref, shown] = useCountUp(value)
  return (
    <div className="card spotlight" ref={ref}>
      <p className="kpi-num grad-text grad-anim">{shown}</p>
      <p className="muted" style={{ margin: '.35rem 0 0' }}>{label}</p>
    </div>
  )
}

export default function Dashboard() {
  const [caps, setCaps] = useState(undefined) // undefined = loading, null = demo
  const [profile, setProfile] = useState(getProfile)
  const [editing, setEditing] = useState(!hasOwnProfile())
  useEffect(() => { getCapabilities().then(setCaps).catch(() => setCaps(null)) }, [])

  return (
    <>
      <div className="grid grid-3 stagger">
        <Kpi value={7} label="Team members" />
        <Kpi value={3} label="Tasks running" />
        <Kpi value={3} label="Approvals waiting" />
      </div>

      <div className="card glass" style={{ margin: '1.2rem 0', padding: '1.6rem 1.8rem' }}>
        <p className="eyebrow">{editing ? 'Enter your idea' : 'Your idea — shared with the whole team'}</p>
        <h3 style={{ margin: '.35rem 0' }}>{profile.name}</h3>
        <p className="muted" style={{ maxWidth: 720 }}>{profile.pitch}</p>
        <p className="muted small">{profile.customer} · {profile.sector} · {profile.stage} · {profile.location}</p>
        <div style={{ display: 'flex', gap: '.6rem', flexWrap: 'wrap', marginTop: '.9rem' }}>
          <a className="btn btn-sm" href="#/app/report">Get full detail report →</a>
          <button className="btn btn-ghost btn-sm" onClick={() => setEditing((v) => !v)}>
            {editing ? 'Hide form' : '✎ Edit idea details'}
          </button>
        </div>
        {editing && (
          <div className="msg-in" style={{ marginTop: '1.2rem' }}>
            <IdeaForm onSaved={(saved) => { setProfile(saved); setEditing(false) }} />
          </div>
        )}
      </div>

      <h3 style={{ margin: '2rem 0 1rem' }}>Your team today</h3>
      <div className="grid grid-3 stagger">
        {TEAM.slice(0, 3).map((m) => <TeamCard key={m.id} member={m} />)}
      </div>

      <div className="card" style={{ marginTop: '1.2rem' }}>
        <h3>Backend agent capabilities</h3>
        {caps === undefined ? (
          <div aria-label="Loading capabilities">
            <div className="skeleton" style={{ height: 16, width: '62%', margin: '.7rem 0' }} />
            <div className="skeleton" style={{ height: 16, width: '84%', margin: '.7rem 0' }} />
            <div className="skeleton" style={{ height: 16, width: '45%', margin: '.7rem 0' }} />
          </div>
        ) : caps ? (
          <pre className="small msg-in" style={{ whiteSpace: 'pre-wrap', margin: 0 }}>
            {JSON.stringify(caps, null, 2).slice(0, 1600)}
          </pre>
        ) : (
          <p className="muted">Demo mode — backend capabilities load from <code>/api/v1/agents/capabilities</code> when connected.</p>
        )}
      </div>
    </>
  )
}
