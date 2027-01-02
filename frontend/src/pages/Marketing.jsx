// Marketing.jsx — Sana · Marketing & Growth: LinkedIn post generator,
// approval queue and 7-day calendar. Dummy mode until LinkedIn is connected
// via official OAuth token in Vercel env (never password, never chat).
import { useEffect, useState } from 'react'
import PostCard from '../components/marketing/PostCard.jsx'
import QueueList from '../components/marketing/QueueList.jsx'
import Feedback from '../components/Feedback.jsx'
import Provenance from '../components/Provenance.jsx'
import { store } from '../services/storage.js'
import SocialFeed from '../components/SocialFeed.jsx'
import CalendarStrip from '../components/marketing/CalendarStrip.jsx'
import Loader from '../components/Loader.jsx'
import TextInput from '../components/TextInput.jsx'
import { getProfile, getDemoResearch } from '../services/profile.js'
import { localTopics } from '../data/demoResearch.js'
import {
  generateLinkedInPost, marketingApprove, marketingCalendar, marketingDelete,
  marketingPublish, marketingQueue, marketingQueueAdd, marketingStatus, marketingTopics,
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
  const [busyLabel, setBusyLabel] = useState('Sana is working…')
  const [toast, setToast] = useState('')
  const [topics, setTopics] = useState([])
  const [topicsBusy, setTopicsBusy] = useState(false)
  const [selectedTopic, setSelectedTopic] = useState(null)
  const [perf,setPerf]=useState(()=>store.get('postPerformance',[]))
  const [perfForm,setPerfForm]=useState({topic:'',likes:0,comments:0,leads:0})
  const bestTopic=[...perf].sort((a,b)=>(b.likes+b.comments*3+b.leads*10)-(a.likes+a.comments*3+a.leads*10))[0]

  // Auto topics: derived from the saved idea (+ demo/report findings) on load.
  async function loadTopics(autoFill = true) {
    setTopicsBusy(true)
    const findings = [...(getDemoResearch()?.findings || []), ...((store.get('lastSocial',null)?.trending_topics||[]).map(t=>`Trending discussion: ${t}`))]
    const payloadProfile = { ...profile, revenue_model: profile.revenueModel,
      funding_need: profile.fundingNeed }
    try {
      const res = await marketingTopics({ profile: payloadProfile, findings })
      setTopics(res.topics)
      if (autoFill && res.topics[0]) pickTopic(res.topics[0], false)
    } catch {
      const local = localTopics(profile, findings)
      setTopics(local)
      if (autoFill && local[0]) pickTopic(local[0], false)
    } finally { setTopicsBusy(false) }
  }
  function pickTopic(t, announce = true) {
    setSelectedTopic(t); setTopic(t.title); setGoal(t.goal || 'awareness')
    if (announce) say(`Topic set: ${t.title}`)
  }

  const refreshQueue = () => marketingQueue().then(setQueue).catch(() => {})
  useEffect(() => {
    marketingStatus().then((s) => setMode(s.mode)).catch(() => setMode('dummy'))
    marketingCalendar(profile.name).then(setCalendar).catch(() => {})
    loadTopics()
    refreshQueue()
  }, []) // eslint-disable-line

  const say = (msg) => { setToast(msg); setTimeout(() => setToast(''), 4200) }

  async function generate() {
    setBusyLabel('Sana is writing your LinkedIn posts…'); setBusy(true)
    try {
      const res = await generateLinkedInPost({ topic: selectedTopic ? `${topic} — ${selectedTopic.angle}` : topic, goal, tone, audience,
        use_profile: useProfile, profile })
      setVariants(res.variants); setNote(res.note || '')
    } catch {
      setVariants(localVariants(profile, topic))
      setNote('Demo fallback — backend offline, generated locally.')
    } finally { setBusy(false) }
  }

  async function addToQueue(body, scheduledFor) {
    setBusyLabel('Adding to your approval queue…'); setBusy(true)
    try {
      await marketingQueueAdd({ body, scheduled_for: scheduledFor, auto_approve: autoApprove })
      say(scheduledFor ? 'Scheduled — approve it in the queue to auto-post.' : 'Added to queue.')
      refreshQueue()
    } catch { say('Backend offline — queue needs the API.') } finally { setBusy(false) }
  }

  async function publishNow(body) {
    setBusyLabel('Publishing your post…'); setBusy(true)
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

      <section className="card glass topics-card">
        <div className="topics-head">
          <div>
            <h2 style={{ margin: 0 }}>Auto topics for {profile.name}</h2>
            <p className="muted small" style={{ margin: '.3rem 0 0' }}>
              Sana derived these from your idea{profile.isDemo ? ' + demo research' : ''} automatically —
              tap one and it fills the composer. No need to think of a topic.
            </p>
          </div>
          <button className="btn btn-ghost btn-sm" disabled={topicsBusy} onClick={() => loadTopics(false)}>
            {topicsBusy ? 'Thinking…' : '↻ Refresh topics'}</button>
        </div>
        <div className="topic-grid stagger">
          {topics.map((t) => (
            <button key={t.title} type="button"
              className={`topic-chip${selectedTopic?.title === t.title ? ' active' : ''}`}
              onClick={() => pickTopic(t)}>
              <span className="tag">{t.category}</span>
              <strong>{t.title}</strong>
              <span className="muted small">{t.hook}</span>
              <span className="muted small">{t.format} · goal: {t.goal}</span>
            </button>
          ))}
          {!topics.length && (topicsBusy
            ? <Loader size="sm" label="Sana is deriving topics from your idea…" />
            : <p className="muted small">Sana is deriving topics from your idea…</p>)}
        </div>
      </section>

      <section className="card glass composer">
        <label>Topic<TextInput fullWidth name="topic" value={topic} onChange={(e) => setTopic(e.target.value)}
          placeholder="Auto-filled from your idea topics above — edit if you like" /></label>
        <div className="composer-row">
          <label>Goal<select value={goal} onChange={(e) => setGoal(e.target.value)}>
            {GOALS.map((g) => <option key={g}>{g}</option>)}</select></label>
          <label>Tone<select value={tone} onChange={(e) => setTone(e.target.value)}>
            {TONES.map((t) => <option key={t}>{t}</option>)}</select></label>
          <label>Audience<TextInput fullWidth name="audience" value={audience} onChange={(e) => setAudience(e.target.value)}
            placeholder="Type here..." /></label>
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

      {busy && (
        <section className="card glass" aria-label="Sana is working">
          <Loader label={busyLabel} />
        </section>
      )}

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
      <section className="card glass"><h2>Post performance — Sana learns</h2>
        <p className="muted small">Enter real results after posting. Sana ranks topics by likes + comments×3 + leads×10.</p>
        {bestTopic&&<p><strong>Best topic so far:</strong> {bestTopic.topic} ({bestTopic.likes} likes, {bestTopic.comments} comments, {bestTopic.leads} leads)</p>}
        <div className="composer-row">
          <input className="input" placeholder="Post topic" value={perfForm.topic} onChange={e=>setPerfForm({...perfForm,topic:e.target.value})}/>
          {['likes','comments','leads'].map(k=><label key={k}>{k}<input className="input" type="number" min="0" value={perfForm[k]} onChange={e=>setPerfForm({...perfForm,[k]:Number(e.target.value)||0})}/></label>)}
          <button className="btn btn-sm" onClick={()=>{if(!perfForm.topic.trim())return;const n=[perfForm,...perf];setPerf(n);store.set('postPerformance',n);say('Performance saved — Sana will favour this angle.')}}>Save performance</button>
        </div>
        <ul className="mini-list">{perf.slice(0,5).map((x,i)=><li key={i}>{x.topic} — {x.likes} likes · {x.comments} comments · {x.leads} leads</li>)}</ul>
      </section>
      <Feedback teammate="Sana" context={selectedTopic?.title||topic}/>
      <SocialFeed compact />
      {toast && <div className="toast" role="status">{toast}</div>}
    </div>
  )
}
