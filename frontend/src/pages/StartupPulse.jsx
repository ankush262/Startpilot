// StartupPulse — news/research/discussion UI. Demo data until a feed API exists.
import { useState } from 'react'
import { DEMO_PULSE } from '../data/demo.js'
export default function StartupPulse(){
  const cats=['All',...new Set(DEMO_PULSE.map(p=>p.cat))]; const [cat,setCat]=useState('All'); const [saved,setSaved]=useState([])
  const list=DEMO_PULSE.filter(p=>cat==='All'||p.cat===cat)
  return <><p className="muted">Updates, research and founder discussion. <span className="pill pill-demo">Demo data</span></p>
    <div className="chips">{cats.map(c=><button key={c} className={`chip ${cat===c?'active':''}`} onClick={()=>setCat(c)}>{c}</button>)}</div>
    <div className="grid grid-3 stagger">{list.map(p=><article className="card" key={p.id}>
      <span className="pill">{p.cat}</span><h3 style={{marginTop:'.7rem'}}>{p.title}</h3>
      <p className="muted small">{p.source} · {p.time}</p>
      <button className="btn btn-ghost btn-sm" onClick={()=>setSaved(s=>s.includes(p.id)?s.filter(x=>x!==p.id):[...s,p.id])}>{saved.includes(p.id)?'Saved ✓':'Save'}</button>
      {' '}<a className="btn btn-sm" href="#/app/chat?member=meera">Discuss</a></article>)}</div></>
}
