// ResearchResults — Aarav's findings as a Warm Editorial bento:
// summary 67 + confidence 33 · market/TAM 50 + trends/news 50 ·
// competitors 70 + customer pain 30 · opportunities 50 + gaps/SWOT 50 ·
// evidence citations 67 + unknowns/next actions 33. Mobile stacks.
// Renders the normalised shape from services/research.js only.
import EmptyState from '../EmptyState.jsx'
import { store } from '../../services/storage.js'
const quality=(c)=>{const u=(c.url||'').toLowerCase(); if(/gov|edu|arxiv|statista|mckinsey|gartner/.test(u))return 'High · primary/institutional'; if(c.url)return 'Medium · openable source'; return 'Low · no link, verify'}

function Card({ span, title, tag, children }) {
  return (
    <article className={`card research-card rs-${span}`}>
      <div className="card-head">
        <h3>{title}</h3>
        {tag && <span className="tag">{tag}</span>}
      </div>
      {children}
    </article>
  )
}

const Empty = ({ children }) => <p className="muted small research-empty">{children}</p>

function ItemList({ items, empty }) {
  if (!items?.length) return empty ? <Empty>{empty}</Empty> : null
  return (
    <ul className="research-list">
      {items.map((item, i) => (
        <li key={i}>
          {item.title && <strong>{item.title}</strong>}
          {item.title && item.detail ? ' — ' : ''}
          {item.detail}
          {item.meta && <span className="tag research-meta">{item.meta}</span>}
          {item.url && <> <a href={item.url} target="_blank" rel="noreferrer">Source ↗</a></>}
        </li>
      ))}
    </ul>
  )
}

function Confidence({ confidence, breakdown, isDemo }) {
  const { score, label, rationale } = confidence || {}
  return (
    <>
      {score != null ? (
        <>
          <p className="research-confidence-num">{score}<small>/100</small></p>
          <div className="progress" role="progressbar" aria-valuenow={score}
            aria-valuemin="0" aria-valuemax="100" aria-label={`Confidence ${score} of 100`}>
            <i style={{ width: `${score}%` }} />
          </div>
          <p className="research-confidence-label">{label || (isDemo ? 'Demo score' : 'Confidence')}</p>
        </>
      ) : label ? (
        <p className="research-confidence-num research-confidence-text">{label}</p>
      ) : (
        <Empty>No confidence reported in this run — treat findings as unverified until Aarav re-runs with sources.</Empty>
      )}
      {rationale && <p className="muted small">{rationale}</p>}
      {breakdown?.length > 0 && (
        <ul className="research-breakdown">
          {breakdown.map(([name, value]) => (
            <li key={name}><span>{name}</span><strong>{value}</strong></li>
          ))}
        </ul>
      )}
    </>
  )
}

function Market({ market }) {
  const layers = [['TAM', market.tam], ['SAM', market.sam], ['SOM', market.som]].filter(([, v]) => v)
  if (!layers.length && !market.note) {
    return <Empty>No market sizing returned in this run. Run Full research or Market focus — Aarav will size TAM/SAM/SOM with assumptions labelled.</Empty>
  }
  return (
    <>
      {layers.length > 0 && (
        <div className="research-tam">
          {layers.map(([name, value]) => (
            <div className="stat-tile" key={name}><b>{value}</b><span>{name}</span></div>
          ))}
        </div>
      )}
      {market.note && <p className="small">{market.note}</p>}
      {market.assumptions?.length > 0 && (
        <>
          <h4 className="research-subhead">Assumptions to verify</h4>
          <ul className="research-list">
            {market.assumptions.map((a, i) => <li key={i}>{a}</li>)}
          </ul>
        </>
      )}
    </>
  )
}

function Competitors({ competitors, note }) {
  if (!competitors?.length && !note) {
    return <Empty>No competitors returned in this run. Add names in the brief, or run Competitors focus and Aarav will map the field.</Empty>
  }
  return (
    <>
      {note && <p className="small">{note}</p>}
      <ul className="research-competitors">
        {competitors.map((c) => (
          <li key={c.name}>
            <div className="research-competitor-head">
              <strong>{c.name}</strong>
              {c.price && <span className="pill">{c.price}</span>}
              {c.threat && <span className="tag">Threat: {c.threat}</span>}
              {c.url && <a className="small" href={c.url} target="_blank" rel="noreferrer">Visit ↗</a>}
            </div>
            {c.detail && <p className="small" style={{ margin: '.3rem 0 0' }}>{c.detail}</p>}
            {(c.strengths.length > 0 || c.weaknesses.length > 0) && (
              <div className="research-sw">
                {c.strengths.length > 0 && (
                  <p className="small"><strong>Strengths:</strong> {c.strengths.join('; ')}</p>)}
                {c.weaknesses.length > 0 && (
                  <p className="small"><strong>Weaknesses:</strong> {c.weaknesses.join('; ')}</p>)}
              </div>
            )}
          </li>
        ))}
      </ul>
    </>
  )
}

function Swot({ swot }) {
  const entries = Object.entries(swot || {}).filter(([, v]) => v.length)
  if (!entries.length) return null
  return (
    <>
      <h4 className="research-subhead">SWOT</h4>
      <div className="research-swot">
        {entries.map(([name, values]) => (
          <div key={name} className="research-swot-cell">
            <strong>{name[0].toUpperCase() + name.slice(1)}</strong>
            <ul className="research-list">
              {values.map((v, i) => <li key={i}>{v}</li>)}
            </ul>
          </div>
        ))}
      </div>
    </>
  )
}

export default function ResearchResults({ result, onDownload }) {
  if (!result) {
    return (
      <EmptyState title="No research yet"
        hint="Set the brief above and run research — Aarav will search sources, map competitors and synthesise findings here. Nothing is invented to fill this space." />
    )
  }
  const r = result
  const hasSwot = Object.values(r.swot || {}).some((v) => v.length)

  return (
    <section aria-label="Research findings">
      <div className="research-results-head">
        <span className={`pill ${r.isDemo ? 'pill-demo' : 'pill-ok'}`}>{r.label}</span>
        {r.generatedAt && (
          <span className="muted small">{new Date(r.generatedAt).toLocaleString()}</span>)}
        <span style={{ flex: 1 }} />
        <button type="button" className="btn btn-ghost btn-sm" onClick={onDownload}>
          ⬇ Download report (.md)
        </button>
        <a className="btn btn-ghost btn-sm" href="#/app/report">Use in Full Idea Report</a>
        <a className="btn btn-sm" href="#/app/marketing">Create marketing topics</a>
      </div>

      <div className="research-grid stagger">
        <Card span={13} title="Executive summary" tag="Aarav">
          {r.summary
            ? <p style={{ margin: 0 }}>{r.summary}</p>
            : <Empty>No executive summary returned in this run — read the sections below and re-run for a synthesis.</Empty>}
        </Card>
        <Card span={7} title={r.isDemo ? 'Demo score' : 'Confidence'} tag={r.isDemo ? 'demo' : 'evidence'}>
          <Confidence confidence={r.confidence} breakdown={r.breakdown} isDemo={r.isDemo} />
        </Card>

        <Card span={10} title="Market — TAM / SAM / SOM" tag="sizing">
          <Market market={r.market} />
        </Card>
        <Card span={10} title="Trends & latest news" tag="signals">
          <ItemList items={r.trends}
            empty="No market trends returned in this run. Trends focus will pull current signals for your sector and geography." />
          {r.news?.length > 0 && (
            <>
              <h4 className="research-subhead">Latest news</h4>
              <ul className="research-list">
                {r.news.map((n, i) => (
                  <li key={i}>
                    {n.url
                      ? <a href={n.url} target="_blank" rel="noreferrer">{n.title || n.detail}</a>
                      : <strong>{n.title || n.detail}</strong>}
                    {n.title && n.detail ? ` — ${n.detail}` : ''}
                    {(n.meta || n.date) && (
                      <span className="tag research-meta">{[n.meta, n.date].filter(Boolean).join(' · ')}</span>)}
                  </li>
                ))}
              </ul>
            </>
          )}
        </Card>

        <Card span={14} title="Competitors" tag="who else">
          <Competitors competitors={r.competitors} note={r.competitorNote} />
        </Card>
        <Card span={6} title="Customer pain points" tag="customer">
          <ItemList items={r.painPoints}
            empty="No customer pain points returned in this run. Customer focus will dig into what your buyer hurts over today." />
        </Card>

        <Card span={10} title="Opportunities" tag="wedge">
          <ItemList items={r.opportunities}
            empty="No opportunities returned in this run — no wedge claimed without evidence behind it." />
        </Card>
        <Card span={10} title="Gaps & SWOT" tag="honest gaps">
          <ItemList items={r.gaps}
            empty={hasSwot ? '' : 'No gap analysis returned in this run. Gaps stay blank rather than guessed.'} />
          <Swot swot={r.swot} />
        </Card>

        <Card span={13} title="Evidence & citations" tag="sources">
          <button className="btn btn-ghost btn-sm" onClick={()=>{const docs=store.get('localDocs',[]);store.set('localDocs',[{title:`Aarav research — ${r.ideaName||'idea'}`,type:'Research',at:new Date().toISOString(),summary:r.summary||''},...docs]);alert('Saved to Library (this device).')}}>Save research to Library</button>
          {r.citations?.length ? (
            <ul className="research-citations">
              {r.citations.map((c, i) => (
                <li key={i}>
                  {c.url
                    ? <a href={c.url} target="_blank" rel="noreferrer">{c.title}</a>
                    : <span>{c.title}</span>}
                  {c.source && <span className="tag research-meta">{c.source}</span>}<span className="tag research-meta">{quality(c)}</span>
                  {c.snippet && <p className="muted small" style={{ margin: '.25rem 0 0' }}>{c.snippet}</p>}
                </li>
              ))}
            </ul>
          ) : (
            <Empty>
              {r.isDemo
                ? 'No citations — this is seeded demo research for testing, not sourced evidence. Run research with the backend connected for cited findings.'
                : 'No citations returned in this run — treat the findings above as unverified until sources are attached.'}
            </Empty>
          )}
        </Card>
        <Card span={7} title="Unknowns & next actions" tag="next">
          <h4 className="research-subhead">Unknowns</h4>
          <ItemList items={r.unknowns} empty="No unknowns reported in this run." />
          <h4 className="research-subhead">Next research actions</h4>
          <ItemList items={r.nextActions} empty="No next actions reported in this run." />
        </Card>
      </div>
    </section>
  )
}
