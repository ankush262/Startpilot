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
