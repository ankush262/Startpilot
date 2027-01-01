// TeamActivity — side panel (~25%, span3): runs-per-day bars + next action.
import useCountUp from '../../hooks/useCountUp.js'
export default function TeamActivity({ runs, reports, approvals }) {
  const vals=[2,4,3,6,5,1,2], days=['M','T','W','T','F','S','S']
  const [ref, counted] = useCountUp(runs)
  return (
    <article className="card span-3 dash-card" ref={ref}>
      <div className="card-head"><h3>✦ Team activity</h3><span className="pill">This week</span></div>
      <div className="activity-bars" aria-label="Team member runs per day, demo data">
        {vals.map((v,i)=>(<div className="col" key={i}><i style={{height:`${v/6*76}%`}}/><span>{days[i]}</span></div>))}
      </div>
      <p className="muted small" style={{marginTop:12,marginBottom:0}}>
        <b style={{color:'var(--text)'}}>{counted} team runs</b> · {reports} docs in library · {approvals} awaiting approval</p>
      <p className="dash-next-action"><b>Next action:</b> clear the {approvals} waiting approval{approvals === 1 ? '' : 's'}, then ask Meera what to validate next.</p>
      <a className="dash-next" href="#/app/team">See your team →</a>
    </article>
  )
}
