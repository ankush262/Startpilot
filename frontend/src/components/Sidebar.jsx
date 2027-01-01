// Sidebar — auto-hide workspace navigation. Hover handle / tap to reveal, pin to dock.
import { useState } from 'react'
const LINKS=[['dashboard','Dashboard'],['team','Your Team'],['chat','Chat'],['library','Library'],['pulse','Startup Pulse'],['approvals','Approvals'],['reports','Reports'],['settings','Settings']]
export default function Sidebar({route}){
  const [open,setOpen]=useState(false); const [pinned,setPinned]=useState(false)
  const show=open||pinned
  return <>
    <button className="side-handle" aria-label="Open navigation" onMouseEnter={()=>setOpen(true)} onClick={()=>setOpen(v=>!v)}>›</button>
    <nav className={`sidebar glass ${show?'open':''}`} onMouseLeave={()=>setOpen(false)} aria-label="Workspace">
      <a href="#/" className="logo" style={{padding:0}}>StartPilot</a>
      <div style={{margin:'1.2rem 0'}}>{LINKS.map(([id,label])=><a key={id} href={`#/app/${id}`} className={route===id?'active':''}>{label}</a>)}</div>
      <button className="btn btn-ghost btn-sm" onClick={()=>setPinned(v=>!v)}>{pinned?'Unpin sidebar':'Pin sidebar'}</button>
      <p className="muted small" style={{marginTop:'1rem'}}>Sidebar auto-hides. Hover the left edge to reveal.</p>
    </nav>
  </>
}
