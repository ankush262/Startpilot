// Planning.jsx — Kabir · Planning & Product workspace. Profile auto-filled,
// Meera verdict + Aarav findings attached, live backend run, bento plan.
// Demo CampusKart plan shows first (labelled); live run replaces it.
import { useEffect, useRef, useState } from 'react'
import PlanningResults from '../components/planning/PlanningResults.jsx'
import Feedback from '../components/Feedback.jsx'
import Provenance from '../components/Provenance.jsx'
import StatusPill from '../components/StatusPill.jsx'
import Toast from '../components/Toast.jsx'
import { memberById } from '../data/team.js'
import { getProfile, getDemoResearch } from '../services/profile.js'
import { runPlanning } from '../services/api.js'
import { store, getProjectId } from '../services/storage.js'
import { getLastValidation } from '../services/validation.js'
import { normalizePlan, demoPlan, saveLastPlan, getLastPlan, planToMarkdown } from '../services/planning.js'

const kabir = memberById('kabir')
const FOCUS = [['full', 'Full plan'], ['mvp', 'MVP scope'], ['roadmap', 'Roadmap'],
  ['architecture', 'Architecture'], ['sprint', 'Sprint plan']]
const STEPS = ['Reading profile + Meera verdict + Aarav evidence',
  'Scoping MVP must / should / could / won’t', 'Roadmap, sprints and metrics']

export default function Planning() {
  const [profile] = useState(getProfile)
  const [focus, setFocus] = useState('full')
  const [result, setResult] = useState(() =>
    getLastPlan(getProfile().name) || demoPlan(getProfile(), getDemoResearch()))
  const [running, setRunning] = useState(false)
  const [step, setStep] = useState(0)
  const [toast, setToast] = useState('')
  const timers = useRef([])
  useEffect(() => () => timers.current.forEach(clearTimeout), [])
  const say = (m) => { setToast(m); timers.current.push(setTimeout(() => setToast(''), 5200)) }

  async function run() {
    if (running) return
    setRunning(true); setStep(0)
    timers.current.push(setTimeout(() => setStep(1), 2000), setTimeout(() => setStep(2), 4200))
    const validation = getLastValidation(profile.name)
    const lastResearch = store.get('lastResearch', null)
    const findings = [...(lastResearch?.findings || []).map(f => f.title || f.detail || f),
      ...(getDemoResearch()?.findings || [])].filter(Boolean).slice(0, 6)
    try {
      const report = await runPlanning({
        project_id: getProjectId(), idea_name: profile.name, pitch: profile.pitch,
        problem: profile.problem, solution: profile.solution, customer: profile.customer,
        sector: profile.sector, stage: profile.stage, location: profile.location,
        revenue_model: profile.revenueModel, built_so_far: profile.built,
        team: profile.team, funding_need: profile.fundingNeed,
        validation_decision: validation?.decision || (profile.isDemo ? 'pivot' : null),
        validation_score: validation?.score ?? (profile.isDemo ? 68 : null),
        riskiest_assumption: validation?.riskiest || null,
        research_findings: findings,
        competitor_names: (getDemoResearch()?.competitors || []).map(c => c.name),
        focus,
      })
      const next = normalizePlan(report, profile)
      setResult(next); saveLastPlan(next)
      say('Kabir finished — MVP scope, roadmap and sprint board saved for dashboard/report.')
    } catch (e) {
      const demo = demoPlan(profile, getDemoResearch())
      if (demo) { setResult(demo); saveLastPlan(demo); say(`Backend offline (${e.message}) — showing labelled demo plan.`) }
      else say(`Backend offline (${e.message}) — keeping last plan below.`)
    } finally { setRunning(false); setStep(0) }
  }

  const download = () => {
    if (!result) return
    const a = document.createElement('a')
    a.href = URL.createObjectURL(new Blob([planToMarkdown(result, profile)], { type: 'text/markdown' }))
    a.download = `${profile.name.replace(/\s+/g, '-')}-kabir-plan.md`; a.click(); URL.revokeObjectURL(a.href)
  }

  return (
    <div className="page research-page">
      <header className="card glass research-header">
        <div className="avatar research-avatar" aria-hidden>{kabir.name[0]}</div>
        <div style={{ flex: 1, minWidth: 220 }}>
          <p className="eyebrow" style={{ margin: 0 }}>Planning workspace</p>
          <h1 style={{ margin: '.15rem 0' }}>Planning · {kabir.name}</h1>
          <p className="muted" style={{ margin: 0 }}>
            {kabir.role} — MVP scope, feature priorities, 30/60/90 roadmap and
            sprint board for <strong>{profile.name}</strong>. Build the smallest paid proof first.
          </p>
          <div className="research-skills">{kabir.skills.map(s => <span className="tag" key={s}>{s}</span>)}</div>
        </div>
        <div className="research-header-side">
          <StatusPill status={running ? 'Working' : kabir.status} />
          <a className="btn btn-ghost btn-sm" href="#/app/chat?member=kabir">Ask Kabir</a>
        </div>
      </header>

      <section className="card glass research-brief">
        <div className="research-brief-grid">
          <div>
            <h3 style={{ marginTop: 0 }}>Your idea, auto-filled</h3>
            <div className="research-profile-tiles">
              {[['Idea', profile.name], ['Customer', profile.customer], ['Stage', profile.stage],
                ['Location', profile.location], ['Revenue', profile.revenueModel], ['Built', profile.built]
              ].map(([k, v]) => <div className="stat-tile" key={k}><span>{k}</span><b>{v}</b></div>)}
            </div>
            <p className="muted small">Meera’s verdict and Aarav findings attach automatically. Edit the idea on Dashboard.</p>
          </div>
          <div className="research-form">
            <label className="field"><span>Focus</span>
              <select className="input" value={focus} onChange={e => setFocus(e.target.value)}>
                {FOCUS.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
              </select></label>
            <button className="btn" onClick={run} disabled={running}>
              {running ? 'Kabir is planning…' : 'Build plan with Kabir'}
            </button>
            {running && <ol className="research-steps">
              {STEPS.map((s, i) => <li key={s} className={i < step ? 'done' : i === step ? 'active' : ''}>
                <span className="research-step-dot">{i < step ? '✓' : i + 1}</span>{s}</li>)}
            </ol>}
          </div>
        </div>
      </section>

      <PlanningResults result={result} onDownload={download} />
      <Provenance data={result}/><Feedback teammate="Kabir"/><Toast message={toast} />
    </div>
  )
}
