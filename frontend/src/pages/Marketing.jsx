// Marketing.jsx — Sana · Marketing & Growth: LinkedIn post generator,
// approval queue and 7-day calendar. Dummy mode until LinkedIn is connected
// via official OAuth token in Vercel env (never password, never chat).
import { useEffect, useState } from 'react'
import PostCard from '../components/marketing/PostCard.jsx'
import QueueList from '../components/marketing/QueueList.jsx'
import CalendarStrip from '../components/marketing/CalendarStrip.jsx'
import { getProfile } from '../services/profile.js'
import {
  generateLinkedInPost, marketingApprove, marketingCalendar, marketingDelete,
  marketingPublish, marketingQueue, marketingQueueAdd, marketingStatus,
} from '../services/api.js'

const GOALS = ['awareness', 'engagement', 'leads', 'hiring', 'launch']
const TONES = ['founder', 'educational', 'bold', 'warm', 'professional']

function localVariants(profile, topic) {
  const subject = topic || profile.pitch
  const tags = '#BuildInPublic #StartupsIndia #FounderLife'
  const mk = (kind, body) => ({ kind, body, hashtags: [], char_count: body.length,
    best_time_ist: 'Tue–Thu, 8:00–9:00 AM IST' })
  return [
    mk('story', `I almost didn't start ${profile.name}. Here's what changed my mind.\n\n${profile.problem}\n\nSo we built: ${profile.solution}\n\nFollow along — I share what we learn every week.\n\n${tags}`),
    mk('educational', `3 things I learned about ${subject}:\n\n1. Talk to users before you build.\n2. Serve one specific audience first: ${profile.customer}.\n3. Ship small, iterate weekly.\n\nWhat would you add?\n\n${tags}`),
    mk('announcement', `Excited to share: ${subject} 🚀\n\n${profile.name} — ${profile.pitch}\n\nTry it and tell me what breaks first.\n\n${tags}`),
  ]
}

export default function Marketing() {
  const profile = getProfile()
  const [topic, setTopic] = useState('')
  const [goal, setGoal] = useState('awareness')
  const [tone, setTone] = useState('founder')
  const [audience, setAudience] = useState('founders and students in India')
  const [useProfile, setUseProfile] = useState(true)
  const [autoApprove, setAutoApprove] = useState(false)
  const [variants, setVariants] = useState([])
  const [queue, setQueue] = useState([])
  const [calendar, setCalendar] = useState([])
  const [mode, setMode] = useState('dummy')
  const [note, setNote] = useState('')
  const [busy, setBusy] = useState(false)
  const [toast, setToast] = useState('')

  const refreshQueue = () => marketingQueue().then(setQueue).catch(() => {})
  useEffect(() => {
    marketingStatus().then((s) => setMode(s.mode)).catch(() => setMode('dummy'))
    marketingCalendar(profile.name).then(setCalendar).catch(() => {})
    refreshQueue()
  }, []) // eslint-disable-line

  const say = (msg) => { setToast(msg); setTimeout(() => setToast(''), 4200) }

  async function generate() {
    setBusy(true)
    try {
      const res = await generateLinkedInPost({ topic, goal, tone, audience,
        use_profile: useProfile, profile })
      setVariants(res.variants); setNote(res.note || '')
    } catch {
      setVariants(localVariants(profile, topic))
      setNote('Demo fallback — backend offline, generated locally.')
    } finally { setBusy(false) }
  }

  async function addToQueue(body, scheduledFor) {
    setBusy(true)
    try {
      await marketingQueueAdd({ body, scheduled_for: scheduledFor, auto_approve: autoApprove })
      say(scheduledFor ? 'Scheduled — approve it in the queue to auto-post.' : 'Added to queue.')
      refreshQueue()
    } catch { say('Backend offline — queue needs the API.') } finally { setBusy(false) }
  }

  async function publishNow(body) {
    setBusy(true)
    try {
      const item = await marketingQueueAdd({ body, scheduled_for: null, auto_approve: true })
      const res = await marketingPublish(item.id)
      say(res.mode === 'dummy'
        ? `Dummy publish done (${res.linkedin_post_id}). Connect LinkedIn to post for real.`
        : 'Posted to LinkedIn 🎉')
      refreshQueue()
    } catch (e) { say(e.message || 'Publish failed.') } finally { setBusy(false) }
  }

  return (
    <div className="page marketing-page">
      <header className="page-head">
        <h1>Marketing · Sana</h1>
        <p className="muted">LinkedIn posts generated from your startup profile, approved by you,
          posted automatically. <span className="pill">{mode === 'live' ? 'LinkedIn connected' : 'Dummy mode — safe to test'}</span></p>
      </header>

      <section className="card glass composer">
        <label>Topic<input value={topic} onChange={(e) => setTopic(e.target.value)}
          placeholder="e.g. launching our pilot in 3 colleges" /></label>
        <div className="composer-row">
          <label>Goal<select value={goal} onChange={(e) => setGoal(e.target.value)}>
            {GOALS.map((g) => <option key={g}>{g}</option>)}</select></label>
          <label>Tone<select value={tone} onChange={(e) => setTone(e.target.value)}>
            {TONES.map((t) => <option key={t}>{t}</option>)}</select></label>
          <label>Audience<input value={audience} onChange={(e) => setAudience(e.target.value)} /></label>
        </div>
        <div className="composer-row">
          <label className="check"><input type="checkbox" checked={useProfile}
            onChange={(e) => setUseProfile(e.target.checked)} /> Use my startup profile ({profile.name})</label>
          <label className="check"><input type="checkbox" checked={autoApprove}
            onChange={(e) => setAutoApprove(e.target.checked)} /> Auto-approve queued posts</label>
          <button className="btn btn-primary" disabled={busy} onClick={generate}>
            {busy ? 'Sana is writing…' : 'Generate 3 posts'}</button>
        </div>
        {note && <p className="muted small">{note}</p>}
      </section>

      {variants.length > 0 && (
        <section className="li-grid">
          {variants.map((v) => (
            <PostCard key={v.kind} variant={v} profile={profile} busy={busy}
              onQueue={addToQueue} onPublishNow={publishNow} />
          ))}
        </section>
      )}

      <section>
        <h2>7-day content calendar</h2>
        <CalendarStrip ideas={calendar} onPick={(d) => setTopic(d.hook)} />
      </section>

      <section>
        <h2>Approval queue</h2>
        <p className="muted small">Nothing posts without your approval
          {autoApprove ? ' (auto-approve is ON)' : ''}. Scheduled approved posts publish on queue check.</p>
        <QueueList items={queue} mode={mode}
          onApprove={async (id) => { await marketingApprove(id); refreshQueue() }}
          onPublish={async (id) => { const r = await marketingPublish(id); say(r.message); refreshQueue() }}
          onDelete={async (id) => { await marketingDelete(id); refreshQueue() }} />
      </section>
      {toast && <div className="toast" role="status">{toast}</div>}
    </div>
  )
}
