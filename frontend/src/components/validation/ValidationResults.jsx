// ValidationResults — Meera bento: score/verdict, assumptions, 2-week
// experiment timeline, interview checklist, pricing, evidence/unknowns.
import { useState } from 'react'

const DECISION = { build: 'BUILD — narrow paid pilot', pivot: 'PIVOT — test before building', kill: 'KILL this version' }

export default function ValidationResults({ result, onDownload }) {
  const [checked, setChecked] = useState({})
  if (!result) return <section className="card"><p className="muted">No validation yet — run Meera above.</p></section>
  const r = result
  const ring = { '--p': r.score }
  return (
    <section aria-label="Validation results">
      <div className="research-results-head">
        <span className="pill">{r.label}</span>
        <span className="pill">Confidence {Math.round((r.confidence || 0) * 100)}%</span>
        <span style={{ flex: 1 }} />
        <a className="btn btn-ghost btn-sm" href="#/app/report">Full Idea Report</a>
        <a className="btn btn-ghost btn-sm" href="#/app/chat?member=meera">Chat with Meera</a>
        <button className="btn btn-sm" onClick={onDownload}>Download .md</button>
      </div>
      <div className="validation-grid stagger">
        <article className="card glass v-span5 validation-score">
          <div className="score-ring" style={ring} role="img" aria-label={`Score ${r.score} of 100`}>
            <b>{r.score}</b>
          </div>
          <div>
            <p className="eyebrow">Meera’s decision</p>
            <h2 className={`decision decision-${r.decision}`}>{DECISION[r.decision] || r.decision}</h2>
            <p className="muted">{r.reasoning}</p>
            <p className="small muted">Heuristic score, not a guarantee. Payment evidence beats opinions.</p>
          </div>
        </article>

        <article className="card v-span7">
          <h3>Score breakdown</h3>
          {r.breakdown.map((c) => (
            <div className="v-bar-row" key={c.name}>
              <span>{c.name}</span>
              <div className="v-bar"><i style={{ width: `${c.score}%` }} /></div>
              <b>{c.score}</b>
              <small className="muted">{c.basis} · {c.limitation}</small>
            </div>
          ))}
        </article>

        <article className="card v-span5">
          <h3>Riskiest assumption</h3>
          <p className="v-risk">{r.riskiest}</p>
          <h4>All assumptions</h4>
          <ul className="mini-list">{r.assumptions.map((a) => <li key={a}>{a}</li>)}</ul>
        </article>

        <article className="card v-span7">
          <h3>2-week validation experiment</h3>
          <ol className="v-timeline">
            {r.plan.map((s) => (
              <li key={s.day_range}>
                <span className="pill">{s.day_range}</span>
                <div><strong>{s.title}</strong><p>{s.action}</p>
                  <p className="small"><b className="pass">Pass:</b> {s.pass_gate}<br />
                  <b className="fail">Fail:</b> {s.fail_gate}</p></div>
              </li>
            ))}
          </ol>
        </article>

        <article className="card v-span6">
          <h3>Interview script — tick as you ask</h3>
          <ul className="v-check">
            {r.script.map((q, i) => (
              <li key={q}><label>
                <input type="checkbox" checked={!!checked[i]}
                  onChange={() => setChecked((c) => ({ ...c, [i]: !c[i] }))} /> {q}
              </label></li>
            ))}
          </ul>
          <h4>Landing page test</h4>
          <p><strong>{r.landing.headline}</strong><br /><span className="muted">{r.landing.subheadline}</span></p>
          <span className="pill">{r.landing.cta}</span>{' '}
          <span className="muted small">{r.landing.proof_needed}</span>
        </article>

        <article className="card v-span6">
          <h3>Pricing test <span className="muted small">(estimates)</span></h3>
          <div className="v-pricing">
            {r.pricing.map((t) => (
              <div className="stat-tile" key={t.name}>
                <span>{t.name}</span><b>{t.price_label}</b>
                <small>{(t.includes || []).join(' · ')}</small>
                <small className="muted">Ask: {t.test_question}</small>
              </div>
            ))}
          </div>
          <h4>Next actions</h4>
          <ul className="mini-list">{r.nextActions.map((a) => <li key={a}>{a}</li>)}</ul>
        </article>

        <article className="card v-span6">
          <h3>Evidence (from Aarav / founder)</h3>
          <ul className="mini-list">{r.evidence.map((e) => <li key={e}>{e}</li>)}</ul>
          {!!r.citations.length && <p className="muted small">{r.citations.length} citation(s) linked in backend report.</p>}
        </article>
        <article className="card v-span6">
          <h3>Unknowns — honest gaps</h3>
          <ul className="mini-list">
            {r.unknowns.length ? r.unknowns.map((u) => <li key={u.title}><strong>{u.title}:</strong> {u.detail}</li>)
              : <li>No unknowns reported — still interview before spending.</li>}
          </ul>
        </article>
      </div>
    </section>
  )
}
