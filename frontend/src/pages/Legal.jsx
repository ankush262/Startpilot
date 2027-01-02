// Legal.jsx — Ananya · Legal & Trademark workspace. Profile auto-filled,
// live backend run, bento checklist. Information only — not legal advice,
// no filings made; every filing needs founder approval on official portals.
// Demo CampusKart checklist shows first (labelled); live run replaces it.
import { useEffect, useRef, useState } from 'react'
import LegalResults from '../components/legal/LegalResults.jsx'
import Feedback from '../components/Feedback.jsx'
import Provenance from '../components/Provenance.jsx'
import StatusPill from '../components/StatusPill.jsx'
import Toast from '../components/Toast.jsx'
import { memberById } from '../data/team.js'
import { getProfile, getDemoResearch } from '../services/profile.js'
import { runLegal } from '../services/api.js'
import { getProjectId } from '../services/storage.js'
import { normalizeLegal, demoLegal, saveLastLegal, getLastLegal, legalToMarkdown } from '../services/legal.js'

const ananya = memberById('ananya')
const FOCUS = [['full', 'Full legal checklist'], ['entity', 'Entity choice'],
  ['trademark', 'Trademark'], ['compliance', 'Compliance calendar'],
  ['contracts', 'Contracts'], ['privacy', 'Privacy (DPDP)']]
const STEPS = ['Reading your startup profile',
  'Comparing entities + official-portal registration steps',
  'Trademark classes, compliance, contracts and DPDP checklist']

export default function Legal() {
  const [profile] = useState(getProfile)
  const [focus, setFocus] = useState('full')
  const [founders, setFounders] = useState(2)
  const [sellsFood, setSellsFood] = useState(false)
  const [result, setResult] = useState(() =>
    getLastLegal(getProfile().name) || demoLegal(getProfile(), getDemoResearch()))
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
    try {
      const report = await runLegal({
        project_id: getProjectId(), idea_name: profile.name, pitch: profile.pitch,
        problem: profile.problem, solution: profile.solution, customer: profile.customer,
        sector: profile.sector, stage: profile.stage, location: profile.location,
        revenue_model: profile.revenueModel, built_so_far: profile.built,
        team: profile.team, funding_need: profile.fundingNeed,
        focus, founders, sells_food: sellsFood,
        handles_personal_data: true, college_project: true,
      })
      const next = normalizeLegal(report, profile)
      setResult(next); saveLastLegal(next)
      say('Ananya finished — entity, trademark and compliance checklist saved. Information only, not legal advice.')
    } catch (e) {
      const demo = demoLegal(profile, getDemoResearch())
      if (demo) { setResult(demo); saveLastLegal(demo); say(`Backend offline (${e.message}) — showing labelled demo checklist.`) }
      else say(`Backend offline (${e.message}) — keeping last checklist below.`)
    } finally { setRunning(false); setStep(0) }
  }

  const download = () => {
    if (!result) return
    const a = document.createElement('a')
    a.href = URL.createObjectURL(new Blob([legalToMarkdown(result, profile)], { type: 'text/markdown' }))
    a.download = `${profile.name.replace(/\s+/g, '-')}-ananya-legal.md`; a.click(); URL.revokeObjectURL(a.href)
  }

  return (
    <div className="page research-page">
      <header className="card glass research-header">
        <div className="avatar research-avatar" aria-hidden>{ananya.name[0]}</div>
        <div style={{ flex: 1, minWidth: 220 }}>
          <p className="eyebrow" style={{ margin: 0 }}>Legal workspace</p>
          <h1 style={{ margin: '.15rem 0' }}>Legal · {ananya.name}</h1>
          <p className="muted" style={{ margin: 0 }}>
            {ananya.role} — entity choice, India registration steps on official portals,
            trademark search plan and compliance calendar for <strong>{profile.name}</strong>.
            Information only, not legal advice; nothing is filed for you.
          </p>
          <div className="research-skills">{ananya.skills.map(s => <span className="tag" key={s}>{s}</span>)}</div>
        </div>
        <div className="research-header-side">
          <StatusPill status={running ? 'Working' : ananya.status} />
          <a className="btn btn-ghost btn-sm" href="#/app/chat?member=ananya">Ask Ananya</a>
        </div>
      </header>

      <section className="card glass research-brief">
        <div className="research-brief-grid">
          <div>
            <h3 style={{ marginTop: 0 }}>Your idea, auto-filled</h3>
            <div className="research-profile-tiles">
              {[['Idea', profile.name], ['Sector', profile.sector], ['Stage', profile.stage],
                ['Location', profile.location], ['Revenue', profile.revenueModel], ['Team', profile.team]
              ].map(([k, v]) => <div className="stat-tile" key={k}><span>{k}</span><b>{v}</b></div>)}
            </div>
            <p className="muted small">Edit the idea on Dashboard. Filings always need your approval on the official portal — Ananya only prepares the checklist.</p>
          </div>
          <div className="research-form">
            <label className="field"><span>Focus</span>
              <select className="input" value={focus} onChange={e => setFocus(e.target.value)}>
                {FOCUS.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
              </select></label>
            <label className="field"><span>Founders</span>
              <input className="input" type="number" min="1" max="20" value={founders}
                onChange={e => setFounders(Math.max(1, Math.min(20, Number(e.target.value) || 1)))} /></label>
            <label className="legal-toggle">
              <input type="checkbox" checked={sellsFood} onChange={e => setSellsFood(e.target.checked)} />
              <span>We sell food (adds FSSAI steps)</span>
            </label>
            <button className="btn" onClick={run} disabled={running}>
              {running ? 'Ananya is checking…' : 'Build legal checklist with Ananya'}
            </button>
            {running && <ol className="research-steps">
              {STEPS.map((s, i) => <li key={s} className={i < step ? 'done' : i === step ? 'active' : ''}>
                <span className="research-step-dot">{i < step ? '✓' : i + 1}</span>{s}</li>)}
            </ol>}
          </div>
        </div>
      </section>

      <LegalResults result={result} onDownload={download} />
      <Provenance data={result}/><Feedback teammate="Ananya"/><Toast message={toast} />
    </div>
  )
}
