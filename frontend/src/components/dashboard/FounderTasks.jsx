// FounderTasks — equal-half card (span6): this week's tasks, tick to complete.
import { useState } from 'react'
import { store } from '../../services/storage.js'
const TASKS = [
  ['Interview 10 target customers', 'Meera · Validation · High priority'],
  ['Price-test one offer with a payment link', 'Rohan · Funding · High priority'],
  ['Shortlist 3 competitors and their pricing', 'Aarav · Research · Medium'],
  ['Check trademark availability for your name', 'Ananya · Legal · Medium'],
  ['Apply to one college incubator / IIC program', 'Vikram · Operations · This week'],
]
export default function FounderTasks() {
  const [done, setDone] = useState(() => store.get('founderTasks', [0]))
  const toggle = (i) => { const next = done.includes(i) ? done.filter(x=>x!==i) : [...done,i]; setDone(next); store.set('founderTasks', next) }
  return (
    <article className="card span-6 dash-card">
      <div className="card-head"><h3>✓ This week’s founder tasks</h3>
        <span className="pill">{done.length} of {TASKS.length} done</span></div>
      <div style={{display:'grid',gap:10}}>
        {TASKS.map(([title, meta], i) => (
          <button key={title} type="button" className={`task ${done.includes(i)?'done':''}`}
            aria-pressed={done.includes(i)} onClick={() => toggle(i)}>
            <span className="box" aria-hidden>✓</span>
            <span><span className="task-title">{title}</span><span className="task-meta">{meta}</span></span>
          </button>
        ))}
      </div>
      {done.length === TASKS.length
        ? <p className="muted small dash-note">All done this week — ask Meera for the next five.</p>
        : <p className="muted small dash-note">Tick tasks as you finish them; your team reads this list before advising.</p>}
      <a className="dash-next" href="#/app/chat?member=meera">Ask Meera to prioritise →</a>
    </article>
  )
}
