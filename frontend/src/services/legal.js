// legal.js — Ananya result handling: normalise backend legal report, seeded
// demo report (labelled), persistence, Markdown export.
// Information only — not legal advice; no filings are made.
import { store } from './storage.js'
const arr = (v) => (Array.isArray(v) ? v : [])

export function normalizeLegal(report, profile) {
  return { ...report, isDemo: false, label: 'Live backend legal run', ideaName: profile.name,
    entity_options: arr(report.entity_options), registration_checklist: arr(report.registration_checklist),
    trademark: report.trademark || {}, compliance_calendar: arr(report.compliance_calendar),
    contracts: arr(report.contracts), ip_ownership: arr(report.ip_ownership),
    privacy_checklist: arr(report.privacy_checklist), costs: arr(report.costs),
    risks: arr(report.risks), next_actions: arr(report.next_actions), unknowns: arr(report.unknowns) }
}

const DISCLAIMER = 'Information only — not legal advice and not a lawyer-client relationship. ' +
  'StartPilot does not file anything or represent you. Verify every step on the official portal ' +
  'linked, get founder approval before any filing, and consult a licensed advocate/CA before ' +
  'incorporating, filing a trademark, or signing contracts.'

export function demoLegal(profile, demo) {
  if (!demo) return null
  const E = (name, best_for, pros, cons, setup_cost_estimate, annual_compliance, liability, fundraising) =>
    ({ name, best_for, pros, cons, setup_cost_estimate, annual_compliance, liability, fundraising })
  return {
    isDemo: true, label: 'Demo legal checklist — seeded CampusKart for testing', ideaName: profile.name,
    source: 'demo', focus: 'full', confidence: 0.5, disclaimer: DISCLAIMER,
    recommendation: `For ${profile.name} (student team, pre-revenue), start lean: free Udyam + trademark search first, ` +
      'LLP if 2+ founders want liability protection, Pvt Ltd only when raising. Nothing is filed for you — ' +
      'founder approval + one advocate/CA review before any paid filing.',
    recommended_entity: 'LLP (Limited Liability Partnership)',
    entity_options: [
      E('Sole Proprietorship', 'Solo pre-revenue testing', ['Cheapest, fastest', 'No MCA incorporation'],
        ['Unlimited personal liability', 'No equity fundraising'], '₹0–₹2,000 (estimate)', 'Low', 'Unlimited', 'Loans only'),
      E('Partnership Firm', '2+ founders testing, low budget', ['Simple deed', 'Shared costs'],
        ['Unlimited joint liability', 'Dispute risk'], '₹2,000–₹8,000 (estimate)', 'Low', 'Unlimited, joint', 'Loans only'),
      E('LLP (Limited Liability Partnership)', '2+ founders, no VC plans yet',
        ['Limited liability', 'Lower compliance than Pvt Ltd'], ['No equity shares for investors'],
        '₹6,000–₹15,000 (estimate; verify on MCA21)', 'Moderate', 'Limited', 'Partner capital/debt'),
      E('Private Limited Company', 'Raising / hiring / scaling',
        ['Limited liability', 'Equity + ESOPs', 'Investor-trusted'], ['Highest compliance', '2 directors minimum'],
        '₹8,000–₹25,000 (estimate; verify on MCA21)', 'High', 'Limited', 'Equity, notes, ESOPs'),
      E('OPC (One Person Company)', 'Solo founder, limited liability',
        ['Limited liability for one founder'], ['Nominee required', 'Convert before raising'],
        '₹8,000–₹20,000 (estimate; verify on MCA21)', 'Moderate-high', 'Limited', 'Limited until converted'),
    ],
    registration_checklist: [
      { step: 'Trademark + name search before branding spend', portal: 'IP India', url: 'https://ipindia.gov.in', when: 'First', note: 'Wordmark + phonetic variants, Classes 35/41/42 for CampusKart.' },
      { step: 'Incorporate entity (LLP via FiLLiP / Pvt Ltd via SPICe+)', portal: 'MCA21', url: 'https://www.mca.gov.in', when: 'Revenue/hiring/fundraising near', note: 'Founder approval required; DSC + DIN needed.' },
      { step: 'Udyam (MSME) registration — free', portal: 'Udyam Registration', url: 'https://udyamregistration.gov.in', when: 'After entity/PAN', note: 'Official portal only; beware paid look-alikes.' },
      { step: 'Startup India DPIIT recognition check', portal: 'Startup India', url: 'https://www.startupindia.gov.in', when: 'After incorporation', note: 'Proprietorships not eligible.' },
      { step: 'GST registration when threshold/marketplace triggers', portal: 'GST Portal', url: 'https://www.gst.gov.in', when: 'Threshold or inter-state/marketplace selling', note: 'Verify current thresholds on gst.gov.in.' },
      { step: 'Shops & Establishments licence', portal: 'State labour portal (Maharashtra)', url: '', when: 'Physical office/shop', note: 'State-specific fees/timelines.' },
      { step: 'College IP NOC / waiver in writing', portal: 'College T&P cell / HoD', url: '', when: 'Before commercialising', note: 'Institute IP policy may claim project rights.' },
    ],
    trademark: {
      name: profile.name,
      classes: ['Class 42 — software / SaaS services', 'Class 35 — online marketplace services', 'Class 41 — education services'],
      risk_notes: ['"Campus" + "Kart" is partly descriptive — registrability needs official search + advocate opinion.',
        'Similar marks in same class are the commonest objection.', '™ before registration; ® only after registration.'],
      search_steps: ['IP India public search: exact + phonetic variants in Classes 35/41/42.',
        'Google, app stores, domains for similar names.', 'MCA21 name search.', 'Save dated screenshots.',
        'Founder approval + advocate review before filing TM-A.'],
      domain_social_checklist: ['campuskart.in / .com availability', 'Instagram/LinkedIn/X handles',
        'WhatsApp Business name + UPI ID consistency'],
      status: 'Not searched yet — run the official IP India search before filing.',
    },
    compliance_calendar: [
      { item: 'Income-tax return', frequency: 'Annual', portal: 'Income Tax e-filing', url: 'https://www.incometax.gov.in', applies_when: 'Always', note: 'Due dates change yearly.' },
      { item: 'GST returns GSTR-1/3B', frequency: 'Monthly/quarterly', portal: 'GST Portal', url: 'https://www.gst.gov.in', applies_when: 'If GST-registered', note: 'Nil returns still required.' },
      { item: 'MCA annual filings', frequency: 'Annual', portal: 'MCA21', url: 'https://www.mca.gov.in', applies_when: 'LLP/Pvt Ltd/OPC', note: 'Daily late fees — set reminders.' },
      { item: 'Trademark renewal', frequency: 'Every 10 years', portal: 'IP India', url: 'https://ipindia.gov.in', applies_when: 'After registration', note: 'Diary well before expiry.' },
    ],
    contracts: [
      { name: 'Founders’ agreement', purpose: 'Equity, vesting, roles, IP, exit', when: 'Before revenue', priority: 'P0' },
      { name: 'IP assignment from every contributor', purpose: 'Code/design belongs to entity', when: 'At joining', priority: 'P0' },
      { name: 'Terms of Service + Privacy Policy', purpose: 'User rules, refunds, DPDP data use', when: 'Before public launch', priority: 'P0' },
      { name: 'Seller terms + grievance officer', purpose: 'Marketplace duties, listing rules', when: 'Before onboarding sellers', priority: 'P0' },
      { name: 'Intern offer letter + NDA', purpose: 'Stipend, confidentiality, IP clause', when: 'First intern', priority: 'P1' },
    ],
    ip_ownership: [
      'COLLEGE IP WARNING: get written NOC/IP waiver from the college before commercialising or filing trademark personally.',
      'Trademark = brand; copyright = code/content (automatic); patents only with advocate advice.',
      'Every contributor signs IP assignment — payment alone does not transfer all rights.',
    ],
    privacy_checklist: [
      'DPDP Act 2023: collect minimum data, state purpose, clear consent, erasure on request.',
      'Student/minor data needs guardian consent where applicable.',
      'Privacy policy with grievance contact; HTTPS, OTP auth, least-privilege access.',
      'Never sell/share personal data without explicit consent.',
    ],
    costs: [
      { item: 'Udyam registration', estimate: 'Free', note: 'udyamregistration.gov.in only' },
      { item: 'GST registration', estimate: 'Free (govt fee)', note: 'Professional help optional' },
      { item: 'Trademark filing per class', estimate: '₹4,500 startup/MSME · ₹9,000 others (estimate — verify IP India fee)', note: 'Advocate opinion extra' },
      { item: 'LLP incorporation', estimate: '₹6,000–₹15,000 (estimate)', note: 'Verify on MCA21' },
      { item: 'Advocate/CA consultation', estimate: '₹2,000–₹10,000 (estimate)', note: 'Before filing/signing' },
    ],
    risks: ['Personal liability if proprietorship/partnership.', 'Rename cost if branding precedes trademark search.',
      'No founders’ agreement/IP assignment = dispute risk.', 'College IP claim without NOC.',
      'Marketplace consumer-protection duties.'],
    next_actions: demo.tasks || ['Run free IP India trademark search; save dated screenshots.',
      'Reserve domain + social handles.', 'Get college IP NOC in writing.',
      'Sign founders’ agreement + IP assignments.', 'Book one advocate/CA consultation before filing.'],
    unknowns: ['Willingness to pay unproven — paid filings wait for pilot traction.'],
  }
}

export function saveLastLegal(result) { if (result) store.set('lastLegal', result) }
export const getLastLegal = (ideaName) => {
  const s = store.get('lastLegal', null)
  return s && s.ideaName === ideaName ? s : null
}

export function legalToMarkdown(r, profile) {
  const L = [`# Ananya legal checklist — ${profile.name}`, '', `> ${r.disclaimer}`, '',
    '## Recommendation', r.recommendation, '', `Recommended entity: **${r.recommended_entity}**`, '',
    '## Entity comparison (estimates — verify on official portals)']
  for (const e of r.entity_options)
    L.push(`- **${e.name}** — ${e.best_for}. Setup: ${e.setup_cost_estimate}. Liability: ${e.liability}. ` +
      `Pros: ${e.pros.join('; ')}. Cons: ${e.cons.join('; ')}.`)
  L.push('', '## Registration checklist (official portals)',
    ...r.registration_checklist.map(c => `- [ ] ${c.step} — ${c.portal}${c.url ? ` (${c.url})` : ''}. When: ${c.when}. ${c.note}`),
    '', `## Trademark — ${r.trademark.name}`, `Status: ${r.trademark.status}`,
    'Classes:', ...(r.trademark.classes || []).map(c => `- ${c}`),
    'Search steps:', ...(r.trademark.search_steps || []).map(s => `- ${s}`),
    'Risk notes:', ...(r.trademark.risk_notes || []).map(s => `- ${s}`),
    '', '## Compliance calendar',
    ...r.compliance_calendar.map(c => `- ${c.item} — ${c.frequency}, ${c.portal}${c.url ? ` (${c.url})` : ''}. Applies: ${c.applies_when}.`),
    '', '## Contracts', ...r.contracts.map(c => `- [${c.priority}] ${c.name} — ${c.purpose}. When: ${c.when}.`),
    '', '## IP ownership', ...r.ip_ownership.map(x => `- ${x}`),
    '', '## Privacy (DPDP)', ...r.privacy_checklist.map(x => `- ${x}`),
    '', '## Costs (estimates)', ...r.costs.map(c => `- ${c.item}: ${c.estimate}. ${c.note}`),
    '', '## Risks', ...r.risks.map(x => `- ${x}`),
    '', '## Next actions', ...r.next_actions.map(a => `- ${a}`),
    '', '## Unknowns', ...(r.unknowns.length ? r.unknowns.map(u => `- ${u}`) : ['- None flagged.']),
    '', `_${r.label}. ${r.disclaimer}_`)
  return L.join('\n')
}
