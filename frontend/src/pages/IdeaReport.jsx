// IdeaReport — the full detail report on your idea, like a research report:
// verdict, market, competitors, legal, funding, finance, marketing, roadmap,
// risks, next actions. Runs backend validation + research + synthesis with
// your saved profile; labelled demo estimates fill gaps honestly.
import { useCallback, useEffect, useState } from 'react'
import Markdown from '../components/Markdown.jsx'
import IdeaForm from '../components/IdeaForm.jsx'
import { getProfile, hasOwnProfile, profileContext } from '../services/profile.js'
import { buildIdeaReport, reportToMarkdown } from '../services/report.js'
import { runFullValidation, runResearch, runRagAssistant } from '../services/api.js'
import { getProjectId } from '../services/storage.js'

const STEPS = ['Meera is validating…', 'Aarav is researching market & competitors…', 'Team is synthesising your report…']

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
    setReport(buildIdeaReport(p, backend))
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
              {report.live ? 'Backend agent run + labelled estimates' : 'Demo estimate — backend offline'}
            </span>
          )}
          {report?.score != null && <span className="pill">Score {report.score}/100</span>}
        </div>
        {step >= 0 && (
          <div style={{ marginTop: '1.2rem' }} aria-label="Generating report">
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
        <div className="stagger" style={{ display: 'grid', gap: '1.1rem', marginTop: '1.2rem' }}>
          {report.sections.map((s) => (
            <article className="card report-section" key={s.id}>
              <div style={{ display: 'flex', gap: '.6rem', alignItems: 'center', flexWrap: 'wrap' }}>
                <h3 style={{ margin: 0, flex: 1 }}>{s.title}</h3>
                <span className="tag">{s.owner}</span>
                <span className={`pill ${s.source === 'backend' ? 'pill-ok' : s.source === 'profile' ? '' : 'pill-demo'}`}>
                  {s.confidence}
                </span>
              </div>
              <Markdown text={s.body} />
            </article>
          ))}
          {report.citations.length > 0 && (
            <article className="card report-section">
              <h3>Sources</h3>
              <ul>
                {report.citations.map((c, i) => (
                  <li key={i}>{c.url ? <a href={c.url} target="_blank" rel="noreferrer">{c.title}</a> : c.title}</li>
                ))}
              </ul>
            </article>
          )}
          <p className="muted small">
            Guidance is information, not legal/financial advice. Sections marked estimate/demo are
            assumptions to verify — not verified facts.
          </p>
        </div>
      )}
    </div>
  )
}
