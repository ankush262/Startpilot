// PostCard — LinkedIn-style preview + edit + queue actions for one variant.
import { useState } from 'react'

export default function PostCard({ variant, profile, onQueue, onPublishNow, busy }) {
  const [body, setBody] = useState(variant.body)
  const [when, setWhen] = useState('')
  return (
    <article className="card li-card reveal in">
      <header className="li-head">
        <span className="avatar" aria-hidden>{(profile?.name || 'S')[0]}</span>
        <div>
          <strong>{profile?.name || 'Your startup'}</strong>
          <p className="muted small">{profile?.pitch || 'Founder · building in public'} · Now</p>
        </div>
        <span className="pill">{variant.kind}</span>
      </header>
      <textarea className="li-body" value={body} rows={10} maxLength={3000}
        onChange={(e) => setBody(e.target.value)} aria-label={`${variant.kind} post text`} />
      <p className="muted small">{body.length}/3000 chars · Best time: {variant.best_time_ist}</p>
      <div className="li-actions">
        <button className="btn btn-ghost btn-sm" onClick={() => navigator.clipboard?.writeText(body)}>Copy</button>
        <input type="datetime-local" value={when} onChange={(e) => setWhen(e.target.value)}
          aria-label="Schedule date and time" />
        <button className="btn btn-ghost btn-sm" disabled={busy}
          onClick={() => onQueue(body, when ? new Date(when).toISOString() : null)}>
          {when ? 'Schedule' : 'Add to queue'}
        </button>
        <button className="btn btn-primary btn-sm" disabled={busy}
          onClick={() => onPublishNow(body)}>Approve &amp; post now</button>
      </div>
    </article>
  )
}
