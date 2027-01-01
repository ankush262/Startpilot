// ResearchBrief — idea profile summary (auto-filled from the shared
// profile) + the research brief form Aarav runs: focus, geography,
// depth, optional competitors. Progress steps show while a run is live.
import { useState } from 'react'
import IdeaForm from '../IdeaForm.jsx'
import Loader from '../Loader.jsx'

export const FOCUS_OPTIONS = [
  ['full', 'Full research'], ['market', 'Market'], ['competitors', 'Competitors'],
  ['customer', 'Customer'], ['trends', 'Trends'],
]
export const DEPTH_OPTIONS = [
  ['quick', 'Quick — headline signals'], ['standard', 'Standard — balanced'],
  ['deep', 'Deep — evidence first'],
]
export const RESEARCH_STEPS = ['Searching sources', 'Mapping competitors', 'Synthesising findings']

export default function ResearchBrief({ profile, running, step, onRun, onProfileSaved }) {
  const [focus, setFocus] = useState('full')
  const [geography, setGeography] = useState(profile.location || profile.geography || 'Pune, India')
  const [depth, setDepth] = useState('standard')
  const [competitorsText, setCompetitorsText] = useState('')
  const [editing, setEditing] = useState(false)

  const submit = (e) => {
    e.preventDefault()
    if (running) return
    onRun({
      focus, depth,
      geography: geography.trim() || profile.location || 'India',
      competitors: competitorsText.split(/[,\n]/).map((s) => s.trim()).filter(Boolean),
    })
  }

  return (
    <section className="card glass research-brief">
      <div className="research-brief-grid">
        <div>
          <div className="card-head">
            <h3>{profile.name}</h3>
            {profile.isDemo
              ? <span className="pill pill-demo">Demo idea — seeded CampusKart</span>
              : <span className="pill pill-ok">Your saved idea</span>}
          </div>
          <p style={{ margin: '0 0 .8rem' }}>{profile.pitch}</p>
          <div className="research-profile-tiles">
            <div className="stat-tile"><b>{profile.customer}</b><span>Target customer</span></div>
            <div className="stat-tile"><b>{profile.sector}</b><span>Sector</span></div>
            <div className="stat-tile"><b>{profile.stage}</b><span>Stage</span></div>
            <div className="stat-tile"><b>{profile.location}</b><span>Location</span></div>
          </div>
          <p className="small" style={{ margin: '.9rem 0 0' }}>
            <strong>Problem:</strong> {profile.problem}
          </p>
          <p className="small" style={{ margin: '.45rem 0 0' }}>
            <strong>Solution:</strong> {profile.solution}
          </p>
          <p className="muted small" style={{ margin: '.45rem 0 0' }}>
            Auto-filled from your idea profile — Aarav researches this, no re-typing.
          </p>
          <button type="button" className="btn btn-ghost btn-sm" style={{ marginTop: '.8rem' }}
            onClick={() => setEditing((v) => !v)} aria-expanded={editing}>
            {editing ? 'Hide idea entry' : '✎ Edit my idea'}
          </button>
        </div>

        <form onSubmit={submit} className="research-form" aria-label="Research brief">
          <label className="field"><span>Research focus</span>
            <select className="input" value={focus} onChange={(e) => setFocus(e.target.value)}>
              {FOCUS_OPTIONS.map(([v, label]) => <option key={v} value={v}>{label}</option>)}
            </select>
          </label>
          <label className="field"><span>Geography</span>
            <input className="input" value={geography} onChange={(e) => setGeography(e.target.value)}
              placeholder="e.g. Pune, India" />
          </label>
          <label className="field"><span>Depth</span>
            <select className="input" value={depth} onChange={(e) => setDepth(e.target.value)}>
              {DEPTH_OPTIONS.map(([v, label]) => <option key={v} value={v}>{label}</option>)}
            </select>
          </label>
          <label className="field"><span>Competitors to check (optional, comma-separated)</span>
            <input className="input" value={competitorsText}
              onChange={(e) => setCompetitorsText(e.target.value)}
              placeholder="Leave blank and Aarav finds them" />
          </label>
          <button className="btn" type="submit" disabled={running}>
            {running ? `Aarav is researching… ${RESEARCH_STEPS[step] || ''}` : 'Run research'}
          </button>
          {running && (
            <>
            <Loader size="sm" label={`Aarav is researching — ${RESEARCH_STEPS[step] || ''}…`} />
            <ol className="research-steps" aria-live="polite" aria-label="Research progress">
              {RESEARCH_STEPS.map((label, i) => (
                <li key={label} className={i < step ? 'done' : i === step ? 'active' : ''}>
                  <span className="research-step-dot" aria-hidden>{i < step ? '✓' : i + 1}</span>
                  {label}{i === step ? '…' : ''}
                </li>
              ))}
            </ol>
            </>
          )}
        </form>
      </div>

      {editing && (
        <div className="msg-in" style={{ marginTop: '1.2rem' }}>
          <h3>Enter your idea</h3>
          <p className="muted small">Enter once — every cofounder, chat and report uses this profile automatically.</p>
          <IdeaForm onSaved={(saved) => { setEditing(false); onProfileSaved?.(saved) }} />
        </div>
      )}
    </section>
  )
}
