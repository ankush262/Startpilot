// Sidebar — auto-hide workspace navigation + mobile bottom nav (<=768px,
// styled in responsive.css; "More" opens this same drawer).
// Reveal: hover left edge / handle, tap handle, or Ctrl/Cmd+B. Pin docks it open.
// Hides ~550ms after the pointer leaves; stays while keyboard-focused.
import { useEffect, useRef, useState } from 'react'
import Logo from './Logo.jsx'

const LINKS = [
  ['dashboard', 'Dashboard'], ['team', 'Your Team'], ['research', 'Research · Aarav'], ['validation', 'Validation · Meera'], ['planning', 'Planning · Kabir'], ['legal', 'Legal · Ananya'], ['chat', 'Chat'], ['library', 'Library'],
  ['pulse', 'Startup Pulse'], ['approvals', 'Approvals'], ['report', 'Full Idea Report'], ['reports', 'Reports'], ['marketing', 'Marketing · Sana'], ['settings', 'Settings'],
]

export default function Sidebar({ route }) {
  const [open, setOpen] = useState(false)
  const [pinned, setPinned] = useState(() => sessionStorage.getItem('sp-sidebar-pinned') === '1')
  const timer = useRef(null)
  const show = open || pinned

  const reveal = () => { clearTimeout(timer.current); setOpen(true) }
  const scheduleHide = () => { clearTimeout(timer.current); timer.current = setTimeout(() => setOpen(false), 550) }
  const togglePin = () => setPinned((v) => { sessionStorage.setItem('sp-sidebar-pinned', v ? '0' : '1'); return !v })

  useEffect(() => {
    const onKey = (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'b') { e.preventDefault(); setOpen((v) => !v) }
      if (e.key === 'Escape') setOpen(false)
    }
    addEventListener('keydown', onKey)
    return () => { removeEventListener('keydown', onKey); clearTimeout(timer.current) }
  }, [])

  return (
    <>
      <div className="side-edge" onMouseEnter={reveal} aria-hidden />
      <button className={`side-handle ${show ? 'hidden' : ''}`} aria-label="Open navigation"
        onMouseEnter={reveal} onClick={() => setOpen(true)}>›</button>
      <nav className={`sidebar glass ${show ? 'open' : ''} ${pinned ? 'pinned' : ''}`}
        onMouseEnter={reveal} onMouseLeave={scheduleHide}
        onFocus={reveal} onBlur={scheduleHide} aria-label="Workspace">
        <a href="#/" className="logo" aria-label="StartPilot home"><Logo /></a>
        <nav>
          {LINKS.map(([id, label], i) => (
            <a key={id} href={`#/app/${id}`} className={route === id ? 'active' : ''}
              aria-current={route === id ? 'page' : undefined} onClick={() => setOpen(false)}>
              <span className="num">{String(i + 1).padStart(2, '0')}</span>{label}
            </a>
          ))}
        </nav>
        <div style={{ marginTop: 'auto' }}>
          <button className="btn btn-ghost btn-sm" onClick={togglePin} aria-pressed={pinned}>
            {pinned ? 'Unpin sidebar' : 'Pin sidebar'}
          </button>
          <p className="muted small" style={{ marginTop: '.8rem' }}>
            Auto-hides · hover left edge or Ctrl+B to reveal.
          </p>
        </div>
      </nav>
      <nav className="bottom-nav" aria-label="Primary">
        {[['dashboard','⌂','Home'],['team','✦','Team'],['chat','💬','Chat'],['library','📚','Library']].map(([id,icon,label]) => (
          <a key={id} href={`#/app/${id}`} className={route === id ? 'active' : ''}
            aria-current={route === id ? 'page' : undefined}>
            <span aria-hidden>{icon}</span>{label}
          </a>
        ))}
        <button type="button" onClick={() => setOpen(true)} aria-label="Open full navigation">
          <span aria-hidden>☰</span>More
        </button>
      </nav>
    </>
  )
}
