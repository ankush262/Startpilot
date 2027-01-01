// TopBar — page title + backend status pill.
import { useEffect, useState } from 'react'
import { probeBackend } from '../services/api.js'
export default function TopBar({title}){
  const [backend,setBackend]=useState(null)
  useEffect(()=>{ let live=true; probeBackend().then(r=>{ if(live) setBackend(r.connected) }); return ()=>{live=false} },[])
  return <header className="topbar"><h2 style={{margin:0}}>{title}</h2><div className="spacer"/>
    {backend===null ? <span className="pill">Checking backend…</span>
      : backend ? <span className="pill pill-ok">Backend: connected</span>
      : <span className="pill pill-demo">Backend: demo mode</span>}
  </header>
}
