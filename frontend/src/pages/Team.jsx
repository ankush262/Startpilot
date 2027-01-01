// Team — clean roster of the 7 cofounders, searchable/filterable.
import { useState } from 'react'
import { TEAM } from '../data/team.js'
import TeamCard from '../components/TeamCard.jsx'
import EmptyState from '../components/EmptyState.jsx'
export default function Team(){
  const [q,setQ]=useState(''); const [status,setStatus]=useState('All')
  const list=TEAM.filter(m=>(status==='All'||m.status===status)&&(m.name+m.role).toLowerCase().includes(q.toLowerCase()))
  return <>
    <p className="muted">7 members · 3 running · 3 approvals waiting</p>
    <div style={{display:'flex',gap:'.7rem',flexWrap:'wrap',margin:'1rem 0'}}>
      <input className="input" style={{maxWidth:320}} placeholder="Search team…" value={q} onChange={e=>setQ(e.target.value)} aria-label="Search team"/>
      {['All','Ready','Working','Waiting approval'].map(s=><button key={s} className={`chip ${status===s?'active':''}`} onClick={()=>setStatus(s)}>{s}</button>)}
    </div>
    {list.length ? <div className="grid grid-3 stagger">{list.map(m=><TeamCard key={m.id} member={m}/>)}</div>
                 : <EmptyState title="No one matches" hint="Try a different search or filter."/>}
  </>
}
