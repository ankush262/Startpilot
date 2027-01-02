// LegalResults — Ananya bento: disclaimer banner, entity comparison,
// tickable registration checklist, trademark, compliance, contracts,
// IP/privacy, costs, risks/next actions. Information only, not legal advice.
import { useState } from 'react'
import { store } from '../../services/storage.js'

export default function LegalResults({ result, onDownload }) {
  const [ticked, setTicked] = useState(()=>store.get('legalTicks',{}))
  if (!result) return <section className="card"><p className="muted">No legal checklist yet — run Ananya above.</p></section>
  const r = result
  const tm = r.trademark || {}
  return (
    <section aria-label="Legal results">
      <div className="research-results-head">
        <span className="pill">{r.label}</span>
        <span className="pill">Confidence {Math.round((r.confidence || 0) * 100)}%</span>
        <span className="pill">Information only — not legal advice</span>
        <span style={{ flex: 1 }} />
        <a className="btn btn-ghost btn-sm" href="#/app/report">Full Idea Report</a>
        <a className="btn btn-ghost btn-sm" href="#/app/chat?member=ananya">Chat with Ananya</a>
        <button className="btn btn-sm" onClick={onDownload}>Download .md</button>
      </div>
      <div className="planning-grid stagger">
        <article className="card glass p-span12 legal-disclaimer" role="note">
          <strong>⚖ Information only — not legal advice.</strong>
          <p className="muted" style={{ margin: '.3rem 0 0' }}>{r.disclaimer}</p>
        </article>

        <article className="card glass p-span7">
          <p className="eyebrow">Recommendation</p>
          <p className="p-vision">{r.recommendation}</p>
          <p className="muted"><strong>Recommended entity:</strong> {r.recommended_entity}</p>
          <h4>Next actions</h4>
          <ol className="mini-list">{r.next_actions.map(a => <li key={a}>{a}</li>)}</ol>
        </article>

        <article className="card p-span5">
          <h3>Costs <span className="muted small">(estimates — verify on portals)</span></h3>
          <div className="p-table-wrap"><table className="p-table">
            <thead><tr><th>Item</th><th>Estimate</th></tr></thead>
            <tbody>{r.costs.map(c => (
              <tr key={c.item}><td><strong>{c.item}</strong><br /><small className="muted">{c.note}</small></td>
                <td>{c.estimate}</td></tr>
            ))}</tbody>
          </table></div>
        </article>

        <article className="card p-span12">
          <h3>Entity comparison <span className="muted small">(setup costs are estimates)</span></h3>
          <div className="p-table-wrap"><table className="p-table legal-entity-table">
            <thead><tr><th>Entity</th><th>Best for</th><th>Pros</th><th>Cons</th><th>Setup estimate</th><th>Liability</th></tr></thead>
            <tbody>{r.entity_options.map(e => (
              <tr key={e.name} className={e.name === r.recommended_entity ? 'legal-recommended' : ''}>
                <td><strong>{e.name}</strong>{e.name === r.recommended_entity && <span className="pill legal-rec-pill">Recommended</span>}
                  <br /><small className="muted">Compliance: {e.annual_compliance} · Fundraising: {e.fundraising}</small></td>
                <td>{e.best_for}</td>
                <td><ul className="mini-list">{e.pros.map(p => <li key={p}>{p}</li>)}</ul></td>
                <td><ul className="mini-list">{e.cons.map(c => <li key={c}>{c}</li>)}</ul></td>
                <td>{e.setup_cost_estimate}</td><td>{e.liability}</td>
              </tr>
            ))}</tbody>
          </table></div>
        </article>

        <article className="card p-span7">
          <h3>Registration checklist <span className="muted small">(official portals — tick as you go)</span></h3>
          <ul className="legal-checklist">
            {r.registration_checklist.map((c, i) => (
              <li key={c.step} className={ticked[c.step] ? 'done' : ''}>
                <label>
                  <input type="checkbox" checked={!!ticked[c.step]}
                    onChange={() => setTicked(t => { const n={...t,[c.step]:!t[c.step]}; store.set('legalTicks',n); return n })} />
                  <span><strong>{c.step}</strong><br />
                    <small className="muted">{c.portal} · When: {c.when}. {c.note}</small>
                    {c.url && <> <a href={c.url} target="_blank" rel="noreferrer">Official portal ↗</a></>}
                  </span>
                </label>
              </li>
            ))}
          </ul>
          <p className="muted small">Ticks are saved on this device. No filing happens from StartPilot — each filing needs your approval on the official portal.</p>
        </article>

        <article className="card p-span5">
          <h3>Trademark — {tm.name}</h3>
          <p className="muted small">{tm.status}</p>
          <h4>Likely classes</h4>
          <ul className="mini-list">{(tm.classes || []).map(c => <li key={c}>{c}</li>)}</ul>
          <h4>Search steps</h4>
          <ol className="mini-list">{(tm.search_steps || []).map(s => <li key={s}>{s}</li>)}</ol>
          <h4>Risk notes</h4>
          <ul className="mini-list">{(tm.risk_notes || []).map(s => <li key={s}>{s}</li>)}</ul>
          <h4>Domain & social</h4>
          <ul className="mini-list">{(tm.domain_social_checklist || []).map(s => <li key={s}>{s}</li>)}</ul>
        </article>

        <article className="card p-span6">
          <h3>Compliance calendar</h3>
          <div className="p-table-wrap"><table className="p-table">
            <thead><tr><th>Item</th><th>Frequency</th><th>Portal</th></tr></thead>
            <tbody>{r.compliance_calendar.map(c => (
              <tr key={c.item}><td><strong>{c.item}</strong><br />
                <small className="muted">Applies: {c.applies_when}. {c.note}</small></td>
                <td>{c.frequency}</td>
                <td>{c.url ? <a href={c.url} target="_blank" rel="noreferrer">{c.portal} ↗</a> : c.portal}</td></tr>
            ))}</tbody>
          </table></div>
        </article>

        <article className="card p-span6">
          <h3>Contracts checklist</h3>
          <ul className="mini-list">
            {r.contracts.map(c => (
              <li key={c.name}><span className="pill">{c.priority}</span> <strong>{c.name}</strong> — {c.purpose}
                <br /><small className="muted">When: {c.when}</small></li>
            ))}
          </ul>
        </article>

        <article className="card p-span6">
          <h3>IP ownership</h3>
          <ul className="mini-list">{r.ip_ownership.map(x => <li key={x}>{x}</li>)}</ul>
          <h4>Privacy checklist (DPDP)</h4>
          <ul className="mini-list">{r.privacy_checklist.map(x => <li key={x}>{x}</li>)}</ul>
        </article>

        <article className="card p-span6">
          <h3>Risks</h3>
          <ul className="mini-list">{r.risks.map(x => <li key={x}>{x}</li>)}</ul>
          {r.unknowns.length > 0 && <>
            <h4>Unknowns</h4>
            <ul className="mini-list">{r.unknowns.map(u => <li key={u}>{u}</li>)}</ul>
          </>}
          <p className="muted small">Escalate to a licensed advocate/CA before incorporating, filing a trademark, or signing contracts.</p>
        </article>
      </div>
    </section>
  )
}
