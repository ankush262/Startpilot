// Chat — ChatGPT-style 1:1 with one cofounder. No group chat.
// Aarav -> research agent, Meera -> full validation, others -> RAG assistant.
import { useMemo, useState } from 'react'
import { TEAM, memberById } from '../data/team.js'
import { demoReply } from '../data/demo.js'
import { runResearch, runFullValidation, runRagAssistant, summarizeReport } from '../services/api.js'
import { store, getProjectId } from '../services/storage.js'
async function askBackend(member, text){
  const profile=store.get('profile',{})||{}; const project_id=getProjectId()
  const idea=profile.idea||text; const market=profile.market||'India'
  if(member.backend==='research') return runResearch({project_id,startup_idea:idea,target_market:market,target_customer:profile.customer||null,geography:profile.geography||'India',keywords:[text]})
  if(member.backend==='validation') return runFullValidation({project_id,startup_idea:idea,target_market:market,target_customer:profile.customer||null,geography:profile.geography||'India',problem_statement:text})
  return runRagAssistant({project_id,query:`As ${member.name} (${member.role}), help with: ${text}. Startup: ${idea}`})
}
export default function Chat(){
  const initial=useMemo(()=>memberById(new URLSearchParams(location.hash.split('?')[1]||'').get('member')),[])
  const [member,setMember]=useState(initial); const [messages,setMessages]=useState([]); const [text,setText]=useState(''); const [busy,setBusy]=useState(false)
  const send=async(e)=>{ e.preventDefault(); const q=text.trim(); if(!q||busy) return
    setText(''); setMessages(m=>[...m,{from:'user',text:q}]); setBusy(true)
    try{ const report=await askBackend(member,q); const s=summarizeReport(report)
      setMessages(m=>[...m,{from:'ai',member,text:s.lines.join('\n\n'),citations:s.citations}])
    }catch{ setMessages(m=>[...m,{from:'ai',member,text:demoReply(member,q),demo:true}]) }
    setBusy(false) }
  const composer=<form className="composer glass" onSubmit={send}>
    <select aria-label="Choose cofounder" value={member.id} onChange={e=>setMember(memberById(e.target.value))} style={{border:0,background:'transparent',font:'inherit',fontWeight:650}}>
      {TEAM.map(m=><option key={m.id} value={m.id}>{m.name}</option>)}
    </select>
    <input value={text} onChange={e=>setText(e.target.value)} placeholder={`Ask ${member.name}…`} aria-label={`Message ${member.name}`}/>
    <button className="send" disabled={busy} aria-label="Send">↑</button></form>
  if(!messages.length) return <div className="chat-empty"><h1>Where should we begin?</h1>{composer}
    <p className="muted small">1:1 chat with {member.name} · {member.role}. Demo reply if backend is offline.</p></div>
  return <><div className="thread">{messages.map((m,i)=>m.from==='user'
      ? <div className="msg-user" key={i}>{m.text}</div>
      : <div className="msg-ai" key={i}><strong>{m.member.name}</strong> <span className="muted small">{m.member.role}{m.demo?' · demo':''}</span>
          <p style={{whiteSpace:'pre-wrap'}}>{m.text}</p>
          {m.citations?.length>0&&<ul className="small">{m.citations.map((c,j)=><li key={j}>{c.url?<a href={c.url} target="_blank" rel="noreferrer">{c.title}</a>:c.title}</li>)}</ul>}
        </div>)}
    {busy&&<p className="muted">{member.name} is working…</p>}</div>
    <div style={{position:'sticky',bottom:16,display:'flex',justifyContent:'center'}}>{composer}</div></>
}
