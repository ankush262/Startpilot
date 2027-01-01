// IdeaForm — "Enter your idea" once. Saves the shared startup profile that
// every cofounder, chat and report uses automatically.
import { useState } from 'react'
import { PROFILE_FIELDS, STAGES, getProfile, saveProfile } from '../services/profile.js'
import Toast from './Toast.jsx'

export default function IdeaForm({ onSaved, compact = false }) {
  const [form, setForm] = useState(() => getProfile())
  const [error, setError] = useState('')
  const [toast, setToast] = useState('')
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value })

  const submit = (e) => {
    e.preventDefault()
    for (const k of ['name', 'pitch', 'problem', 'solution', 'customer']) {
      if (!String(form[k] || '').trim()) { setError('Please fill the starred fields — your team needs them to give a real report.'); return }
    }
    setError('')
    const saved = saveProfile(form)
    setToast('Idea saved — your whole team now works on this profile.')
    onSaved?.(saved)
  }

  return (
    <form onSubmit={submit} noValidate>
      {form.isDemo && (
        <p className="pill pill-demo" style={{ marginBottom: '.8rem' }}>
          Prefilled demo idea (CampusKart) — replace it with yours
        </p>
      )}
      <div className="grid" style={{ gridTemplateColumns: compact ? '1fr' : 'repeat(auto-fit,minmax(260px,1fr))', gap: '0 1.2rem' }}>
        {PROFILE_FIELDS.map(([key, label, type, placeholder]) => (
          <label className="field" key={key}
            style={type === 'textarea' && !compact ? { gridColumn: '1 / -1' } : undefined}>
            <span>{label}</span>
            {type === 'textarea' ? (
              <textarea className="input" rows="3" value={form[key] || ''} onChange={set(key)} placeholder={placeholder} />
            ) : type === 'select' ? (
              <select className="input" value={form[key] || STAGES[1]} onChange={set(key)}>
                {STAGES.map((s) => <option key={s}>{s}</option>)}
              </select>
            ) : (
              <input className="input" value={form[key] || ''} onChange={set(key)} placeholder={placeholder} />
            )}
          </label>
        ))}
      </div>
      {error && <p className="error" role="alert">{error}</p>}
      <div style={{ display: 'flex', gap: '.7rem', flexWrap: 'wrap', marginTop: '.6rem' }}>
        <button className="btn" type="submit">Save my idea</button>
        <a className="btn btn-ghost" href="#/app/report">Get full detail report →</a>
      </div>
      <Toast message={toast} />
    </form>
  )
}
