// planning.js — Kabir result handling: normalise backend plan, seeded demo
// plan (labelled), persistence for Dashboard/Report, Markdown export.
import { store } from './storage.js'
const arr = (v) => (Array.isArray(v) ? v : [])

export function normalizePlan(report, profile) {
  return { ...report, isDemo: false, label: 'Live backend plan run', ideaName: profile.name,
    mvp_scope: report.mvp_scope || {}, features: arr(report.features),
    roadmap: arr(report.roadmap), sprints: arr(report.sprints), task_board: arr(report.task_board),
    metrics: arr(report.metrics), risks: arr(report.risks), next_actions: arr(report.next_actions) }
}

export function demoPlan(profile, demo) {
  if (!demo) return null
  const F = (name, priority, impact, effort, description) => ({ name, priority, impact, effort, description, owner: 'Kabir', acceptance: '' })
  const features = [
    F('Student-ID verified onboarding', 'must', 5, 2, 'College email/ID check — the trust wedge.'),
    F('List / browse / rent flow', 'must', 5, 4, 'One happy path: list item, request, in-campus pickup.'),
    F('Commission payment step', 'must', 5, 3, 'UPI payment on completed pickup — proof of willingness to pay.'),
    F('Concierge admin board', 'must', 4, 2, 'Founder resolves disputes and no-shows manually.'),
    F('Pickup-point scheduling', 'should', 4, 2, 'Fixed campus pickup slots reduce coordination chaos.'),
    F('Search & category filters', 'should', 3, 3, 'Books, gadgets, hostel essentials by semester.'),
    F('Ratings after pickup', 'could', 3, 2, 'Trust loop for repeat transactions.'),
    F('Native apps', 'wont', 2, 5, 'Responsive web first.'),
  ]
  return {
    isDemo: true, label: 'Demo plan — seeded CampusKart for testing', ideaName: profile.name,
    source: 'demo', focus: 'full', confidence: 0.5,
    product_vision: `${profile.name}: verified in-campus exchange so students stop re-buying one-semester essentials. First win: one Pune campus with paid, repeat transactions.`,
    north_star: 'Weekly completed paid pickups on pilot campuses',
    mvp_scope: { must: features.filter(f => f.priority === 'must').map(f => f.name),
      should: features.filter(f => f.priority === 'should').map(f => f.name),
      could: features.filter(f => f.priority === 'could').map(f => f.name),
      wont: features.filter(f => f.priority === 'wont').map(f => f.name) },
    features,
    user_stories: ['As a hostel student, I list my kettle in 1 minute before semester ends.',
      'As a buyer, I see verified seller + pickup point before paying.',
      'As founder, I see every disputed pickup in one board.'],
    screens: ['Landing + pilot CTA', 'Student-ID onboarding', 'Browse/list', 'Request + pickup slot', 'UPI payment', 'Admin board'],
    tech_stack: ['React + Vite responsive web', 'FastAPI backend', 'PostgreSQL', 'Razorpay/UPI pilot payments', 'Vercel free hosting'],
    architecture: ['Modular monolith: auth, listings, orders, payments, admin modules.', 'Approval gates for external messages/payments.', 'Audit log on every transaction state change.'],
    database_entities: ['users', 'listings', 'orders', 'payments', 'reviews', 'pickup_slots', 'events'],
    api_list: ['POST /auth/otp', 'POST/GET /listings', 'POST /orders/{id}/pay', 'GET /admin/queue', 'GET /metrics/weekly'],
    roadmap: [
      { horizon: '30 days', title: 'One-campus paid pilot', goal: '10 sellers, first paid pickups.', milestones: ['Week 1 landing + onboarding', 'Week 2 list/request/pickup', 'Weeks 3-4 concierge pilot'], exit_gate: '>=3 paid pickups, else pivot wedge.' },
      { horizon: '60 days', title: 'Repeatability', goal: 'Self-serve happy path + ratings.', milestones: ['Pickup scheduling', 'Ratings + referral', 'Second hostel block'], exit_gate: 'Weekly paid pickups growing 3 weeks.' },
      { horizon: '90 days', title: 'Scale or narrow', goal: 'Unit economics decide.', milestones: ['Pricing test v2', 'CAC by campus channel', 'Roadmap v2 from evidence'], exit_gate: 'Positive contribution per pickup or narrow.' },
    ],
    sprints: ['Landing + onboarding', 'List/request flow', 'Pickup + UPI payment', 'Pilot launch + fixes']
      .map((theme, i) => ({ week: `Week ${i + 1}`, theme, tasks: [`Ship ${theme.toLowerCase()}`, 'Talk to 5 students', 'Update KPI sheet'], demo: `Demo to 3 pilot students` })),
    task_board: [
      { title: 'Interview 10 hostel students', column: 'doing', owner: 'Founder', priority: 'P0' },
      { title: 'Landing with price + pilot CTA', column: 'todo', owner: 'Kabir', priority: 'P0' },
      { title: 'Verified onboarding', column: 'todo', owner: 'Kabir', priority: 'P0' },
      { title: 'Demo idea + research seeded', column: 'done', owner: 'Team', priority: 'P0' },
    ],
    risks: ['Students will not pay when WhatsApp groups are free (riskiest assumption).', 'Trust/safety incident in early pickups.', 'Semester timing: demand spikes only at term start/end.'],
    dependencies: ['Meera experiment gate', 'Campus pilot owner permission', 'Payment KYC'],
    metrics: [
      { name: 'Weekly paid pickups', target: 'Grow 3 weeks by day 60', why: 'North star', cadence: 'weekly' },
      { name: 'Listings per campus', target: '50 live listings pilot', why: 'Supply density', cadence: 'weekly' },
      { name: 'Repeat rate', target: '>=30% second transaction (estimate)', why: 'Retention', cadence: 'monthly' },
    ],
    next_actions: demo.tasks || [], unknowns: ['Willingness to pay vs free groups — pilot decides.'],
    note: 'Demo plan — seeded for testing. Estimates labelled; verify with pilot evidence.',
  }
}

export function saveLastPlan(result) { if (result) store.set('lastPlan', result) }
export const getLastPlan = (ideaName) => {
  const s = store.get('lastPlan', null)
  return s && s.ideaName === ideaName ? s : null
}

export function planToMarkdown(r, profile) {
  const L = [`# Kabir plan — ${profile.name}`, '', r.product_vision, '', `North star: ${r.north_star}`, '',
    '## MVP scope']
  for (const k of ['must', 'should', 'could', 'wont'])
    L.push(`- **${k}**: ${(r.mvp_scope[k] || []).join(', ') || '—'}`)
  L.push('', '## Features (impact/effort estimates)',
    ...r.features.map(f => `- [${f.priority}] ${f.name} — impact ${f.impact}/5, effort ${f.effort}/5. ${f.description}`),
    '', '## Roadmap 30/60/90',
    ...r.roadmap.map(p => `- **${p.horizon} ${p.title}**: ${p.goal} Gate: ${p.exit_gate}`),
    '', '## Sprints', ...r.sprints.map(s => `- ${s.week}: ${s.theme} — ${s.tasks.join('; ')}`),
    '', '## Architecture', ...r.architecture.map(a => `- ${a}`),
    '', '## Metrics', ...r.metrics.map(m => `- ${m.name}: ${m.target} (${m.why})`),
    '', '## Risks', ...r.risks.map(x => `- ${x}`),
    '', '## Next actions', ...r.next_actions.map(a => `- ${a}`), '', r.note || '')
  return L.join('\n')
}
