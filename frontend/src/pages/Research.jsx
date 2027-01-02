// Research.jsx — Aarav · Research & Intelligence workspace: brief from
// your saved idea profile, live backend research run, bento findings.
// Demo CampusKart research shows first (labelled demo); a live run
// replaces it and is saved locally for Report/Marketing to reuse.
import { useEffect, useRef, useState } from 'react'
import ResearchBrief from '../components/research/ResearchBrief.jsx'
import ResearchResults from '../components/research/ResearchResults.jsx'
import Feedback from '../components/Feedback.jsx'
import Provenance from '../components/Provenance.jsx'
import SocialFeed from '../components/SocialFeed.jsx'
import StatusPill from '../components/StatusPill.jsx'
import Toast from '../components/Toast.jsx'
import { memberById } from '../data/team.js'
import { getProfile, getDemoResearch } from '../services/profile.js'
import { runResearch } from '../services/api.js'
import { store, getProjectId } from '../services/storage.js'
import {
  normalizeResearch, demoResearchResult, saveLastResearch,
  getLastResearch, researchToMarkdown,
} from '../services/research.js'

const aarav = memberById('aarav')

function initialResult(profile) {
  return getLastResearch(profile.name)
    || demoResearchResult(profile, getDemoResearch())
}

export default function Research() {
  const [profile, setProfile] = useState(getProfile)
  const [result, setResult] = useState(() => initialResult(getProfile()))
  const [running, setRunning] = useState(false)
  const [step, setStep] = useState(0)
  const [toast, setToast] = useState('')
  const timers = useRef([])
  const stepTimers = useRef([])

  useEffect(() => () => {
    timers.current.forEach(clearTimeout)
    stepTimers.current.forEach(clearTimeout)
  }, [])
  const say = (msg) => {
    setToast(msg)
    timers.current.push(setTimeout(() => setToast(''), 5200))
  }

  async function run(brief) {
    if (running) return
    setRunning(true); setStep(0)
    // Step progress while the backend works: sources -> competitors -> synthesis.
    stepTimers.current = [
      setTimeout(() => setStep(1), 2800),
      setTimeout(() => setStep(2), 6500),
    ]
    const payload = {
      startup_idea: `${profile.name}: ${profile.pitch}`,
      target_market: profile.sector,
      target_customer: profile.customer,
      geography: brief.geography,
      competitors: brief.competitors,
      focus: brief.focus,
      depth: brief.depth,
      problem: profile.problem,
      solution: profile.solution,
      sector: profile.sector,
      stage: profile.stage,
      revenue_model: profile.revenueModel,
      project_id: getProjectId(),
    }
    try {
      const report = await runResearch(payload)
      const next = normalizeResearch(report, profile, brief)
      setResult(next); saveLastResearch(next)
      say('Aarav finished — findings below, saved for your report and marketing topics.')
    } catch (e) {
      const demo = demoResearchResult(profile, getDemoResearch())
      if (demo) {
        setResult(demo); saveLastResearch(demo)
        say(`Backend offline (${e.message || 'research failed'}) — showing labelled demo research instead.`)
      } else {
        say(`Backend offline (${e.message || 'research failed'}) — ${result ? 'keeping your last research below.' : 'no research to show yet; try again when connected.'}`)
      }
    } finally {
      stepTimers.current.forEach(clearTimeout)
      setRunning(false); setStep(0)
    }
  }

  const onProfileSaved = () => {
    const next = getProfile()
    setProfile(next)
    store.remove('lastResearch') // new idea -> old findings no longer apply
    setResult(demoResearchResult(next, getDemoResearch()))
    say(`Idea saved — Aarav now researches ${next.name}. Run research when ready.`)
  }

  const download = () => {
    if (!result) return
    const blob = new Blob([researchToMarkdown(result, profile)], { type: 'text/markdown' })
    const a = document.createElement('a')
    a.href = URL.createObjectURL(blob)
    a.download = `${profile.name.replace(/\s+/g, '-')}-aarav-research.md`
    a.click(); URL.revokeObjectURL(a.href)
  }

  return (
    <div className="page research-page">
      <header className="card glass research-header">
        <div className="avatar research-avatar" aria-hidden>{aarav.name[0]}</div>
        <div style={{ flex: 1, minWidth: 220 }}>
          <p className="eyebrow" style={{ margin: 0 }}>Research workspace</p>
          <h1 style={{ margin: '.15rem 0' }}>Research · {aarav.name}</h1>
          <p className="muted" style={{ margin: 0 }}>
            {aarav.role} — market, competitors, customer pain and trends for{' '}
            <strong>{profile.name}</strong>, with evidence and unknowns kept honest.
          </p>
          <div className="research-skills">
            {aarav.skills.map((s) => <span className="tag" key={s}>{s}</span>)}
          </div>
        </div>
        <div className="research-header-side">
          <StatusPill status={running ? 'Working' : aarav.status} />
          <a className="btn btn-ghost btn-sm" href={`#/app/chat?member=${aarav.id}`}>
            Ask {aarav.name}
          </a>
        </div>
      </header>

      <ResearchBrief
        key={profile.name}
        profile={profile}
        running={running}
        step={step}
        onRun={run}
        onProfileSaved={onProfileSaved}
      />

      <ResearchResults result={result} onDownload={download} />
      <Provenance data={result}/><Feedback teammate="Aarav"/><SocialFeed compact />
      <Toast message={toast} />
    </div>
  )
}
