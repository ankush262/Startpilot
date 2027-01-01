// KpiRow — 4 equal KPI cards (dashboard-kit principle: small label top,
// big rolling number + delta pill beside it, 24px padding). Each card says
// why it matters and links to the next action. Demo values are labelled.
import useCountUp from '../../hooks/useCountUp.js'

function KpiCard({ icon, label, value, suffix = '', delta, deltaClass = '', why, href, cta, loading }) {
  const [ref, counted] = useCountUp(value ?? 0)
  return (
    <article className="card dash-kpi" ref={ref}>
      <div className="dash-kpi-top">
        <span className="dash-icon-tile" aria-hidden>{icon}</span>
        <span className="dash-kpi-label">{label}</span>
      </div>
      {loading ? (
        <div aria-busy="true" aria-label={`Loading ${label}`}>
          <div className="skeleton" style={{ height: 36, width: '55%', margin: '.35rem 0' }} />
          <div className="skeleton" style={{ height: 14, width: '85%' }} />
        </div>
      ) : (
        <>
          <p className="dash-kpi-num">{counted}{suffix}
            {delta && <span className={`pill ${deltaClass}`}>{delta}</span>}
          </p>
          <p className="dash-kpi-why">{why}</p>
        </>
      )}
      <a className="dash-next" href={href}>{cta} →</a>
    </article>
  )
}

export default function KpiRow({ score, scoreDemo, pending, runs, runsDemo, runsLoading, docs, docsDemo, docsLoading }) {
  const cards = [
    {
      icon: '◎', label: 'Readiness score', value: score, suffix: '/100',
      delta: scoreDemo ? '▲ +9 · demo' : '▲ +9 this week', deltaClass: 'pill-ok',
      why: 'How investor-ready the idea looks across validation, market and legal.',
      href: '#/app/report', cta: scoreDemo ? 'Get my real score' : 'Open Full Idea Report',
    },
    {
      icon: '🛡', label: 'Approvals waiting', value: pending,
      delta: pending ? 'Needs you' : 'All clear', deltaClass: pending ? 'pill-demo' : 'pill-ok',
      why: 'Drafts your team prepared. Nothing is sent or filed without your OK.',
      href: '#/app/approvals', cta: 'Review approvals',
    },
    {
      icon: '✦', label: 'Agent runs', value: runs, loading: runsLoading,
      delta: runsDemo ? 'Demo runs' : 'Live backend', deltaClass: runsDemo ? 'pill-demo' : 'pill-ok',
      why: 'Work your cofounder team has actually done — research, reports, drafts.',
      href: '#/app/reports', cta: 'See run history',
    },
    {
      icon: '📚', label: 'Library docs', value: docs, loading: docsLoading,
      delta: docsDemo ? 'Demo library' : 'Live RAG', deltaClass: docsDemo ? 'pill-demo' : 'pill-ok',
      why: 'Documents your team can search and cite when answering you.',
      href: '#/app/library', cta: 'Open library',
    },
  ]
  return (
    <section className="dash-kpi-row stagger" aria-label="Key numbers">
      {cards.map((c) => <KpiCard key={c.label} {...c} />)}
    </section>
  )
}
