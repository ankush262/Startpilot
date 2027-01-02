// validation.js — Meera result handling: normalise backend report, seeded
// demo validation (labelled), persistence for Dashboard/Report, Markdown.
import { store } from './storage.js'

const arr = (v) => (Array.isArray(v) ? v : [])
const txt = (v) => (typeof v === 'string' ? v : v?.title || v?.question || v?.statement || '')

export function normalizeValidation(report, profile) {
  const pmf = report.product_market_fit_score || {}
  const idea = report.idea_validation || {}
  return {
    isDemo: false, label: 'Live backend validation run', ideaName: profile.name,
    score: Math.round(arr(report.score_breakdown).reduce((a,c)=>a+(c.weighted_contribution||0),0) || pmf.overall_score || 0), band: pmf.readiness_band || '',
    decision: report.decision || 'pivot', reasoning: report.decision_reasoning || idea.executive_summary || '',
    summary: idea.executive_summary || '', verdict: idea.verdict || '',
    breakdown: arr(report.score_breakdown).map((c) => ({
      name: c.name, score: Math.round(c.score), basis: c.evidence_basis, limitation: c.limitation })),
    assumptions: arr(report.assumptions), riskiest: report.riskiest_assumption || '',
    plan: arr(report.experiment_plan), script: arr(report.interview_script),
    landing: report.landing_page_test || {}, pricing: arr(report.pricing_test),
    evidence: arr(report.evidence_summary).map(txt).filter(Boolean),
    unknowns: arr(report.unknowns).map((u) => ({ title: u.topic || 'Unknown', detail: u.question || '' })),
    citations: arr(report.citations), confidence: report.confidence ?? 0,
    nextActions: arr(report.next_actions),
    strengths: arr(idea.strengths), risks: arr(idea.key_risks),
  }
}

export function demoValidation(profile, demo) {
  if (!demo) return null
  const names = ['Problem severity','Customer clarity','Market','Competition','Feasibility','Revenue','Founder fit']
  const scores = [72, 68, 64, 55, 70, 52, 74]
  return {
    isDemo: true, label: 'Demo validation — seeded CampusKart for testing', ideaName: profile.name,
    score: demo.score, band: 'solution_validation', decision: 'pivot',
    reasoning: 'Demo reading: promising pain, unproven payment. Run the 2-week test on one campus before building more — paid transactions decide.',
    summary: demo.verdict, verdict: 'promising_needs_validation',
    breakdown: names.map((name, i) => ({ name, score: scores[i], basis: 'Seeded demo estimate', limitation: 'Replace with live run + interviews.' })),
    assumptions: ['Students will pay instead of using free WhatsApp groups.', 'Verified campus trust is worth a commission.', 'One campus pilot can reach repeat transactions.'],
    riskiest: 'Students will pay for CampusKart instead of using free WhatsApp groups.',
    plan: [
      { day_range: 'Days 1-2', title: 'Interview 10 hostel students', action: 'Ask about last semester purchases, cost and workaround.', pass_gate: '>=7/10 recent costly instance', fail_gate: '<4/10 -> pivot segment' },
      { day_range: 'Days 3-5', title: 'Landing + pre-order test', action: 'One page, price shown, 100 targeted visits.', pass_gate: '>=8% signup or 3 deposits', fail_gate: '<2% and 0 deposits -> pivot wedge' },
      { day_range: 'Days 6-9', title: 'Concierge pilot', action: 'Manually match 5 buyers/sellers, charge commission.', pass_gate: '>=3 paid transactions', fail_gate: '0 pay -> kill pricing assumption' },
      { day_range: 'Days 10-12', title: 'Pricing test', action: 'Show free / starter / pro tiers, ask pay-today.', pass_gate: '>=30% paid tier, 2 pay', fail_gate: 'All free -> pivot buyer' },
      { day_range: 'Days 13-14', title: 'Decision review', action: 'Build / pivot / kill in writing vs gates.', pass_gate: 'Gates green -> narrow MVP', fail_gate: 'Core gate red -> pivot or kill' },
    ],
    script: ['Tell me about the last item you bought for one semester — what happened?', 'What did you do with it after?', 'What have you tried: WhatsApp groups, OLX, shops? What broke?', 'Would you pay a small commission for verified in-campus pickup?', 'Can you introduce me to two students who feel this?'],
    landing: { headline: `${profile.name} — ${profile.pitch}`, subheadline: `For ${profile.customer}. Join the pilot.`, cta: 'Join pilot / pre-order', proof_needed: 'Deposits, not likes.' },
    pricing: [
      { name: 'Free', price_label: '₹0', includes: ['List + browse'], test_question: 'Use it free this week?' },
      { name: 'Starter (estimate)', price_label: '₹499 (estimate)', includes: ['Verified pickup', 'Rental access'], test_question: 'Pay today?' },
      { name: 'Pro (estimate)', price_label: '₹1,499 (estimate)', includes: ['Priority matching'], test_question: 'Who pays this?' },
    ],
    evidence: demo.findings || [], unknowns: [{ title: 'Willingness to pay', detail: 'Free WhatsApp groups are the incumbent — priced pilot decides.' }],
    citations: [], confidence: 0.45, nextActions: demo.tasks || [], strengths: [], risks: [],
  }
}

export function saveLastValidation(result) {
  if (!result) return
  store.set('lastValidation', result)
  if (typeof result.score === 'number') store.set('lastScore', result.score)
}
export const getLastValidation = (ideaName) => {
  const saved = store.get('lastValidation', null)
  return saved && saved.ideaName === ideaName ? saved : null
}

export function validationToMarkdown(r, profile) {
  const lines = [`# Meera validation — ${profile.name}`, '', `Score: ${r.score}/100 · Decision: ${r.decision.toUpperCase()} · ${r.label}`, '', r.reasoning, '',
    '## Score breakdown', ...r.breakdown.map((c) => `- ${c.name}: ${c.score}/100 — ${c.basis}`), '',
    '## Riskiest assumption', r.riskiest, '', '## Assumptions', ...r.assumptions.map((a) => `- ${a}`), '',
    '## 2-week experiment plan', ...r.plan.map((s) => `- **${s.day_range} ${s.title}**: ${s.action} Pass: ${s.pass_gate}. Fail: ${s.fail_gate}.`), '',
    '## Interview script', ...r.script.map((q, i) => `${i + 1}. ${q}`), '',
    '## Pricing test (estimates)', ...r.pricing.map((t) => `- ${t.name} ${t.price_label}: ${t.test_question}`), '',
    '## Next actions', ...r.nextActions.map((a) => `- ${a}`), '',
    r.isDemo ? 'Demo validation — seeded for testing, not verified facts.' : 'Heuristic score, not a guarantee. Verify evidence before spending.']
  return lines.join('\n')
}
