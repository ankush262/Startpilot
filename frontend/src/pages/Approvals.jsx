// Approvals — human approval gate. Demo items; decisions stored locally.
import { useState } from 'react'
import { DEMO_APPROVALS } from '../data/demo.js'
import { store } from '../services/storage.js'
import EmptyState from '../components/EmptyState.jsx'
export default function Approvals(){
  const [done,setDone]=useState(store.get('approvals',{}))
  const decide=(id,v)=>{ const next={...done,[id]:v}; setDone(next); store.set('approvals',next) }
  const pending=DEMO_APPROVALS.filter(a=>!done[a.id])
  return <><p className="muted">Nothing publishes, files or sends without your approval. <span className="pill pill-demo">Demo items</span></p>
    <div className="grid stagger" style={{marginTop:'1rem'}}>{pending.map(a=><article className="card" key={a.id}>
      <span className="pill">{a.member}</span> <span className="tag">Risk: {a.risk}</span>
      <h3 style={{marginTop:'.6rem'}}>{a.title}</h3><p className="muted">{a.detail}</p>
      <button className="btn btn-sm" onClick={()=>decide(a.id,'approved')}>Approve</button>{' '}
      <button className="btn btn-ghost btn-sm" onClick={()=>decide(a.id,'rejected')}>Reject</button></article>)}
    </div>
    {!pending.length&&<EmptyState title="All caught up" hint="No approvals waiting. Decisions are saved on this device."/>}</>
}
