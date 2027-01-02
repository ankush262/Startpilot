// PlanningResults — Kabir bento: vision, MVP scope, feature matrix,
// roadmap timeline, sprint board, architecture, metrics, risks.
import { useState } from 'react'
import { store } from '../../services/storage.js'
const COLS = [['todo', 'To do'], ['doing', 'Doing'], ['done', 'Done']]
const PRI = { must: 'Must', should: 'Should', could: 'Could', wont: "Won't" }

export default function PlanningResults({ result, onDownload }) {
  if (!result) return <section className="card"><p className="muted">No plan yet — run Kabir above.</p></section>
  const r = result
  const [board,setBoard]=useState(()=>store.get('sprintBoard',null)||r.task_board)
  const move=(title,col)=>{const n=board.map(t=>t.title===title?{...t,column:col}:t);setBoard(n);store.set('sprintBoard',n)}
  return (
    <section aria-label="Planning results">
      <div className="research-results-head">
        <span className="pill">{r.label}</span>
        <span className="pill">Confidence {Math.round((r.confidence || 0) * 100)}%</span>
        <span style={{ flex: 1 }} />
        <a className="btn btn-ghost btn-sm" href="#/app/report">Full Idea Report</a>
        <a className="btn btn-ghost btn-sm" href="#/app/chat?member=kabir">Chat with Kabir</a>
        <button className="btn btn-sm" onClick={onDownload}>Download .md</button>
      </div>
      <div className="planning-grid stagger">
        <article className="card glass p-span7">
          <p className="eyebrow">Product vision</p>
          <p className="p-vision">{r.product_vision}</p>
          <p className="muted"><strong>North star:</strong> {r.north_star}</p>
          <h4>User stories</h4>
          <ul className="mini-list">{(r.user_stories || []).map(s => <li key={s}>{s}</li>)}</ul>
        </article>

        <article className="card p-span5">
          <h3>MVP scope</h3>
          {Object.keys(PRI).map(k => (
            <div className="p-scope" key={k}>
              <span className={`pill p-pri-${k}`}>{PRI[k]}</span>
              <ul className="mini-list">{(r.mvp_scope[k] || []).map(x => <li key={x}>{x}</li>)}</ul>
            </div>
          ))}
        </article>

        <article className="card p-span7">
          <h3>Feature priority <span className="muted small">(impact / effort estimates)</span></h3>
          <div className="p-table-wrap"><table className="p-table">
            <thead><tr><th>Feature</th><th>Priority</th><th>Impact</th><th>Effort</th></tr></thead>
            <tbody>{r.features.map(f => (
              <tr key={f.name}><td><strong>{f.name}</strong><br /><small className="muted">{f.description}</small></td>
                <td><span className={`pill p-pri-${f.priority}`}>{PRI[f.priority] || f.priority}</span></td>
                <td>{f.impact}/5</td><td>{f.effort}/5</td></tr>
            ))}</tbody>
          </table></div>
        </article>

        <article className="card p-span5">
          <h3>Screens & flows</h3>
          <ol className="mini-list">{(r.screens || []).map(s => <li key={s}>{s}</li>)}</ol>
          <h4>Tech stack</h4>
          <ul className="mini-list">{(r.tech_stack || []).map(s => <li key={s}>{s}</li>)}</ul>
        </article>

        <article className="card p-span12">
          <h3>Roadmap 30 / 60 / 90</h3>
          <div className="p-roadmap">
            {r.roadmap.map(p => (
              <div className="p-phase" key={p.horizon}>
                <span className="pill">{p.horizon}</span>
                <h4>{p.title}</h4><p className="muted">{p.goal}</p>
                <ul className="mini-list">{p.milestones.map(m => <li key={m}>{m}</li>)}</ul>
                <p className="small"><strong>Exit gate:</strong> {p.exit_gate}</p>
              </div>
            ))}
          </div>
        </article>

        <article className="card p-span7">
          <h3>Sprint board</h3>
          <div className="p-board">
            {COLS.map(([col, label]) => (
              <div className="p-col" key={col}><h4>{label}</h4>
                {board.filter(t => t.column === col).map(t => (
                  <div className="p-task" key={t.title}><strong>{t.title}</strong>
                    <small className="muted">{t.owner} · {t.priority}</small>
                    <select aria-label={`Move ${t.title}`} value={t.column} onChange={e=>move(t.title,e.target.value)}>
                      {COLS.map(([c,l])=><option key={c} value={c}>{l}</option>)}</select></div>
                ))}
              </div>
            ))}
          </div>
          <h4>Weekly sprints</h4>
          <ul className="mini-list">{r.sprints.slice(0, 6).map(s =>
            <li key={s.week}><strong>{s.week}:</strong> {s.theme} — {s.demo}</li>)}</ul>
        </article>

        <article className="card p-span5">
          <h3>Architecture</h3>
          <ul className="mini-list">{(r.architecture || []).map(a => <li key={a}>{a}</li>)}</ul>
          <h4>Database entities</h4>
          <p>{(r.database_entities || []).map(e => <span className="tag" key={e}>{e}</span>)}</p>
          <h4>API list</h4>
          <ul className="mini-list">{(r.api_list || []).map(a => <li key={a}><code>{a}</code></li>)}</ul>
        </article>

        <article className="card p-span6">
          <h3>Success metrics</h3>
          {r.metrics.map(m => (
            <div className="p-metric" key={m.name}><strong>{m.name}</strong>
              <span className="pill">{m.cadence}</span>
              <p className="muted small" style={{ margin: '.2rem 0' }}>{m.target} — {m.why}</p></div>
          ))}
        </article>

        <article className="card p-span6">
          <h3>Risks & dependencies</h3>
          <ul className="mini-list">{r.risks.map(x => <li key={x}>{x}</li>)}</ul>
          <h4>Dependencies</h4>
          <ul className="mini-list">{(r.dependencies || []).map(x => <li key={x}>{x}</li>)}</ul>
          {!!(r.unknowns || []).length && <><h4>Unknowns</h4>
            <ul className="mini-list">{r.unknowns.map(x => <li key={x}>{x}</li>)}</ul></>}
          <h4>Next actions</h4>
          <ol className="mini-list">{r.next_actions.map(a => <li key={a}>{a}</li>)}</ol>
          <p className="muted small">{r.note}</p>
        </article>
      </div>
    </section>
  )
}
