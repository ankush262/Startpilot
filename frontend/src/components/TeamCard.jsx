// TeamCard — one cofounder, spotlight hover. Data comes from data/team.js.
// Ask -> 1:1 chat. Members with a workspace (Aarav -> Research) get an
// "Open workspace" primary action. Optional onAssign adds "Assign task".
import { useEffect, useRef, useState } from 'react'
import StatusPill from './StatusPill.jsx'

export default function TeamCard({ member, onAssign }) {
  const ref = useRef(null)
  const [width, setWidth] = useState(0) // animate progress in on mount
  useEffect(() => {
    const id = requestAnimationFrame(() => setWidth(member.progress))
    return () => cancelAnimationFrame(id)
  }, [member.progress])
  const onMove = (e) => {
    const el = ref.current; if (!el) return
    const r = el.getBoundingClientRect()
    el.style.setProperty('--mx', `${((e.clientX - r.left) / r.width) * 100}%`)
    el.style.setProperty('--my', `${((e.clientY - r.top) / r.height) * 100}%`)
  }
  return (
    <article className="card spotlight" ref={ref} onPointerMove={onMove}>
      <div style={{ display: 'flex', gap: '.9rem', alignItems: 'center' }}>
        <div className="avatar" aria-hidden>{member.name[0]}</div>
        <div style={{ flex: 1, minWidth: 0 }}>
          <strong>{member.name}</strong>
          <div className="muted small">{member.role}</div>
        </div>
        <StatusPill status={member.status} />
      </div>
      <p className="small" style={{ minHeight: '2.6em' }}>{member.task}</p>
      <div className="progress" role="progressbar" aria-valuenow={member.progress} aria-valuemin="0" aria-valuemax="100"
        aria-label={`${member.name} progress ${member.progress}%`}>
        <i style={{ width: `${width}%`, transition: 'width 1s var(--ease-out, ease)' }} />
      </div>
      <div style={{ display: 'flex', gap: '.4rem', flexWrap: 'wrap', margin: '.85rem 0 1rem' }}>
        {member.skills.map((s) => <span className="tag" key={s}>{s}</span>)}
      </div>
      <div style={{ display: 'flex', gap: '.5rem', flexWrap: 'wrap' }}>
        {member.workspace && (
          <a className="btn btn-sm" href={`#/app/${member.workspace}`}>Open workspace</a>
        )}
        <a className={`btn btn-sm${member.workspace ? ' btn-ghost' : ''}`}
          href={`#/app/chat?member=${member.id}`}>Ask {member.name}</a>
        {onAssign && (
          <button className="btn btn-ghost btn-sm" onClick={() => onAssign(member)}>
            Assign task
          </button>
        )}
      </div>
    </article>
  )
}
