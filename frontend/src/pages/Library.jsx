// Library — RAG documents for the project; demo docs when backend offline.
import { useEffect, useState } from 'react'
import { getProjectDocuments, uploadProjectDocument, deleteProjectDocument, getProjectFolders, createProjectFolder } from '../services/api.js'
import { DEMO_DOCS } from '../data/demo.js'
import { getProjectId, setProjectId } from '../services/storage.js'
import EmptyState from '../components/EmptyState.jsx'
import Toast from '../components/Toast.jsx'
export default function Library(){
  const [docs,setDocs]=useState(DEMO_DOCS); const [live,setLive]=useState(false); const [folders,setFolders]=useState([])
  const [projectId,setPid]=useState(getProjectId()); const [toast,setToast]=useState('')
  const load=async(pid=projectId)=>{ try{ const [d,f]=await Promise.all([getProjectDocuments(pid),getProjectFolders(pid).catch(()=>[])])
      setDocs(d.map(x=>({id:x.id||x.doc_id,title:x.title||x.file_name||'Document',type:(x.file_name||'').split('.').pop()?.toUpperCase()||'DOC',folder:x.folder_id||'Library',updated:x.created_at||''}))); setFolders(f); setLive(true)
    }catch{ setDocs(DEMO_DOCS); setLive(false) } }
  useEffect(()=>{ load() },[])
  const upload=async(e)=>{ const file=e.target.files?.[0]; if(!file) return
    try{ await uploadProjectDocument(projectId,file); setToast('Uploaded to backend library'); load() }
    catch{ setDocs(d=>[{id:'local-'+Date.now(),title:file.name+' (demo, local only)',type:file.name.split('.').pop()?.toUpperCase(),folder:'Uploaded',updated:'Now'},...d]); setToast('Backend offline — kept as demo entry') } }
  const remove=async(doc)=>{ try{ await deleteProjectDocument(projectId,doc.id); load() }catch{ setDocs(d=>d.filter(x=>x.id!==doc.id)) } setToast('Removed') }
  const newFolder=async()=>{ const name=prompt('Folder name'); if(!name) return
    try{ await createProjectFolder(projectId,name); load() }catch{ setFolders(f=>[...f,{id:'demo-'+Date.now(),name}]); setToast('Demo folder added') } }
  return <>
    <div style={{display:'flex',gap:'.7rem',flexWrap:'wrap',alignItems:'center'}}>
      <span className={`pill ${live?'pill-ok':'pill-demo'}`}>{live?'Live RAG library':'Demo library'}</span>
      <input className="input" style={{maxWidth:220}} value={projectId} aria-label="Project ID"
        onChange={e=>setPid(e.target.value)} onBlur={()=>{setProjectId(projectId);load(projectId)}}/>
      <label className="btn btn-sm">Upload document<input type="file" hidden onChange={upload}/></label>
      <button className="btn btn-ghost btn-sm" onClick={newFolder}>New folder</button>
    </div>
    {folders.length>0&&<div className="chips">{folders.map(f=><span className="chip" key={f.id}>📁 {f.name}</span>)}</div>}
    <div className="grid grid-3 stagger" style={{marginTop:'1.2rem'}}>
      {docs.map(d=><article className="card" key={d.id}><span className="pill">{d.type}</span>
        <h3 style={{marginTop:'.7rem'}}>{d.title}</h3><p className="muted small">{d.folder} · {String(d.updated).slice(0,10)}</p>
        <button className="btn btn-ghost btn-sm" onClick={()=>remove(d)}>Delete</button></article>)}
    </div>
    {!docs.length&&<EmptyState title="Library is empty" hint="Upload a document to ground your cofounders' answers."/>}
    <Toast message={toast}/>
  </>
}
