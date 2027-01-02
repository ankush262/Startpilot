const API_BASE = `${import.meta.env.VITE_API_BASE_URL?.replace(/\/$/, '') || ''}/api/v1`

async function request(path, options = {}) {
  const isFormData = options.body instanceof FormData
  const response = await fetch(path, {
    headers: {
      Accept: 'application/json',
      ...(options.body && !isFormData ? { 'Content-Type': 'application/json' } : {}),
      ...options.headers,
    },
    ...options,
  })

  if (response.status === 204) return null

  const rawBody = await response.text()
  let payload = null
  if (rawBody.trim()) {
    try {
      payload = JSON.parse(rawBody)
    } catch {
      if (response.ok) {
        throw new Error(`Backend returned an invalid JSON response (${response.status}).`)
      }
    }
  }

  if (!response.ok) {
    throw new Error(getErrorMessage(payload, response.status))
  }

  if (payload === null) throw new Error('Backend returned an empty response.')
  return payload
}

function getErrorMessage(payload, status) {
  const detail = payload?.detail
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) {
    const messages = detail.map((item) => item?.msg).filter(Boolean)
    if (messages.length) return messages.join(', ')
  }
  if (typeof detail?.message === 'string') return detail.message
  if (typeof payload?.message === 'string') return payload.message
  return `Request failed (${status})`
}

function requireReport(payload, endpoint, requiredFields) {
  if (!payload || typeof payload !== 'object' || Array.isArray(payload)) {
    throw new Error(`${endpoint} returned an invalid report.`)
  }
  const missing = requiredFields.filter((field) => payload[field] == null)
  if (missing.length) {
    throw new Error(`${endpoint} returned an incomplete report (missing ${missing.join(', ')}).`)
  }
  return payload
}

function post(path, body) {
  return request(`${API_BASE}${path}`, {
    method: 'POST',
    body: JSON.stringify(body),
  })
}

export function getCapabilities() {
  return request(`${API_BASE}/agents/capabilities`)
}

export function runFullValidation(body) {
  return post('/agents/full-validation-workflow/run', body).then((report) => {
    requireReport(report, 'Full validation', ['briefing', 'startup_validation'])
    requireReport(
      report.briefing,
      'Full validation briefing',
      ['research_intelligence', 'social_intelligence'],
    )
    requireReport(report.startup_validation, 'Startup validation', ['metadata'])
    return report
  })
}

export function runValidation(body) {
  return post('/agents/startup-validation/run', body).then((report) =>
    requireReport(report, 'Validation agent', ['startup_idea', 'metadata']),
  )
}

export function runPlanning(body) {
  return post('/agents/planning/run', body).then((report) =>
    requireReport(report, 'Planning agent', ['idea_name', 'mvp_scope', 'roadmap']),
  )
}

export function runLegal(body) {
  return post('/agents/legal/run', body).then((report) =>
    requireReport(report, 'Legal agent', ['idea_name', 'entity_options', 'trademark', 'disclaimer']),
  )
}

export function runResearch(body) {
  return post('/agents/research-intelligence/run', body).then((report) =>
    requireReport(report, 'Research agent', ['startup_idea', 'metadata']),
  )
}

export function runRagAssistant(body) {
  return post('/agents/rag-assistant/run', body).then((report) =>
    requireReport(report, 'Research assistant', ['query', 'metadata']),
  )
}

export async function getProjectAgentRuns(projectId) {
  const runs = await request(
    `${API_BASE}/agents/projects/${encodeURIComponent(projectId)}/runs`,
  )
  if (!Array.isArray(runs)) {
    throw new Error('Backend returned an invalid agent-run history.')
  }
  return runs
}

function projectPath(projectId) {
  return `/rag/projects/${encodeURIComponent(projectId)}`
}

export function getProjectFolders(projectId) {
  return request(`${API_BASE}${projectPath(projectId)}/folders`)
}

export function createProjectFolder(projectId, name) {
  return request(`${API_BASE}${projectPath(projectId)}/folders`, {
    method: 'POST',
    body: JSON.stringify({ name }),
  })
}

export function renameProjectFolder(projectId, folderId, name) {
  return request(`${API_BASE}${projectPath(projectId)}/folders/${encodeURIComponent(folderId)}`, {
    method: 'PATCH',
    body: JSON.stringify({ name }),
  })
}

export function deleteProjectFolder(projectId, folderId) {
  return request(`${API_BASE}${projectPath(projectId)}/folders/${encodeURIComponent(folderId)}`, {
    method: 'DELETE',
  })
}

export function getProjectDocuments(projectId) {
  return request(`${API_BASE}${projectPath(projectId)}/documents`)
}

export function uploadProjectDocument(projectId, file, folderId = null) {
  const body = new FormData()
  body.set('project_id', projectId)
  if (folderId) body.set('folder_id', folderId)
  body.set('file', file)
  return request(`${API_BASE}/rag/documents/upload`, {
    method: 'POST',
    body,
  })
}

export function moveProjectDocument(projectId, documentId, folderId = null) {
  return request(`${API_BASE}${projectPath(projectId)}/documents/${encodeURIComponent(documentId)}/folder`, {
    method: 'PATCH',
    body: JSON.stringify({ folder_id: folderId }),
  })
}

export function deleteProjectDocument(projectId, documentId) {
  return request(`${API_BASE}${projectPath(projectId)}/documents/${encodeURIComponent(documentId)}`, {
    method: 'DELETE',
  })
}

// --- Added for StartPilot frontend: health probe + report summaries ---
export async function getHealth() {
  const base = import.meta.env.VITE_API_BASE_URL?.replace(/\/$/, '') || ''
  const res = await fetch(`${base}/health`, { headers:{Accept:'application/json'} })
  if (!res.ok) throw new Error(`Health check failed (${res.status})`)
  return res.json()
}
export async function probeBackend() {
  try { const [health, caps] = await Promise.all([getHealth(), getCapabilities()]); return { connected:true, health, caps } }
  catch { return { connected:false } }
}
// Turn any agent report into readable lines + citations for Chat/Reports.
export function summarizeReport(report) {
  if (!report || typeof report !== 'object') return { lines:[String(report)], citations:[] }
  const lines = []
  const pick = (v) => { if (typeof v === 'string' && v.trim()) lines.push(v.trim()) }
  pick(report.ai_report?.executive_summary)
  pick(report.startup_kb_answer?.answer); pick(report.pdf_chat_answer?.answer); pick(report.paper_chat_answer?.answer)
  pick(report.startup_validation?.summary); pick(report.startup_validation?.verdict)
  pick(report.summary); pick(report.executive_summary)
  pick(report.recommendation); pick(report.product_vision)
  if(report.mvp_scope) pick('## MVP must-have\n'+(report.mvp_scope.must||[]).map(x=>`- ${x}`).join('\n'))
  if(report.roadmap) pick('## Roadmap\n'+report.roadmap.map(p=>`- **${p.horizon} ${p.title}:** ${p.goal} Gate: ${p.exit_gate}`).join('\n'))
  if(report.entity_options) pick('## Entity options\n'+report.entity_options.map(e=>`- **${e.name}:** ${e.best_for} (${e.setup_cost_estimate})`).join('\n'))
  if(report.trademark) pick(`## Trademark\nClasses: ${(report.trademark.classes||[]).join(', ')}\n${report.trademark.status}`)
  if(report.variants) report.variants.forEach(v=>pick(`## ${v.kind} post\n${v.body}`))
  if(report.disclaimer) pick(`_${report.disclaimer}_`)
  const prov=report.provenance||report.metadata
  if(prov) pick(`_Provenance: ${prov.provider||'deterministic'}${prov.model?' · '+prov.model:''} · confidence is a model estimate._`)
  const gaps = report.unknowns || report.briefing?.research_intelligence?.unknowns || []
  gaps.slice(0,3).forEach(g => pick(`Unknown: ${g.topic || g.question || ''}`))
  if (!lines.length) lines.push('Agent run completed. Open Reports for the full structured output.')
  const citations = []
  const collect = (arr) => (arr||[]).forEach(c => citations.push({ title:c.title||c.citation_id||'Source', url:c.url||null }))
  collect(report.citations); collect(report.source_details); collect(report.briefing?.research_intelligence?.citations)
  return { lines: lines.slice(0,6), citations: citations.slice(0,6) }
}

// --- Sana · Marketing & Growth (LinkedIn) ---
export const marketingStatus = () => request(`${API_BASE}/agents/marketing/status`)
export const generateLinkedInPost = (body) => post('/agents/marketing/generate-post', body)
export const rewriteLinkedInPost = (body) => post('/agents/marketing/rewrite', body)
export const marketingCalendar = (name) =>
  request(`${API_BASE}/agents/marketing/calendar?name=${encodeURIComponent(name || 'StartPilot')}`)
export const marketingTopics = (body) => post('/agents/marketing/topics', body)
export const marketingQueue = () => request(`${API_BASE}/agents/marketing/queue`)
export const marketingQueueAdd = (body) => post('/agents/marketing/queue', body)
export const marketingApprove = (id) => post(`/agents/marketing/queue/${id}/approve`, {})
export const marketingPublish = (id) => post(`/agents/marketing/queue/${id}/publish`, {})
export const submitFeedback=(body)=>post('/agents/feedback',body)
export const listFeedback=()=>request(`${API_BASE}/agents/feedback`)
export const marketingDelete = (id) =>
  request(`${API_BASE}/agents/marketing/queue/${id}`, { method: 'DELETE' })

export const socialStatus=()=>request(`${API_BASE}/agents/social/status`)
export const socialRun=(body)=>post('/agents/social/run',body)
