// Petals — blossom airflow for the landing hero: petals drifting on wind lines.
// Pauses when off-screen or tab hidden; fewer petals on small screens.
import { useEffect, useRef, useState } from 'react'

const PETALS = [
  { l: '4%',  t: '72%', s: 15, dur: '14s', delay: '0s',    o: .55 },
  { l: '10%', t: '38%', s: 10, dur: '11s', delay: '2.2s',  o: .45 },
  { l: '18%', t: '84%', s: 12, dur: '16s', delay: '4s',    o: .5 },
  { l: '30%', t: '58%', s: 8,  dur: '12s', delay: '1.1s',  o: .4 },
  { l: '58%', t: '80%', s: 13, dur: '15s', delay: '3s',    o: .5 },
  { l: '72%', t: '44%', s: 9,  dur: '11.5s', delay: '.6s', o: .42 },
  { l: '82%', t: '70%', s: 16, dur: '17s', delay: '5s',    o: .48 },
  { l: '88%', t: '30%', s: 11, dur: '13s', delay: '2.8s',  o: .45 },
  { l: '46%', t: '90%', s: 26, dur: '19s', delay: '1.8s',  o: .32, front: true },
  { l: '8%',  t: '92%', s: 30, dur: '21s', delay: '6s',    o: .28, front: true },
]
const WINDS = [
  { t: '30%', l: '6%',  w: '46%', delay: '0s' },
  { t: '55%', l: '38%', w: '52%', delay: '2.4s' },
  { t: '76%', l: '12%', w: '40%', delay: '4.6s' },
]

export default function Petals() {
  const ref = useRef(null)
  const [paused, setPaused] = useState(false)
  const [small, setSmall] = useState(false)
  useEffect(() => {
    const mq = matchMedia('(max-width: 720px)')
    const sync = () => setSmall(mq.matches); sync(); mq.addEventListener?.('change', sync)
    const el = ref.current
    const io = el && 'IntersectionObserver' in window
      ? new IntersectionObserver(([e]) => setPaused(!e.isIntersecting || document.hidden))
      : null
    if (io && el) io.observe(el)
    const onVis = () => setPaused(document.hidden)
    document.addEventListener('visibilitychange', onVis)
    return () => { mq.removeEventListener?.('change', sync); io?.disconnect(); document.removeEventListener('visibilitychange', onVis) }
  }, [])
  const petals = small ? PETALS.slice(0, 5) : PETALS
  const playState = paused ? 'paused' : 'running'
  return (
    <span ref={ref} aria-hidden style={{ position: 'absolute', inset: 0, overflow: 'hidden', pointerEvents: 'none', zIndex: 1 }}>
      {WINDS.map((w, i) => (
        <span key={`w${i}`} className="wind-line"
          style={{ top: w.t, left: w.l, width: w.w, animationDelay: w.delay, animationPlayState: playState }} />
      ))}
      {petals.map((p, i) => (
        <span key={i} className={`petal${p.front ? ' front' : ''}`}
          style={{ left: p.l, top: p.t, width: p.s, height: p.s,
            '--petal-dur': p.dur, '--petal-delay': p.delay, '--petal-o': p.o, animationPlayState: playState }} />
      ))}
    </span>
  )
}
