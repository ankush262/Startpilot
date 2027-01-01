// Reports — agent run history from backend; demo runs when offline.
import { useEffect, useState } from 'react'
import { getProjectAgentRuns } from '../services/api.js'
import { DEMO_REPORTS } from '../data/demo.js'
import { getProjectId } from '../services/storage.js'
export default function Reports(){
  const [runs,setRuns]=useState(DEMO_REPORTS); const [live,setLive]=useState(false)
  useEffect(()=>{ getProjectAgentRuns(getProjectId()).then(r=>{setRuns(r);setLive(true)}).catch(()=>{}) },[])
  return <><p className="muted">Agent runs for project <code>{getProjectId()}</code>. {!live&&<span className="pill pill-demo">Demo data</span>}</p>
    <div className="grid stagger" style={{marginTop:'1rem'}}>{runs.map(r=><article className="card" key={r.run_id}>
      <strong>{r.agent_id}</strong> <span className={`pill ${r.status==='completed'?'pill-ok':''}`}>{r.status}</span>
      <p className="muted small">Run {r.run_id} · {r.started_at?new Date(r.started_at).toLocaleString():''}</p>
      {r.result&&<details><summary>Structured result</summary><pre className="small" style={{whiteSpace:'pre-wrap'}}>{JSON.stringify(r.result,null,2).slice(0,3000)}</pre></details>}
    </article>)}</div></>
}
