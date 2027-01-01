// Team — roster of the 7 cofounders: stats strip, search/filter, assign-task
// modal (saved locally), and the list of tasks you have assigned.
import { useState } from 'react'
import { TEAM, memberById } from '../data/team.js'
import { DEMO_APPROVALS } from '../data/demo.js'
import TeamCard from '../components/TeamCard.jsx'
import EmptyState from '../components/EmptyState.jsx'
import Modal from '../components/Modal.jsx'
import Toast from '../components/Toast.jsx'
import TextInput from '../components/TextInput.jsx'
import { store } from '../services/storage.js'

export default function Team() {
  const [q, setQ] = useState('')
  const [status, setStatus] = useState('All')
  const [assignTo, setAssignTo] = useState(null) // member id while modal open
  const [taskText, setTaskText] = useState('')
  const [tasks, setTasks] = useState(() => store.get('assignedTasks', []))
  const [toast, setToast] = useState('')

  const decisions = store.get('approvals', {})
  const stats = [
    [TEAM.length, 'Team members'],
    [TEAM.filter((m) => m.status === 'Working').length, 'Working now'],
    [TEAM.filter((m) => m.status === 'Ready').length, 'Ready'],
    [DEMO_APPROVALS.filter((a) => !decisions[a.id]).length, 'Approvals waiting (demo)'],
  ]
  const list = TEAM.filter((m) =>
    (status === 'All' || m.status === status) &&
    (m.name + m.role + m.skills.join(' ')).toLowerCase().includes(q.toLowerCase()))

  const openAssign = (member) => { setAssignTo(member?.id || TEAM[0].id); setTaskText('') }
  const saveTask = (e) => {
    e.preventDefault()
    const text = taskText.trim()
    if (!text || !assignTo) return
    const next = [{ id: Date.now(), memberId: assignTo, text, at: new Date().toISOString() }, ...tasks]
    setTasks(next); store.set('assignedTasks', next)
    setToast(`Task assigned to ${memberById(assignTo).name} — saved on this device.`)
    setAssignTo(null)
  }
  const removeTask = (id) => {
    const next = tasks.filter((t) => t.id !== id)
    setTasks(next); store.set('assignedTasks', next)
  }

  return (
    <>
      <div className="stat-strip stagger">
        {stats.map(([num, label]) => (
          <div className="card stat-tile" key={label}><b>{num}</b><span>{label}</span></div>
        ))}
      </div>

      <div className="toolbar">
        <TextInput name="team-search" placeholder="Search team…" value={q}
          onChange={(e) => setQ(e.target.value)} aria-label="Search team" />
        {['All', 'Ready', 'Working', 'Waiting approval'].map((s) => (
          <button key={s} className={`chip ${status === s ? 'active' : ''}`} onClick={() => setStatus(s)}>{s}</button>
        ))}
        <span style={{ flex: 1 }} />
        <button className="btn btn-sm" onClick={() => openAssign(null)}>+ Assign a task</button>
      </div>

      {list.length
        ? <div className="grid grid-3 stagger">
            {list.map((m) => <TeamCard key={m.id} member={m} onAssign={openAssign} />)}
          </div>
        : <EmptyState title="No one matches" hint="Try a different search or filter." />}

      <section className="card" style={{ marginTop: 'var(--space-2)' }}>
        <div className="card-head"><h3>Tasks you assigned</h3><span className="pill">{tasks.length}</span></div>
        {tasks.length ? (
          <ul className="mini-list">
            {tasks.map((t) => {
              const m = memberById(t.memberId)
              return (
                <li key={t.id}>
                  <span className="avatar avatar-sm" aria-hidden>{m.name[0]}</span>
                  <span style={{ flex: 1 }}><strong>{m.name}</strong> — {t.text}
                    <span className="muted small"> · {new Date(t.at).toLocaleDateString()}</span></span>
                  <a className="btn btn-ghost btn-sm" href={`#/app/chat?member=${m.id}`}>Chat</a>
                  <button className="btn btn-ghost btn-sm" onClick={() => removeTask(t.id)}>Remove</button>
                </li>
              )
            })}
          </ul>
        ) : <p className="muted" style={{ margin: 0 }}>Nothing assigned yet. Use “Assign task” on any cofounder — tasks are saved on this device.</p>}
      </section>

      {assignTo && (
        <Modal title="Assign a task" onClose={() => setAssignTo(null)}>
          <form onSubmit={saveTask}>
            <label className="field"><span>Cofounder</span>
              <select className="input" value={assignTo} onChange={(e) => setAssignTo(e.target.value)}>
                {TEAM.map((m) => <option key={m.id} value={m.id}>{m.name} · {m.role}</option>)}
              </select>
            </label>
            <label className="field"><span>Task</span>
              <textarea className="input" rows="3" autoFocus value={taskText}
                onChange={(e) => setTaskText(e.target.value)}
                placeholder={`e.g. ${memberById(assignTo).quick}`} />
            </label>
            <div style={{ display: 'flex', gap: '.6rem', flexWrap: 'wrap' }}>
              <button className="btn btn-sm" type="submit" disabled={!taskText.trim()}>
                Assign to {memberById(assignTo).name}
              </button>
              <button className="btn btn-ghost btn-sm" type="button" onClick={() => setAssignTo(null)}>Cancel</button>
            </div>
          </form>
        </Modal>
      )}
      <Toast message={toast} />
    </>
  )
}
