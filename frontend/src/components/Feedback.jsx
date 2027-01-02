// Feedback — helpful/not + note on any teammate result. Local + backend.
import { useState } from 'react'
import { store } from '../services/storage.js'
import { submitFeedback } from '../services/api.js'
export default function Feedback({ teammate, context='' }) {
  const [note,setNote]=useState(''); const [done,setDone]=useState('')
  async function send(helpful){
    const entry={teammate,helpful,note,context,at:new Date().toISOString()}
    store.set('feedback',[...store.get('feedback',[]),entry])
    try{ await submitFeedback(entry); setDone('Thanks — feedback saved.') }
    catch{ setDone('Thanks — saved on this device (backend offline).') }
  }
  return <section className="card glass" aria-label={`Feedback for ${teammate}`}>
    <strong>Was {teammate} helpful?</strong>
    <div style={{display:'flex',gap:'.5rem',flexWrap:'wrap',marginTop:'.6rem'}}>
      <button className="btn btn-sm" onClick={()=>send(true)}>👍 Helpful</button>
      <button className="btn btn-ghost btn-sm" onClick={()=>send(false)}>👎 Not helpful</button>
      <input className="input" style={{flex:1,minWidth:180}} value={note} onChange={e=>setNote(e.target.value)} placeholder="Optional note — what was wrong or missing?" aria-label="Feedback note"/>
    </div>{done&&<p className="muted small">{done}</p>}</section>
}
