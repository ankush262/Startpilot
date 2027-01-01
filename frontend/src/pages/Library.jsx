// Library — RAG documents for the project; demo docs when backend offline.
// Search/filter, drag-drop upload, preview modal, delete with undo, and
// generate entry points (full report / Sana pitch deck via chat).
import { useEffect, useRef, useState } from 'react'
import { getProjectDocuments, uploadProjectDocument, deleteProjectDocument, getProjectFolders, createProjectFolder } from '../services/api.js'
import { DEMO_DOCS } from '../data/demo.js'
import { getProjectId, setProjectId } from '../services/storage.js'
import { openChat } from '../components/dashboard/ChatWithCofounder.jsx'
import EmptyState from '../components/EmptyState.jsx'
import Modal from '../components/Modal.jsx'
import Toast from '../components/Toast.jsx'
import Loader from '../components/Loader.jsx'
import TextInput from '../components/TextInput.jsx'

const FILTERS = ['All', 'PPT', 'PDF', 'DOC', 'XLS', 'Generated', 'Uploaded']
const normType = (name = '') => {
  const ext = String(name).split('.').pop()?.toUpperCase() || 'DOC'
  return { PPTX: 'PPT', DOCX: 'DOC', XLSX: 'XLS', CSV: 'XLS' }[ext] || ext
}

export default function Library() {
  const [docs, setDocs] = useState(DEMO_DOCS)
  const [live, setLive] = useState(false)
  const [folders, setFolders] = useState([])
  const [projectId, setPid] = useState(getProjectId())
  const [toast, setToast] = useState('')
  const [q, setQ] = useState('')
  const [filter, setFilter] = useState('All')
  const [drag, setDrag] = useState(false)
  const [uploading, setUploading] = useState(false)
  const [preview, setPreview] = useState(null)
  const [lastDeleted, setLastDeleted] = useState(null) // {doc, index}
  const pendingDelete = useRef(null) // {doc, timer} — backend delete delayed for undo

  const load = async (pid = projectId) => {
    try {
      const [d, f] = await Promise.all([getProjectDocuments(pid), getProjectFolders(pid).catch(() => [])])
      setDocs(d.map((x) => ({
        id: x.id || x.doc_id, title: x.title || x.file_name || 'Document',
        type: normType(x.file_name || x.title), folder: x.folder_id || 'Library', updated: x.created_at || '',
      })))
      setFolders(f); setLive(true)
    } catch { setDocs(DEMO_DOCS); setLive(false) }
  }
  useEffect(() => { load() }, []) // eslint-disable-line react-hooks/exhaustive-deps

  const uploadFile = async (file) => {
    if (!file || uploading) return
    setUploading(true)
    try {
      await uploadProjectDocument(projectId, file)
      setToast('Uploaded to backend library'); load()
    } catch {
      setDocs((d) => [{ id: 'local-' + Date.now(), title: file.name + ' (demo, local only)', type: normType(file.name), folder: 'Uploaded', updated: 'Now' }, ...d])
      setToast('Backend offline — kept as demo entry')
    } finally { setUploading(false) }
  }

  const flushPendingDelete = () => {
    if (!pendingDelete.current) return
    clearTimeout(pendingDelete.current.timer)
    const { doc } = pendingDelete.current
    pendingDelete.current = null
    if (live && !String(doc.id).startsWith('demo-') && !String(doc.id).startsWith('local-'))
      deleteProjectDocument(projectId, doc.id).catch(() => {})
  }

  const remove = (doc) => {
    flushPendingDelete()
    setPreview(null)
    setDocs((d) => {
      setLastDeleted({ doc, index: d.findIndex((x) => x.id === doc.id) })
      return d.filter((x) => x.id !== doc.id)
    })
    // Give Undo a window before the backend delete actually happens.
    pendingDelete.current = { doc, timer: setTimeout(() => { flushPendingDelete(); setLastDeleted(null) }, 6000) }
  }
  const undoDelete = () => {
    if (!lastDeleted) return
    clearTimeout(pendingDelete.current?.timer); pendingDelete.current = null
    setDocs((d) => {
      const next = [...d]
      next.splice(Math.min(lastDeleted.index, next.length), 0, lastDeleted.doc)
      return next
    })
    setLastDeleted(null); setToast('Restored')
  }

  const newFolder = async () => {
    const name = prompt('Folder name')
    if (!name) return
    try { await createProjectFolder(projectId, name); load() }
    catch { setFolders((f) => [...f, { id: 'demo-' + Date.now(), name }]); setToast('Demo folder added') }
  }

  const list = docs.filter((d) =>
    (filter === 'All' || d.type === filter || d.folder === filter) &&
    d.title.toLowerCase().includes(q.toLowerCase()))

  return (
    <>
      <div className="toolbar" style={{ marginTop: 0 }}>
        <span className={`pill ${live ? 'pill-ok' : 'pill-demo'}`}>{live ? 'Live RAG library' : 'Demo library'}</span>
        <TextInput name="library-search" placeholder="Search documents…" value={q}
          onChange={(e) => setQ(e.target.value)} aria-label="Search documents" />
        <input className="input" style={{ maxWidth: 200 }} value={projectId} aria-label="Project ID"
          onChange={(e) => setPid(e.target.value)} onBlur={() => { setProjectId(projectId); load(projectId) }} />
        <button className="btn btn-ghost btn-sm" onClick={newFolder}>New folder</button>
      </div>
      <div className="chips" style={{ marginTop: 0 }}>
        {FILTERS.map((f) => (
          <button key={f} className={`chip ${filter === f ? 'active' : ''}`} onClick={() => setFilter(f)}>{f}</button>
        ))}
        {folders.map((f) => <span className="chip" key={f.id}>📁 {f.name}</span>)}
      </div>

      <label className={`drop-zone ${drag ? 'drag' : ''}`} aria-busy={uploading}
        onDragOver={(e) => { e.preventDefault(); setDrag(true) }}
        onDragLeave={() => setDrag(false)}
        onDrop={(e) => { e.preventDefault(); setDrag(false); uploadFile(e.dataTransfer.files?.[0]) }}>
        {uploading ? (
          <Loader size="sm" label="Uploading document…" />
        ) : (
          <>
            <strong>Drop a document here, or click to upload</strong>
            <p className="muted small" style={{ margin: '.4rem 0 0' }}>
              Pitch decks, research, checklists — your cofounders cite these in answers.
              {!live && ' Backend offline: uploads stay as labelled demo entries.'}
            </p>
          </>
        )}
        <input type="file" hidden disabled={uploading} onChange={(e) => uploadFile(e.target.files?.[0])} />
      </label>

      <div className="bento stagger">
        <article className="card span-6 doc-card">
          <div className="doc-icon" aria-hidden>AI</div>
          <h3 style={{ margin: 0 }}>Generate: Full Idea Report</h3>
          <p className="muted small" style={{ margin: 0 }}>Verdict, market, competitors, legal, funding and roadmap for your saved idea.</p>
          <div className="doc-actions"><a className="btn btn-sm" href="#/app/report">Open report →</a></div>
        </article>
        <article className="card span-6 doc-card">
          <div className="doc-icon" aria-hidden>PPT</div>
          <h3 style={{ margin: 0 }}>Generate: Pitch deck outline</h3>
          <p className="muted small" style={{ margin: 0 }}>Ask Sana (Marketing &amp; Growth) for a slide-by-slide deck outline in chat.</p>
          <div className="doc-actions">
            <button className="btn btn-sm"
              onClick={() => openChat('sana', 'Draft a pitch deck outline for my startup — slide by slide, with the key line and proof point for each slide.')}>
              Ask Sana →
            </button>
          </div>
        </article>

        {list.map((d) => (
          <article className="card span-4 doc-card" key={d.id}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
              <div className="doc-icon" aria-hidden>{String(d.type || 'DOC').slice(0, 4)}</div>
              <span className="pill">{d.folder}</span>
            </div>
            <h3 style={{ margin: 0 }}>{d.title}</h3>
            <p className="muted small" style={{ margin: 0 }}>{d.type} · {String(d.updated).slice(0, 10) || '—'}</p>
            <div className="doc-actions">
              <button className="btn btn-ghost btn-sm" onClick={() => setPreview(d)}>Preview</button>
              <button className="btn btn-ghost btn-sm" onClick={() => remove(d)}>Delete</button>
            </div>
          </article>
        ))}
      </div>
      {!list.length && (
        <div style={{ marginTop: 'var(--space-2)' }}>
          <EmptyState title={docs.length ? 'Nothing matches' : 'Library is empty'}
            hint={docs.length ? 'Try a different search or filter.' : 'Upload a document to ground your cofounders’ answers.'} />
        </div>
      )}

      {lastDeleted && (
        <div className="toast glass" role="status" style={{ display: 'flex', gap: '.8rem', alignItems: 'center' }}>
          <span>Removed “{lastDeleted.doc.title}”</span>
          <button className="btn btn-sm" onClick={undoDelete}>Undo</button>
        </div>
      )}

      {preview && (
        <Modal title="Document preview" onClose={() => setPreview(null)}>
          <div className="doc-icon" aria-hidden style={{ marginBottom: '.8rem' }}>{String(preview.type || 'DOC').slice(0, 4)}</div>
          <h3 style={{ margin: '0 0 .4rem' }}>{preview.title}</h3>
          <p className="muted small">
            {preview.type} · {preview.folder} · {String(preview.updated).slice(0, 10) || '—'}
          </p>
          <p className="muted">
            {live
              ? 'Stored in your backend RAG library — cofounders can cite it in chat and reports.'
              : 'Demo entry — connect the backend to store and cite real documents.'}
          </p>
          <div style={{ display: 'flex', gap: '.6rem', flexWrap: 'wrap' }}>
            <button className="btn btn-ghost btn-sm" onClick={() => remove(preview)}>Delete</button>
            <button className="btn btn-sm" onClick={() => setPreview(null)}>Done</button>
          </div>
        </Modal>
      )}
      <Toast message={lastDeleted ? '' : toast} />
    </>
  )
}
