// RecentActivity — equal halves (span6 + span6): recent chips + activity log.
export default function RecentActivity({ runs, docs, pending }) {
  const chips = [
    ['◎ Full Idea Report','#/app/report'],['Meera · Validation','#/app/chat?member=meera'],
    ['Aarav · Research','#/app/chat?member=aarav'],['⚖ Approvals','#/app/approvals'],
    ['📚 Library','#/app/library'],['🔥 Startup Pulse','#/app/pulse'],['Reports','#/app/reports'],
    ...(docs?.[0] ? [[`📄 ${docs[0].title}`,'#/app/library']] : []),
  ]
  return (<>
    <article className="card span-6 dash-card">
      <div className="card-head"><h3>◷ Recent items</h3><span className="pill">Pick up where you left off</span></div>
      <div className="recent-row">{chips.map(([label,href])=>(
        <a className="recent-chip" key={label} href={href}>{label}</a>))}</div>
      <p className="muted small dash-note">Recognition over recall — your latest team members, reports and approvals stay one tap away.</p>
      <a className="dash-next" href="#/app/reports">All reports →</a>
    </article>
    <article className="card span-6 dash-card">
      <div className="card-head"><h3>◉ Activity log</h3><span className="pill">Audit trail</span></div>
      <div role="list" aria-label="Activity log">
        {(runs?.length ? runs.slice(0,4) : []).map(r=>(
          <div className="log-row" role="listitem" key={r.run_id}>
            <span className="log-time">{r.started_at ? new Date(r.started_at).toLocaleTimeString([], {hour:'2-digit',minute:'2-digit'}) : '—'}</span>
            <span><b>{String(r.agent_id||'agent').replaceAll('_',' ')}</b>
              <span className="muted small"> · {r.status}</span></span>
          </div>))}
        {!runs?.length && (
          <div className="dash-empty">No agent runs yet — run your Full Idea Report and the audit trail starts here.</div>)}
        <div className="log-row" role="listitem"><span className="log-time">Pending</span>
          <span><b>{pending} approvals</b><span className="muted small"> waiting for your review — nothing sent or filed</span></span></div>
      </div>
      <a className="dash-next" href="#/app/approvals">Review what's waiting →</a>
    </article>
  </>)
}
