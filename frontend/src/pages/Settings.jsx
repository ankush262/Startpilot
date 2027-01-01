// Settings — profile, project id, export/delete local data (real, local).
import { useState } from 'react'
import { store, getProjectId, setProjectId } from '../services/storage.js'
import { getSession, signOut } from '../services/auth.js'
import Toast from '../components/Toast.jsx'
export default function Settings(){
  const [pid,setPid]=useState(getProjectId()); const [toast,setToast]=useState(''); const session=getSession()
  const exportData=()=>{ const blob=new Blob([JSON.stringify(store.exportAll(),null,2)],{type:'application/json'})
    const a=document.createElement('a'); a.href=URL.createObjectURL(blob); a.download='startpilot-data.json'; a.click(); URL.revokeObjectURL(a.href) }
  const wipe=()=>{ if(confirm('Delete all local StartPilot data on this device?')){ store.clearAll(); setToast('Local data deleted'); location.hash='#/' } }
  return <div className="grid stagger" style={{maxWidth:640}}>
    <div className="card"><h3>Account</h3><p className="muted">{session?(session.type==='guest'?'Guest — browsing without an account':session.type==='demo'?`${session.name} · demo account (${session.startup||'CampusKart'})`:`${session.name} · ${session.email} (demo session)`):'Not signed in'}</p>
      <button className="btn btn-ghost btn-sm" onClick={()=>{signOut();location.hash='#/signin'}}>Sign out</button></div>
    <div className="card"><h3>Project</h3>
      <label className="field"><span>Project ID (used for Library, Chat runs, Reports)</span>
      <input className="input" value={pid} onChange={e=>setPid(e.target.value)}/></label>
      <button className="btn btn-sm" onClick={()=>{setProjectId(pid);setToast('Project ID saved')}}>Save</button></div>
    <div className="card"><h3>Your data</h3><p className="muted">Export or delete everything stored on this device.</p>
      <button className="btn btn-ghost btn-sm" onClick={exportData}>Export JSON</button>{' '}
      <button className="btn btn-sm" onClick={wipe}>Delete local data</button></div>
    <Toast message={toast}/></div>
}
