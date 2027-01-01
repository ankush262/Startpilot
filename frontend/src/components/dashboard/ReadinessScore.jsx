// ReadinessScore — equal-half card (span6): big ring + breakdown bars.
import useCountUp from '../../hooks/useCountUp.js'
import { DEMO_RESEARCH } from '../../data/demoResearch.js'
const BASE = DEMO_RESEARCH.breakdown
export default function ReadinessScore({ score, isDemo }) {
  const shown = score ?? 72
  const [ref, counted] = useCountUp(shown)
  const rows = BASE.map(([label, v]) => [label, isDemo ? v : Math.max(8, Math.min(98, Math.round(v * shown / DEMO_RESEARCH.score)))])
  const C = 402
  return (
    <article className="card span-6 dash-card" ref={ref}>
      <div className="card-head"><h3>◎ Startup readiness score</h3>
        <span className="pill pill-ok">▲ +9 this week{isDemo ? ' · demo' : ''}</span></div>
      <div className="ring-wrap">
        <div className="dash-ring" role="img" aria-label={`Readiness score ${shown} out of 100`}>
          <svg width="148" height="148" viewBox="0 0 148 148">
            <defs><linearGradient id="dashRingGrad" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0" stopColor="#D98E4A"/><stop offset=".55" stopColor="#C85A32"/><stop offset="1" stopColor="#9E4526"/>
            </linearGradient></defs>
            <circle className="track" cx="74" cy="74" r="64" fill="none" strokeWidth="13"/>
            <circle className="val" cx="74" cy="74" r="64" fill="none" strokeWidth="13"
              strokeDasharray={C} strokeDashoffset={C * (1 - shown / 100)}/>
          </svg>
          <div className="ring-num"><b>{counted}</b><span>OUT OF 100</span></div>
        </div>
        <div className="score-rows">
          {rows.map(([label, v]) => (
            <div className="score-row" key={label}><span>{label}</span>
              <div className={`bar ${v < 60 ? 'attention' : v >= 78 ? 'success' : ''}`}><i style={{ width: `${v}%` }}/></div>
              <output>{v}</output></div>
          ))}
          <p className="muted small" style={{margin:0}}>Scores are explained, not magic — tap any team member to see what raised or lowered it.
            {isDemo && ' Demo research score (seeded CampusKart) — enter your idea for yours.'}</p>
          <a className="btn btn-ghost btn-sm" href="#/app/report" style={{justifySelf:'start'}}>{isDemo ? 'Get my real score →' : 'Re-run Full Idea Report →'}</a>
        </div>
      </div>
    </article>
  )
}
