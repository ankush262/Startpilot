// StartupPulse — news/research/discussion UI. Demo data until a feed API
// exists (labelled everywhere). Featured story + trending rail, category
// chips, search, saved items persisted, Discuss opens chat with Meera.
import { useState } from 'react'
import { DEMO_PULSE, DEMO_TRENDING } from '../data/demo.js'
import { store } from '../services/storage.js'
import { openChat } from '../components/dashboard/ChatWithCofounder.jsx'
import EmptyState from '../components/EmptyState.jsx'
import SocialFeed from '../components/SocialFeed.jsx'
import TextInput from '../components/TextInput.jsx'

export default function StartupPulse() {
  const cats = ['All', ...new Set(DEMO_PULSE.map((p) => p.cat))]
  const [cat, setCat] = useState('All')
  const [q, setQ] = useState('')
  const [saved, setSaved] = useState(() => store.get('pulseSaved', []))

  const list = DEMO_PULSE.filter((p) =>
    (cat === 'All' || p.cat === cat) && p.title.toLowerCase().includes(q.toLowerCase()))
  const [featured, ...rest] = list

  const toggleSave = (id) => {
    const next = saved.includes(id) ? saved.filter((x) => x !== id) : [...saved, id]
    setSaved(next); store.set('pulseSaved', next)
  }
  const discuss = (p) => openChat('meera',
    `Discuss this headline with me and what it means for my startup: “${p.title}” (${p.cat})`)
  const actions = (p) => (
    <div style={{ display: 'flex', gap: '.5rem', flexWrap: 'wrap', marginTop: 'auto', paddingTop: '.8rem' }}>
      <button className="btn btn-ghost btn-sm" onClick={() => toggleSave(p.id)} aria-pressed={saved.includes(p.id)}>
        {saved.includes(p.id) ? 'Saved ✓' : 'Save'}
      </button>
      <button className="btn btn-sm" onClick={() => discuss(p)}>Discuss with Meera</button>
    </div>
  )

  return (
    <>
      <p className="muted" style={{ marginTop: 0 }}>
        Live social intelligence first; demo headlines below only as labelled fallback. <span className="pill pill-demo">Demo headlines below</span>
      </p>
      <SocialFeed />
      <h2>Demo headlines (fallback)</h2>
      <div className="toolbar" style={{ marginTop: 0 }}>
        <TextInput name="pulse-search" placeholder="Search headlines…" value={q}
          onChange={(e) => setQ(e.target.value)} aria-label="Search headlines" />
        {cats.map((c) => (
          <button key={c} className={`chip ${cat === c ? 'active' : ''}`} onClick={() => setCat(c)}>{c}</button>
        ))}
        {saved.length > 0 && <span className="pill">{saved.length} saved</span>}
      </div>

      {featured ? (
        <div className="bento stagger" style={{ marginTop: 0 }}>
          <article className="card span-8 pulse-feature doc-card">
            <div>
              <span className="pill">{featured.cat}</span>{' '}
              <span className="pill">Featured · demo</span>
            </div>
            <h2 style={{ margin: '.4rem 0' }}>{featured.title}</h2>
            <p className="small" style={{ margin: 0 }}>{featured.source} · {featured.time}</p>
            {actions(featured)}
          </article>

          <aside className="card span-4" aria-label="Trending topics">
            <div className="card-head"><h3>Trending</h3><span className="pill pill-demo">Demo</span></div>
            {DEMO_TRENDING.map((t) => (
              <div className="trend-row" key={t.topic}>
                <span>{t.topic}</span><span className="muted small">{t.count}</span>
              </div>
            ))}
          </aside>

          {rest.map((p) => (
            <article className="card span-4 doc-card" key={p.id}>
              <div><span className="pill">{p.cat}</span></div>
              <h3 style={{ margin: 0 }}>{p.title}</h3>
              <p className="muted small" style={{ margin: 0 }}>{p.source} · {p.time} · demo</p>
              {actions(p)}
            </article>
          ))}
        </div>
      ) : (
        <EmptyState title="No headlines match" hint="Try a different search or category." />
      )}
    </>
  )
}
