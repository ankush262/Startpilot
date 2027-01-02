// SocialFeed — live social intelligence: news/blogs/social/discussions/web.
// Public results with source links; honest empty state, demo only if labelled.
import { useEffect, useState } from 'react'
import { socialRun } from '../services/api.js'
import { getProfile } from '../services/profile.js'
import { store } from '../services/storage.js'
import { openChat } from './dashboard/ChatWithCofounder.jsx'
const TYPES=[['all','All'],['news','News'],['blogs','Blogs'],['social','Social'],['discussions','Discussions'],['web','Web']]
export default function SocialFeed({ compact=false }) {
  const profile=getProfile()
  const [q,setQ]=useState(''); const [type,setType]=useState('all')
  const [data,setData]=useState(null); const [busy,setBusy]=useState(false); const [err,setErr]=useState('')
  async function load(query=q){
    setBusy(true); setErr('')
    try{ const r=await socialRun({query,idea_name:profile.name,sector:profile.sector,customer:profile.customer,location:profile.location,competitors:[]})
      setData(r); store.set('lastSocial',r)
    }catch(e){ setErr(`Live search unavailable (${e.message}). No news fabricated — demo headlines below if shown.`) }
    finally{setBusy(false)}
  }
  useEffect(()=>{ load('') },[]) // eslint-disable-line
  const items=(data?.items||[]).filter(i=>type==='all'||i.source_type===type)
  const save=(i)=>{store.set('localDocs',[{title:i.title,type:'Social',url:i.url,at:new Date().toISOString(),summary:i.snippet},...store.get('localDocs',[])]);alert('Saved to Library (this device).')}
  return <section className="card glass" aria-label="Social intelligence">
    <div className="card-head"><h3>Social Intelligence</h3><span className="pill">{data?.items?.length?`${data.items.length} live public sources`:'Live search'}</span></div>
    <p className="muted small">News, blogs/articles, social posts, discussions and web search for <strong>{profile.name}</strong> · {profile.sector}. Public results only, with source links.</p>
    <form style={{display:'flex',gap:'.5rem',flexWrap:'wrap'}} onSubmit={e=>{e.preventDefault();load()}}>
      <input className="input" style={{flex:1,minWidth:200}} value={q} onChange={e=>setQ(e.target.value)} placeholder={`Search ${profile.sector||'your market'} news, blogs, discussions…`} aria-label="Social search"/>
      <button className="btn btn-sm" disabled={busy}>{busy?'Searching…':'Search'}</button>
    </form>
    <div className="chips" style={{marginTop:'.7rem'}}>{TYPES.map(([v,l])=><button key={v} className={`chip ${type===v?'active':''}`} onClick={()=>setType(v)}>{l}</button>)}</div>
    {data?.themes?.length>0&&<p className="small"><strong>Trending themes:</strong> {data.themes.join(' · ')}</p>}
    {data?.pain_points?.length>0&&<p className="small"><strong>Pain signals:</strong> {data.pain_points.join(' | ')}</p>}
    {err&&<p className="muted small">{err}</p>}
    {data&&!data.items.length&&<p className="muted">No live results returned. {(data.unknowns||[]).join(' ')}</p>}
    <div className="bento stagger" style={{marginTop:'.8rem'}}>
      {items.slice(0,compact?6:18).map((i,idx)=><article className="card span-4 doc-card" key={i.url||idx}>
        <div><span className="pill">{i.source_type}</span> <span className="pill">{i.sentiment}</span>{i.provider&&<span className="pill">{i.provider.replaceAll('_',' ')}</span>}</div>
        <h3 style={{margin:0}}>{i.url?<a href={i.url} target="_blank" rel="noreferrer">{i.title} ↗</a>:i.title}</h3>
        <p className="muted small">{i.publisher||''}{i.published_at?` · ${String(i.published_at).slice(0,10)}`:''}</p>
        <p className="small">{(i.snippet||'').slice(0,220)}</p>
        <div style={{display:'flex',gap:'.5rem',flexWrap:'wrap',marginTop:'auto'}}>
          <button className="btn btn-ghost btn-sm" onClick={()=>save(i)}>Save to Library</button>
          <button className="btn btn-sm" onClick={()=>openChat('aarav',`Discuss this ${i.source_type} signal for my startup: "${i.title}" ${i.url||''}`)}>Discuss</button>
        </div></article>)}
    </div>
    {data?.provenance&&<p className="muted small">Sources: {data.provenance.sources_count} · {data.provenance.confidence_basis}</p>}
  </section>
}
