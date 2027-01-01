// Onboarding — builds the shared startup profile used by Chat agent calls.
import { useState } from 'react'
import { store } from '../services/storage.js'
export default function Onboarding(){
  const [form,setForm]=useState(store.get('profile',{idea:'',market:'India',customer:'',geography:'India'}))
  const set=(k)=>(e)=>setForm({...form,[k]:e.target.value})
  const save=(e)=>{ e.preventDefault(); store.set('profile',form); location.hash='#/app/dashboard' }
  return <div className="auth"><form className="card" onSubmit={save}>
    <h2>Your startup profile</h2><p className="muted">Every cofounder reads this shared context.</p>
    <label className="field"><span>Startup idea *</span><textarea className="input" rows="3" required minLength="3" value={form.idea} onChange={set('idea')} placeholder="e.g. Campus marketplace for students in Pune"/></label>
    <label className="field"><span>Target market *</span><input className="input" required value={form.market} onChange={set('market')}/></label>
    <label className="field"><span>Target customer</span><input className="input" value={form.customer} onChange={set('customer')} placeholder="e.g. College students"/></label>
    <label className="field"><span>Geography</span><input className="input" value={form.geography} onChange={set('geography')}/></label>
    <button className="btn" style={{width:'100%',justifyContent:'center'}}>Save & open dashboard</button>
  </form></div>
}
