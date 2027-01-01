// Dashboard — overview, capabilities from backend when connected.
import { useEffect, useState } from 'react'
import { TEAM } from '../data/team.js'
import TeamCard from '../components/TeamCard.jsx'
import { getCapabilities } from '../services/api.js'
import { store } from '../services/storage.js'
export default function Dashboard(){
  const [caps,setCaps]=useState(null); const profile=store.get('profile',null)
  useEffect(()=>{ getCapabilities().then(setCaps).catch(()=>setCaps(null)) },[])
  return <>
    <div className="grid grid-3">
      {[['7','Team members'],['3','Tasks running'],['3','Approvals waiting']].map(([n,l])=><div className="card" key={l}><h2 className="grad-text">{n}</h2><p className="muted">{l}</p></div>)}
    </div>
    {profile?.idea&&<div className="card" style={{margin:'1rem 0'}}><h3>Your idea</h3><p>{profile.idea}</p><p className="muted small">{profile.market} · {profile.customer||'Customer not set'} · {profile.geography}</p></div>}
    <h3 style={{marginTop:'1.6rem'}}>Your team today</h3>
    <div className="grid grid-3">{TEAM.slice(0,3).map(m=><TeamCard key={m.id} member={m}/>)}</div>
    <div className="card" style={{marginTop:'1rem'}}><h3>Backend agent capabilities</h3>
      {caps ? <pre className="small" style={{whiteSpace:'pre-wrap'}}>{JSON.stringify(caps,null,2).slice(0,1600)}</pre>
            : <p className="muted">Demo mode — start the FastAPI backend to load live capabilities from <code>/api/v1/agents/capabilities</code>.</p>}
    </div>
  </>
}
