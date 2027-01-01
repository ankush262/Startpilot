// IdeaReport — the full detail report on your idea, like a research report:
// verdict, market, competitors, legal, funding, finance, marketing, roadmap,
// risks, next actions. Runs backend validation + research + synthesis with
// your saved profile; labelled demo estimates fill gaps honestly.
import { useCallback, useEffect, useState } from 'react'
import Markdown from '../components/Markdown.jsx'
import IdeaForm from '../components/IdeaForm.jsx'
import Loader from '../components/Loader.jsx'
import ScoreCard from '../components/report/ScoreCard.jsx'
import MarketBars from '../components/report/MarketBars.jsx'
import RoadmapTimeline from '../components/report/RoadmapTimeline.jsx'
import { getProfile, getDemoResearch, hasOwnProfile, profileContext } from '../services/profile.js'
import { buildIdeaReport, reportToMarkdown } from '../services/report.js'
import { runFullValidation, runResearch, runRagAssistant } from '../services/api.js'
import { store, getProjectId } from '../services/storage.js'

const STEPS = ['Meera is validating…', 'Aarav is researching market & competitors…', 'Team is synthesising your report…']

// Bento layout: 12-column grid, broken rectangles side by side.
// Row 1: score 33% + verdict 67% · Row 2: problem 50 + market 50 ·
// Row 3: competitors 67 + validation 33 · Row 4: legal/funding/finance 33 each ·
// Row 5: marketing 42 + roadmap 58 · Row 6: risks 50 + next actions 50.
const SPAN = {
  verdict: 8, problem: 6, market: 6, competitors: 8, validation: 4,
  legal: 4, funding: 4, finance: 4, marketing: 5, roadmap: 7,
  risks: 6, next: 6,
}
// Warm gradient accent per report owner (left edge of each card).
const OWNER_GRADIENT = {
  Meera: ['#9E4526', '#C85A32'], Aarav: ['#B04A26', '#D98E4A'],
  Ananya: ['#8A5A2B', '#C08552'], Rohan: ['#7A5C1E', '#B98A2F'],
  Sana: ['#C85A32', '#E07A45'], Kabir: ['#A34A28', '#CE6538'],
  Vikram: ['#6E6A63', '#9A948A'],
}

export default function IdeaReport() {
  const [profile, setProfile] = useState(getProfile)
  const [report, setReport] = useState(null)
  const [step, setStep] = useState(-1)
  const [showForm, setShowForm] = useState(!hasOwnProfile())

  const generate = useCallback(async (p = profile) => {
    const project_id = getProjectId()
    const base = {
      project_id,
      startup_idea: `${p.name}: ${p.pitch} Problem: ${p.problem} Solution: ${p.solution}`,
      target_market: 'India',
      target_customer: p.customer,
      geography: p.location,
    }
    const backend = {}
    setStep(0)
    try { backend.validation = await runFullValidation({ ...base, problem_statement: p.problem }) } catch { /* labelled fallback */ }
    setStep(1)
    try { backend.research = await runResearch({ ...base, keywords: [p.name, p.sector, p.customer] }) } catch { /* labelled fallback */ }
    setStep(2)
    try {
      backend.synthesis = await runRagAssistant({
        project_id,
        query: `Give a detailed executive verdict on this startup idea with evidence, risks and next steps:\n${profileContext(p)}`,
      })
    } catch { /* labelled fallback */ }
    const built = buildIdeaReport(p, backend, getDemoResearch())
    if (built.score != null) store.set('lastScore', built.score) // Dashboard KPI + score ring
    setReport(built)
    setStep(-1)
  }, [profile])

  useEffect(() => { generate() }, []) // first load

  const download = () => {
    if (!report) return
    const blob = new Blob([reportToMarkdown(report)], { type: 'text/markdown' })
    const a = document.createElement('a')
    a.href = URL.createObjectURL(blob)
    a.download = `${profile.name.replace(/\s+/g, '-')}-full-idea-report.md`
    a.click(); URL.revokeObjectURL(a.href)
  }

  return (
    <div className="report-page">
      <div className="card glass" style={{ padding: '1.6rem 1.8rem' }}>
        <p className="eyebrow">Full idea detail report</p>
        <h2 style={{ margin: '.3rem 0' }}>{profile.name}</h2>
        <p className="muted" style={{ maxWidth: 720 }}>{profile.pitch}</p>
        <div style={{ display: 'flex', gap: '.6rem', flexWrap: 'wrap', marginTop: '1rem' }}>
          <button className="btn btn-sm" onClick={() => generate()} disabled={step >= 0}>
            {step >= 0 ? STEPS[step] : '↻ Regenerate full report'}
          </button>
          <button className="btn btn-ghost btn-sm" onClick={() => setShowForm((v) => !v)}>
            {showForm ? 'Hide idea entry' : '✎ Edit my idea'}
          </button>
          <button className="btn btn-ghost btn-sm" onClick={download} disabled={!report}>⬇ Download report (.md)</button>
          <button className="btn btn-ghost btn-sm" onClick={() => window.print()}>Print / PDF</button>
          {report && (
            <span className={`pill ${report.live ? 'pill-ok' : 'pill-demo'}`}>
              {report.live ? 'Backend agent run + labelled estimates' : report.demoResearch ? 'Demo research — seeded CampusKart idea for testing' : 'Demo estimate — backend offline'}
            </span>
          )}
          {report?.score != null && <span className="pill">Score {report.score}/100</span>}
        </div>
        {step >= 0 && (
          <div style={{ marginTop: '1.2rem' }} aria-label="Generating report">
            <Loader label={STEPS[step]} />
            <div className="skeleton" style={{ height: 18, width: '55%', margin: '.6rem 0' }} />
            <div className="skeleton" style={{ height: 18, width: '82%', margin: '.6rem 0' }} />
            <div className="skeleton" style={{ height: 18, width: '68%', margin: '.6rem 0' }} />
          </div>
        )}
      </div>

      {showForm && (
        <div className="card msg-in" style={{ marginTop: '1.2rem' }}>
          <h3>Enter your idea</h3>
          <p className="muted small">Enter once — every cofounder, chat and report uses this profile automatically.</p>
          <IdeaForm onSaved={(saved) => { setProfile(saved); setShowForm(false); generate(saved) }} />
        </div>
      )}

      {report && (
        <div className="report-grid stagger">
          <ScoreCard score={report.score} live={report.live} />
          {report.sections.map((s) => {
            const [a, b] = OWNER_GRADIENT[s.owner.split(' ')[0]] || OWNER_GRADIENT.Meera
            return (
              <article
                className={`card report-card span-${SPAN[s.id] || 6}${s.id === 'next' ? ' report-checklist' : ''}`}
                key={s.id}
                style={{ '--owner-a': a, '--owner-b': b }}
              >
                <div className="report-card-head">
                  <h3>{s.title}</h3>
                  <span className="tag">{s.owner}</span>
                  <span className={`pill ${s.source === 'backend' ? 'pill-ok' : s.source === 'profile' ? '' : 'pill-demo'}`}>
                    {s.confidence}
                  </span>
                </div>
                {s.id === 'problem' && (
                  <div className="stat-row">
                    <div className="stat-tile"><b>{profile.sector}</b><span>Sector</span></div>
                    <div className="stat-tile"><b>{profile.stage}</b><span>Stage</span></div>
                    <div className="stat-tile"><b>{profile.location}</b><span>Location</span></div>
                  </div>
                )}
                {s.id === 'market' && <MarketBars customer={profile.customer} location={profile.location} />}
                {s.id === 'roadmap' && <RoadmapTimeline />}
                <Markdown text={s.body} />
              </article>
            )
          })}
          <article className={`card report-card report-sources span-${report.citations.length ? 8 : 12}`}>
            <div className="report-card-head"><h3>Sources</h3></div>
            {report.citations.length > 0 ? (
              <ul>
                {report.citations.map((c, i) => (
                  <li key={i}>{c.url ? <a href={c.url} target="_blank" rel="noreferrer">{c.title}</a> : c.title}</li>
                ))}
              </ul>
            ) : (
              <p className="muted small" style={{ margin: 0 }}>
                No backend citations in this run — sections marked estimate/demo are assumptions
                to verify with live sources before pitching or spending.
              </p>
            )}
          </article>
          {report.citations.length > 0 && (
            <article className="card report-card span-4">
              <div className="report-card-head"><h3>Read this honestly</h3></div>
              <p className="muted small" style={{ margin: 0 }}>
                Guidance is information, not legal/financial advice. Estimates are labelled —
                verify before pitching or spending.
              </p>
            </article>
          )}
        </div>
      )}
    </div>
  )
}
