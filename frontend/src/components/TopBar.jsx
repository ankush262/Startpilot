// TopBar — page title + backend status pill.
import { useEffect, useState } from 'react'
import { probeBackend } from '../services/api.js'
import { getSession } from '../services/auth.js'
export default function TopBar({title}){
  const [backend,setBackend]=useState(null); const session=getSession()
  useEffect(()=>{ let live=true; probeBackend().then(r=>{ if(live) setBackend(r.connected) }); return ()=>{live=false} },[])
  return <header className="topbar"><h2 style={{margin:0}}>{title}</h2><div className="spacer"/>
    {session && <span className="pill" title={session.type==='guest'?'Guest session':session.email||''}>{session.type==='guest'?'Guest':session.type==='demo'?`${session.name} · demo account`:session.name}</span>}
    {session?.type==='guest' && <a className="pill pill-demo" href="#/signin">Sign in to save work</a>}
    {backend===null ? <span className="pill">Checking backend…</span>
      : backend ? <span className="pill pill-ok">Backend: connected</span>
      : <span className="pill pill-demo">Backend: demo mode</span>}
  </header>
}
