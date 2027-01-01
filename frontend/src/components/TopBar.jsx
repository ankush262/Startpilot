// TopBar — prototype style: breadcrumb + title, Ctrl-K search, bell, demo tag,
// session + backend status pills.
import { useEffect, useRef, useState } from 'react'
import { probeBackend } from '../services/api.js'
import { getSession } from '../services/auth.js'
import { TEAM } from '../data/team.js'
import Logo from './Logo.jsx'

export default function TopBar({ title }) {
  const [backend, setBackend] = useState(null)
  const [query, setQuery] = useState('')
  const [bellOpen, setBellOpen] = useState(false)
  const searchRef = useRef(null)
  const session = getSession()

  useEffect(() => {
    let live = true
    probeBackend().then(r => { if (live) setBackend(r.connected) })
    const onKey = (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); searchRef.current?.focus() }
      if (e.key === 'Escape') setBellOpen(false)
    }
    addEventListener('keydown', onKey)
    return () => { live = false; removeEventListener('keydown', onKey) }
  }, [])

  const goSearch = (e) => {
    e.preventDefault()
    const q = query.trim().toLowerCase(); if (!q) return
    const member = TEAM.find(m => (m.name + ' ' + m.role).toLowerCase().includes(q))
    if (member) location.hash = `#/app/chat?member=${member.id}`
    else if (/report|score|idea/.test(q)) location.hash = '#/app/report'
    else if (/doc|library|file|ppt/.test(q)) location.hash = '#/app/library'
    else if (/approv/.test(q)) location.hash = '#/app/approvals'
    else if (/pulse|news|fund|scheme/.test(q)) location.hash = '#/app/pulse'
    else location.hash = '#/app/team'
    setQuery('')
  }

  return (
    <header className="topbar">
      <div>
        <nav className="crumb" aria-label="Breadcrumb">
          <a href="#/" aria-label="StartPilot home"><Logo variant="mark" className="topbar-logo" />StartPilot</a><span aria-hidden>/</span><span>Workspace</span>
          <span aria-hidden>/</span><b aria-current="page">{title}</b>
        </nav>
        <h2 style={{ margin: 0 }}>{title === 'Dashboard' ? 'Founder dashboard' : title}</h2>
      </div>
      <div className="spacer" />
      <form className="topbar-search" onSubmit={goSearch} role="search">
        <span aria-hidden>⌕</span>
        <input ref={searchRef} type="search" value={query} onChange={e => setQuery(e.target.value)}
          placeholder="Search team, reports…" aria-label="Search team members and reports. Shortcut: Control K" />
        <kbd aria-hidden>Ctrl K</kbd>
      </form>
      <div className="bell-wrap">
        <button type="button" className="bell-btn" aria-label="Notifications, 3 unread"
          aria-expanded={bellOpen} onClick={() => setBellOpen(v => !v)}>🔔<span className="ping" aria-hidden /></button>
        {bellOpen && (
          <div className="bell-menu glass" role="menu" aria-label="Notifications">
            <b>Notifications</b>
            <a href="#/app/approvals" onClick={() => setBellOpen(false)}>🛡 3 actions waiting for your approval</a>
            <a href="#/app/pulse" onClick={() => setBellOpen(false)}>🔥 Startup Pulse — new demo updates</a>
            <a href="#/app/report" onClick={() => setBellOpen(false)}>◎ Run your Full Idea Report for a real score</a>
          </div>
        )}
      </div>
      <span className="pill pill-demo">Demo data</span>
      {session && <span className="pill" title={session.type === 'guest' ? 'Guest session' : session.email || ''}>
        {session.type === 'guest' ? 'Guest' : session.type === 'demo' ? `${session.name} · demo account` : session.name}</span>}
      {session?.type === 'guest' && <a className="pill pill-demo" href="#/signin">Sign in to save work</a>}
      {backend === null ? <span className="pill">Checking backend…</span>
        : backend ? <span className="pill pill-ok">Backend: connected</span>
        : <span className="pill pill-demo">Backend: demo mode</span>}
    </header>
  )
}
