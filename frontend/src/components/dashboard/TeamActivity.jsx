// TeamActivity — prototype span4 card: runs-per-day bars + week summary.
import useCountUp from '../../hooks/useCountUp.js'
export default function TeamActivity({ runs, reports, approvals }) {
  const vals=[2,4,3,6,5,1,2], days=['M','T','W','T','F','S','S']
  const [ref, counted] = useCountUp(runs)
  return (
    <article className="card span-4 dash-card" ref={ref}>
      <div className="card-head"><h3>✦ Team activity</h3><span className="pill">This week</span></div>
      <div className="activity-bars" aria-label="Team member runs per day, demo data">
        {vals.map((v,i)=>(<div className="col" key={i}><i style={{height:`${v/6*76}%`}}/><span>{days[i]}</span></div>))}
      </div>
      <p className="muted small" style={{marginTop:12,marginBottom:0}}>
        <b style={{color:'var(--text)'}}>{counted} team runs</b> · {reports} reports generated · {approvals} actions awaiting approval</p>
    </article>
  )
}
