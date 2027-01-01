// Landing — short by design: hero, team/how, CTA. Do not expand to many sections.
// Motion: blur-text hero, rotating word, blossom airflow, floating glass proof
// chips with parallax, spotlight team cards, count-up stats, scroll reveals.
import { TEAM } from '../data/team.js'
import TeamCard from '../components/TeamCard.jsx'
import Petals from '../components/Petals.jsx'
import MagneticButton from '../components/MagneticButton.jsx'
import useReveal from '../hooks/useReveal.js'
import useCountUp from '../hooks/useCountUp.js'
import useParallax from '../hooks/useParallax.js'
import useRotatingWord from '../hooks/useRotatingWord.js'

const WORDS = ['founders', 'students', 'MSMEs']

function BlurWords({ text, start = 0 }) {
  return text.split(' ').map((w, i) => (
    <span key={i} className="blur-word" style={{ '--d': `${start + i * 90}ms` }}>{w}&nbsp;</span>
  ))
}

function Stat({ value, label }) {
  const [ref, shown] = useCountUp(value)
  return (
    <div className="hero-stat" ref={ref}>
      <p className="kpi-num grad-text grad-anim">{shown}</p>
      <span>{label}</span>
    </div>
  )
}

export default function Landing() {
  const word = useRotatingWord(WORDS)
  const heroRef = useParallax(1)
  const revealRef = useReveal()
  const parallax = (depth) => ({
    transform: `translate(calc(var(--px, 0) * ${depth}px), calc(var(--py, 0) * ${depth * 0.7}px))`,
  })

  return (
    <div ref={revealRef}>
      {/* ── Hero ─────────────────────────────────────────────── */}
      <section className="hero dot-grid grain" ref={heroRef}>
        <span className="orb" aria-hidden style={{ width: 340, height: 340, right: '-90px', top: '-110px', ...parallax(14) }} />
        <span className="orb" aria-hidden style={{ width: 220, height: 220, left: '-70px', bottom: '-60px', animationDelay: '2s', ...parallax(10) }} />
        <span className="bubble" aria-hidden style={{ width: 54, height: 54, left: '14%', top: '16%', ...parallax(22) }} />
        <span className="bubble" aria-hidden style={{ width: 34, height: 34, right: '16%', top: '58%', animationDelay: '1.6s', ...parallax(28) }} />
        <span className="bubble" aria-hidden style={{ width: 22, height: 22, left: '26%', bottom: '18%', animationDelay: '3s', ...parallax(34) }} />
        <Petals />

        <aside className="proof-chip glass right" style={parallax(16)} aria-hidden>
          <strong><span className="avatar avatar-sm">A</span> Ananya · Legal</strong>
          <p>Trademark checklist ready — 3 classes checked, awaiting your approval.</p>
          <span className="pill pill-ok" style={{ marginTop: '.6rem' }}><span className="pulse-dot" />Cited sources</span>
        </aside>
        <aside className="proof-chip glass left" style={parallax(12)} aria-hidden>
          <strong><span className="avatar avatar-sm">R</span> Rohan · Funding</strong>
          <p>2 schemes match your profile. Runway model updated for 14 months.</p>
          <span className="pill" style={{ marginTop: '.6rem' }}>Approval-gated</span>
        </aside>

        <div className="hero-inner">
          <span className="pill blur-word" style={{ '--d': '0ms' }}>
            <span className="pulse-dot" /> Your 7-member AI cofounder team
          </span>
          <h1 style={{ marginTop: '1.4rem' }}>
            <BlurWords text="A cofounder team for" start={120} />
            <br />
            <span className="rot-word grad-text grad-anim" key={word}>{word}</span>
            <BlurWords text="in India." start={520} />
          </h1>
          <p className="lead blur-word" style={{ '--d': '760ms' }}>
            Research, validation, legal checklists, funding and growth — one shared startup
            profile, cited outputs, and your approval before anything is published.
          </p>
          <div className="hero-ctas blur-word" style={{ '--d': '900ms' }}>
            <MagneticButton href="#/signup">Start free</MagneticButton>
            <a className="btn btn-ghost" href="#/app/dashboard">View dashboard</a>
          </div>
          <div className="hero-stats blur-word" style={{ '--d': '1040ms' }}>
            <Stat value={7} label="specialists on your team" />
            <Stat value={1} label="shared startup profile" />
            <Stat value={0} label="group chats, ever" />
          </div>
        </div>
      </section>

      {/* ── Team + how it works ──────────────────────────────── */}
      <section className="section wrap">
        <p className="eyebrow reveal">Meet your team</p>
        <h2 className="reveal" style={{ '--reveal-delay': '80ms' }}>Ask one specialist at a time,<br />like a real cofounder.</h2>
        <div className="grid grid-3 stagger" style={{ marginTop: '2rem' }}>
          {TEAM.map((m) => <TeamCard key={m.id} member={m} />)}
          <article className="card spotlight" style={{ display: 'grid', placeItems: 'center', textAlign: 'center', borderStyle: 'dashed' }}>
            <div>
              <h3>Your move</h3>
              <p className="muted small">Assign the first task and watch the team work.</p>
              <MagneticButton href="#/signup" className="btn-sm">Assign a task</MagneticButton>
            </div>
          </article>
        </div>

        <div className="grid grid-3" style={{ marginTop: '1.2rem' }}>
          {[
            ['01', 'Share your idea', 'Onboarding builds one shared startup profile every cofounder reads.'],
            ['02', 'Team researches', 'Agents return cited, structured outputs — evidence, not vibes.'],
            ['03', 'You approve', 'Nothing publishes, files or sends without your explicit approval.'],
          ].map(([n, t, d], i) => (
            <div className="card reveal" key={n} style={{ '--reveal-delay': `${i * 120}ms` }}>
              <p className="step-num grad-text">{n}</p>
              <h3 style={{ marginTop: '.5rem' }}>{t}</h3>
              <p className="muted">{d}</p>
            </div>
          ))}
        </div>
      </section>

      {/* ── CTA ──────────────────────────────────────────────── */}
      <section className="section wrap" style={{ paddingTop: 0 }}>
        <div className="glass cta-panel reveal dot-grid">
          <h2>Ready to <span className="grad-text grad-anim">launch?</span></h2>
          <p className="muted" style={{ maxWidth: 520, margin: '.6rem auto 1.6rem' }}>
            Start with validation. Bring evidence, not just an idea.
          </p>
          <MagneticButton href="#/signup">Create your workspace</MagneticButton>
        </div>
      </section>
    </div>
  )
}
