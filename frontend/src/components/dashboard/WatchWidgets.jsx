// WatchWidgets — prototype span4 trio: Competitor watch / Funding radar / Legal checklist.
import { openChat } from './ChatWithCofounder.jsx'
function Row({ avatar, title, sub, pill, pillClass='' }) {
  return <div className="list-row">
    {avatar && <span className="avatar" style={{width:38,height:38,fontSize:14}} aria-hidden>{avatar}</span>}
    <div style={{flex:1,minWidth:0}}><b>{title}</b><p className="muted small" style={{margin:0}}>{sub}</p></div>
    {pill && <span className={`pill ${pillClass}`}>{pill}</span>}
  </div>
}
export default function WatchWidgets({ profileName }) {
  return (<>
    <article className="card span-4 dash-card hoverable">
      <div className="card-head"><h3>🔎 Competitor watch</h3><span className="pill pill-demo">2 new · demo</span></div>
      <Row avatar="O" title="OLX Campus (demo)" sub="Launched student listings in Pune" pill="Watch" pillClass="pill-demo"/>
      <Row avatar="Q" title="Quikr Student (demo)" sub="Price drop on used books category" pill="Low"/>
      <button className="btn btn-ghost btn-sm" style={{marginTop:14}}
        onClick={()=>openChat('aarav',`Who are the real competitors for ${profileName}, and what changed recently?`)}>Ask Aarav · Research →</button>
    </article>
    <article className="card span-4 dash-card hoverable">
      <div className="card-head"><h3>👛 Funding radar</h3><span className="pill pill-ok">3 matches · demo</span></div>
      <Row title="Maharashtra State Innovation Society (demo)" sub="Student startup grant · up to ₹5 lakh" pill="82% fit" pillClass="pill-ok"/>
      <Row title="College IIC seed support (demo)" sub="Prototype grant · applications open" pill="76% fit" pillClass="pill-ok"/>
      <button className="btn btn-ghost btn-sm" style={{marginTop:14}}
        onClick={()=>openChat('rohan',`Which funding and schemes fit ${profileName} at my stage?`)}>Ask Rohan · Funding →</button>
    </article>
    <article className="card span-4 dash-card hoverable">
      <div className="card-head"><h3>⚖ Legal checklist</h3><span className="pill pill-demo">2 pending · demo</span></div>
      <Row avatar="✓" title="Udyam registration" sub="Draft ready for approval"/>
      <Row avatar="◷" title="Trademark search" sub="Similar mark found, review needed"/>
      <Row avatar="◷" title="DPIIT recognition" sub="Needs incorporation first"/>
      <button className="btn btn-ghost btn-sm" style={{marginTop:14}}
        onClick={()=>openChat('ananya',`Legal steps in India for ${profileName} — what first?`)}>Ask Ananya · Legal →</button>
    </article>
  </>)
}
