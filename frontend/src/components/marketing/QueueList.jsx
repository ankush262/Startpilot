// QueueList — drafts/scheduled/approved/published with approval gate actions.
export default function QueueList({ items, onApprove, onPublish, onDelete, mode }) {
  if (!items.length) return <p className="muted">Queue is empty — generate a post and add it here.</p>
  return (
    <ul className="queue-list">
      {items.map((it) => (
        <li key={it.id} className="card queue-item">
          <div className="queue-meta">
            <span className={`pill status-${it.status}`}>{it.status}</span>
            {it.mode && <span className="pill">{it.mode === 'dummy' ? 'dummy publish' : 'live'}</span>}
            {it.scheduled_for && <span className="muted small">
              {new Date(it.scheduled_for).toLocaleString('en-IN')}</span>}
          </div>
          <p className="queue-body">{it.body.slice(0, 220)}{it.body.length > 220 ? '…' : ''}</p>
          {it.linkedin_post_id && <p className="muted small">Post ID: {it.linkedin_post_id}</p>}
          <div className="li-actions">
            {it.status !== 'published' && it.status !== 'approved' &&
              <button className="btn btn-ghost btn-sm" onClick={() => onApprove(it.id)}>Approve</button>}
            {it.status === 'approved' &&
              <button className="btn btn-primary btn-sm" onClick={() => onPublish(it.id)}>
                Post now{mode === 'dummy' ? ' (dummy)' : ''}</button>}
            <button className="btn btn-ghost btn-sm" onClick={() => onDelete(it.id)}>Delete</button>
          </div>
        </li>
      ))}
    </ul>
  )
}
