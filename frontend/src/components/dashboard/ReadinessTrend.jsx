// ReadinessTrend — main chart block (~75%, span9): animated line, 8w / 6m tabs.
import { useState } from 'react'
const DATA = {
  '8w': { points:[49,54,52,58,63,66,69,72], labels:['W1','W2','W3','W4','W5','W6','W7','Now'],
    note:'Demo trend · Score rose after validation interviews and the first landing-page test.' },
  '6m': { points:[28,35,41,52,63,72], labels:['Jul','Aug','Sep','Oct','Nov','Dec'],
    note:'Demo trend · Six months from first idea note to a validated pilot plan.' },
}
export default function ReadinessTrend() {
  const [range, setRange] = useState('8w')
  const { points, labels, note } = DATA[range]
  const w=640,h=190,pad=26
  const xs=i=>pad+i*(w-pad*2)/(points.length-1), ys=v=>h-24-(v/100)*(h-56)
  const line=points.map((v,i)=>`${i?'L':'M'}${xs(i).toFixed(1)} ${ys(v).toFixed(1)}`).join(' ')
  return (
    <article className="card span-9 dash-card">
      <div className="card-head"><h3>📈 Readiness trend</h3>
        <div className="tabs" role="tablist" aria-label="Trend range">
          {[['8w','8 weeks'],['6m','6 months']].map(([id,label])=>(
            <button key={id} role="tab" aria-selected={range===id} className={range===id?'on':''}
              onClick={()=>setRange(id)}>{label}</button>))}
        </div></div>
      <svg className="chart-line" key={range} viewBox={`0 0 ${w} ${h}`} width="100%" role="img" aria-label="Readiness trend chart, demo data">
        <defs>
          <linearGradient id="dashArea" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#D98E4A" stopOpacity=".38"/><stop offset=".55" stopColor="#C85A32" stopOpacity=".20"/><stop offset="1" stopColor="#9E4526" stopOpacity="0"/>
          </linearGradient>
          <linearGradient id="dashLine" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0" stopColor="#D98E4A"/><stop offset=".55" stopColor="#C85A32"/><stop offset="1" stopColor="#9E4526"/>
          </linearGradient>
        </defs>
        <path className="area" d={`${line} L${xs(points.length-1)} ${h-24} L${xs(0)} ${h-24} Z`} fill="url(#dashArea)"/>
        <path className="line" d={line} fill="none" stroke="url(#dashLine)" strokeWidth="3.5" strokeLinecap="round"/>
        {points.map((v,i)=>(<g key={i}>
          <circle cx={xs(i)} cy={ys(v)} r="4.5" fill="#C85A32" stroke="#fff" strokeWidth="2"/>
          <text x={xs(i)} y={h-4} fill="#6E6A63" fontSize="11.5" fontWeight="700" textAnchor="middle">{labels[i]}</text>
          <text x={xs(i)} y={ys(v)-12} fill="#1C1B19" fontSize="12" fontWeight="800" textAnchor="middle">{v}</text>
        </g>))}
      </svg>
      <p className="muted small dash-note">{note}</p>
      <a className="dash-next" href="#/app/report">See what moves this score →</a>
    </article>
  )
}
