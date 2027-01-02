// Validation.jsx — Meera · Validation & Strategy workspace. Profile
// auto-filled, Aarav findings attached, live backend run, bento verdict.
// Demo CampusKart validation shows first (labelled); live run replaces it.
import { useEffect, useRef, useState } from 'react'
import Feedback from '../components/Feedback.jsx'
import Provenance from '../components/Provenance.jsx'
import ValidationResults from '../components/validation/ValidationResults.jsx'
import StatusPill from '../components/StatusPill.jsx'
import Toast from '../components/Toast.jsx'
import { memberById } from '../data/team.js'
import { getProfile, getDemoResearch } from '../services/profile.js'
import { runValidation } from '../services/api.js'
import { store, getProjectId } from '../services/storage.js'
import { normalizeValidation, demoValidation, saveLastValidation, getLastValidation, validationToMarkdown } from '../services/validation.js'

const meera = memberById('meera')
const FOCUS = [['full','Full validation'],['score','Score only'],['experiment','Experiment plan'],['interviews','Interviews'],['pricing','Pricing test']]
const STEPS = ['Reading your idea profile + Aarav evidence', 'Scoring 7 criteria honestly', 'Verdict + 2-week experiment plan']
const stageMap = (s) => /revenue/i.test(s) ? 'early_revenue' : /pilot|mvp/i.test(s) ? 'mvp' : /prototype/i.test(s) ? 'prototype' : 'idea'

export default function Validation() {
  const [profile] = useState(getProfile)
  const [focus, setFocus] = useState('full')
  const [traction,setTraction]=useState(()=>store.get('traction',{interviews:0,pilots:0,paying:0,revenue:0,waitlist:0}))
  const setTr=(k,v)=>{const n={...traction,[k]:Math.max(0,Number(v)||0)};setTraction(n);store.set('traction',n)}
  const [result, setResult] = useState(() => getLastValidation(getProfile().name) || demoValidation(getProfile(), getDemoResearch()))
  const [running, setRunning] = useState(false)
  const [step, setStep] = useState(0)
  const [toast, setToast] = useState('')
  const timers = useRef([])
  useEffect(() => () => timers.current.forEach(clearTimeout), [])
  const say = (m) => { setToast(m); timers.current.push(setTimeout(() => setToast(''), 5200)) }

  async function run() {
    if (running) return
    setRunning(true); setStep(0)
    timers.current.push(setTimeout(() => setStep(1), 2200), setTimeout(() => setStep(2), 4800))
    const lastResearch = store.get('lastResearch', null)
    const findings = [...(lastResearch?.findings || []).map((f) => f.title || f.detail || f),
      ...(getDemoResearch()?.findings || [])].filter(Boolean).slice(0, 6)
    try {
      const report = await runValidation({
        project_id: getProjectId(), startup_idea: `${profile.name}: ${profile.pitch}`,
        idea_name: profile.name, problem_statement: profile.problem, proposed_solution: profile.solution,
        target_customer: profile.customer, geography: profile.location, location: profile.location,
        sector: profile.sector, stage: stageMap(profile.stage),
        revenue_model_hypothesis: profile.revenueModel, built_so_far: profile.built,
        team: profile.team, funding_need: profile.fundingNeed,
        competitor_names: (getDemoResearch()?.competitors || []).map((c) => c.name),
        research_findings: findings, focus,
        traction:{customer_interviews_count:traction.interviews,active_pilot_users:traction.pilots,paying_customers:traction.paying,waitlist_or_loi_count:traction.waitlist,monthly_revenue_inr:traction.revenue},
      })
      const next = normalizeValidation(report, profile)
      setResult(next); saveLastValidation(next)
      say(`Meera finished — decision: ${next.decision.toUpperCase()} (${next.score}/100). Saved for dashboard/report.`)
    } catch (e) {
      const demo = demoValidation(profile, getDemoResearch())
      if (demo) { setResult(demo); saveLastValidation(demo); say(`Backend offline (${e.message}) — showing labelled demo validation.`) }
      else say(`Backend offline (${e.message}) — keeping last validation below.`)
    } finally { setRunning(false); setStep(0) }
  }

  const download = () => {
    if (!result) return
    const a = document.createElement('a')
    a.href = URL.createObjectURL(new Blob([validationToMarkdown(result, profile)], { type: 'text/markdown' }))
    a.download = `${profile.name.replace(/\s+/g, '-')}-meera-validation.md`; a.click(); URL.revokeObjectURL(a.href)
  }

  return (
    <div className="page research-page">
      <header className="card glass research-header">
        <div className="avatar research-avatar" aria-hidden>{meera.name[0]}</div>
        <div style={{ flex: 1, minWidth: 220 }}>
          <p className="eyebrow" style={{ margin: 0 }}>Validation workspace</p>
          <h1 style={{ margin: '.15rem 0' }}>Validation · {meera.name}</h1>
          <p className="muted" style={{ margin: 0 }}>
            {meera.role} — honest score, build/pivot/kill verdict and a 2-week
            experiment for <strong>{profile.name}</strong>. Payment evidence beats praise.
          </p>
          <div className="research-skills">{meera.skills.map((s) => <span className="tag" key={s}>{s}</span>)}</div>
        </div>
        <div className="research-header-side">
          <StatusPill status={running ? 'Working' : meera.status} />
          <a className="btn btn-ghost btn-sm" href="#/app/chat?member=meera">Ask Meera</a>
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
            <p className="muted small">Aarav research findings attach automatically when available. Edit the idea on Dashboard.</p>
          </div>
          <div className="research-form">
            <label className="field"><span>Focus</span>
              <select className="input" value={focus} onChange={(e) => setFocus(e.target.value)}>
                {FOCUS.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
              </select></label>
            <fieldset style={{border:'1px solid var(--border)',borderRadius:12,padding:'.7rem'}}>
              <legend className="small"><strong>Your traction (honest numbers change the verdict)</strong></legend>
              {[['interviews','Customer interviews'],['pilots','Active pilot users'],['paying','Paying customers'],['waitlist','Waitlist / LOIs'],['revenue','Monthly revenue ₹']].map(([k,l])=>(
                <label key={k} className="field"><span>{l}</span>
                <input className="input" type="number" min="0" value={traction[k]} onChange={e=>setTr(k,e.target.value)}/></label>))}
            </fieldset>
            <button className="btn" onClick={run} disabled={running}>
              {running ? 'Meera is validating…' : 'Run validation with Meera'}
            </button>
            {running && <ol className="research-steps">
              {STEPS.map((s, i) => <li key={s} className={i < step ? 'done' : i === step ? 'active' : ''}>
                <span className="research-step-dot">{i < step ? '✓' : i + 1}</span>{s}</li>)}
            </ol>}
          </div>
        </div>
      </section>

      <ValidationResults result={result} onDownload={download} />
      <Provenance data={result}/><Feedback teammate="Meera" context={result?.decision||''}/>
      <Toast message={toast} />
    </div>
  )
}
