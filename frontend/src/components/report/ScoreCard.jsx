// ScoreCard — the 30% tile beside the executive verdict: big animated
// score ring + plain-language reading. Score comes from the backend run;
// when unscored it says so instead of inventing a number.
import { useEffect, useState } from 'react'

const R = 62
const CIRC = 2 * Math.PI * R

export default function ScoreCard({ score, live }) {
  const [shown, setShown] = useState(0)
  useEffect(() => {
    if (score == null) return
    const t = requestAnimationFrame(() => setShown(score))
    return () => cancelAnimationFrame(t)
  }, [score])

  const reading = score == null ? 'Not scored yet'
    : score >= 75 ? 'Strong — test to confirm'
    : score >= 55 ? 'Promising, unproven'
    : score >= 40 ? 'Weak — pivot the wedge'
    : 'Kill or restart the idea'

  return (
    <article className="card report-card score-card span-4">
      <p className="eyebrow" style={{ margin: 0 }}>Validation score</p>
      <div className="score-ring" role="img" aria-label={score == null ? 'Not scored yet' : `Score ${score} out of 100`}>
        <svg width="148" height="148" viewBox="0 0 148 148">
          <defs>
            <linearGradient id="score-grad" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0%" stopColor="#9E4526" />
              <stop offset="55%" stopColor="#C85A32" />
              <stop offset="100%" stopColor="#D98E4A" />
            </linearGradient>
          </defs>
          <circle className="track" cx="74" cy="74" r={R} fill="none" strokeWidth="13" />
          <circle
            className="bar" cx="74" cy="74" r={R} fill="none" strokeWidth="13"
            strokeDasharray={CIRC}
            strokeDashoffset={CIRC - (CIRC * shown) / 100}
          />
        </svg>
        <div className="score-num">
          {score == null ? '—' : score}
          <small>/ 100</small>
        </div>
      </div>
      <p className="score-label">{reading}</p>
      <p className="muted small" style={{ margin: '.35rem 0 0' }}>
        {live ? 'From the backend agent run.' : 'Backend offline — regenerate when connected for a scored verdict.'}
      </p>
    </article>
  )
}
