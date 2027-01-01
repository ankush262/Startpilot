// report.js — builds the FULL idea detail report from backend agent output +
// the shared profile. Backend facts keep their citations; anything the
// backend did not provide is a clearly-labelled demo estimate/assumption,
// never presented as verified fact.

const asText = (v) => (typeof v === 'string' && v.trim() ? v.trim() : null)
const asList = (v) => (Array.isArray(v) ? v.filter(Boolean) : [])

function deepFind(obj, keys, depth = 0) {
  if (!obj || typeof obj !== 'object' || depth > 5) return null
  for (const k of keys) if (asText(obj[k])) return obj[k].trim()
  for (const v of Object.values(obj)) { const hit = deepFind(v, keys, depth + 1); if (hit) return hit }
  return null
}
function collectCitations(report) {
  const out = [], seen = new Set()
  const walk = (o, d = 0) => {
    if (!o || typeof o !== 'object' || d > 6) return
    if (Array.isArray(o)) return o.forEach((x) => walk(x, d + 1))
    if (o.url || o.title) {
      const key = o.url || o.title
      if (!seen.has(key) && (o.url || o.citation_id)) { seen.add(key); out.push({ title: o.title || o.citation_id || 'Source', url: o.url || null }) }
    }
    Object.values(o).forEach((v) => walk(v, d + 1))
  }
  walk(report)
  return out.slice(0, 12)
}
function collectCompetitors(report) {
  const found = []
  const walk = (o, d = 0) => {
    if (!o || typeof o !== 'object' || d > 6) return
    if (Array.isArray(o)) return o.forEach((x) => walk(x, d + 1))
    const name = o.name || o.competitor || o.company
    if (name && (o.description || o.positioning || o.pricing || o.strengths || o.weaknesses))
      found.push({ name, detail: o.description || o.positioning || '', price: o.pricing || o.price || '—' })
    Object.values(o).forEach((v) => walk(v, d + 1))
  }
  walk(report)
  return found.slice(0, 8)
}
const scoreOf = (report) => {
  const raw = deepFind(report, ['overall_score', 'validation_score', 'score'])
  const num = report?.startup_validation?.overall_score ?? report?.startup_validation?.score
  if (typeof num === 'number') return Math.round(num <= 10 ? num * 10 : num)
  const parsed = raw ? parseFloat(raw) : NaN
  return Number.isFinite(parsed) ? Math.round(parsed <= 10 ? parsed * 10 : parsed) : null
}

// Returns { profile, live, generatedAt, verdict, score, sections[], citations[] }
// Each section: { id, title, owner, confidence, source: 'backend'|'profile'|'estimate', body: markdown }
export function buildIdeaReport(profile, backend = {}, demoResearch = null) {
  const demo = profile.isDemo ? demoResearch : null
  const { validation, research, synthesis } = backend
  const live = Boolean(validation || research)
  const p = profile
  const score = scoreOf(validation) ?? scoreOf(research) ?? demo?.score ?? null
  const verdict = deepFind(validation, ['verdict', 'executive_summary', 'summary'])
    || deepFind(synthesis, ['answer', 'summary'])
    || demo?.verdict || null
  const competitors = [...collectCompetitors(research), ...collectCompetitors(validation)]
  if (!competitors.length && demo?.competitors) competitors.push(...demo.competitors)
  const citations = [...collectCitations(research), ...collectCitations(validation), ...collectCitations(synthesis)]
    .filter((c, i, a) => a.findIndex((x) => (x.url || x.title) === (c.url || c.title)) === i).slice(0, 12)
  const unknowns = asList(validation?.unknowns || research?.unknowns)
    .map((u) => u.topic || u.question || u).filter(Boolean).slice(0, 5)

  const S = (id, title, owner, confidence, source, body) => ({ id, title, owner, confidence, source, body })

  const sections = [
    S('verdict', 'Executive verdict', 'Meera · Validation & Strategy', live ? 'Backend run' : 'Demo estimate', live ? 'backend' : 'estimate', [
      verdict || `**${p.name}** targets a real, repeatable pain for ${p.customer.toLowerCase()}. The idea is testable cheaply: the smallest proof is 30 customer conversations and one paid pilot, not more features.`,
      score != null ? `**Validation score: ${score}/100** (${live ? 'backend run' : 'demo research — seeded for testing'}).` : '**Validation score: not yet scored** — run with backend connected for a scored verdict. Demo reading: promising, unproven.',
      `- **Strongest point:** clear customer (${p.customer}) and a problem that repeats every term/cycle.`,
      `- **Biggest risk:** willingness to pay. Free alternatives (WhatsApp groups, general marketplaces, ChatGPT) set the price ceiling.`,
      `- **Decision rule:** continue only if strangers pay or pre-commit; compliments are not validation.`,
    ].join('\n')),

    S('problem', 'Problem & customer', 'Aarav · Research & Intelligence', 'From your entry', 'profile', [
      `**Problem:** ${p.problem}`,
      `**Customer:** ${p.customer} · **Sector:** ${p.sector} · **Stage:** ${p.stage} · **Location:** ${p.location}`,
      `**Your solution:** ${p.solution}`,
      `- Evidence to collect next: 30 interviews, 5 with a concrete recent incident and money/time already spent.`,
      `- Kill signal: customers say "nice" but keep using the free workaround.`,
    ].join('\n')),

    S('market', 'Market size — TAM / SAM / SOM', 'Aarav · Research & Intelligence', 'Estimate — assumptions labelled', 'estimate', [
      deepFind(research, ['market_size', 'market_summary', 'tam']) || demo?.marketNote || 'Backend did not return sourced market sizing in this run, so the frame below is an **assumption-based estimate** — replace each input with a cited source before pitching.',
      '',
      '| Layer | Meaning | How to size it honestly |',
      '|---|---|---|',
      `| TAM | All ${p.customer.toLowerCase()} in India × yearly spend | Official enrolment/industry count × price you can defend |`,
      `| SAM | ${p.location} segment you can actually reach in year 1 | Colleges/cities you can onboard × users per site |`,
      '| SOM | Paying users in 12 months | Pilot conversion × repeat rate — bottom-up only |',
      '',
      '- **Assumption to verify:** price × frequency. A large TAM with ₹0 willingness to pay is worth ₹0.',
      '- **Assumption to verify:** acquisition cost through colleges/communities vs paid ads.',
    ].join('\n')),

    S('competitors', 'Competitors', 'Aarav · Research & Intelligence', competitors.length ? 'Backend run' : 'Demo frame', competitors.length ? 'backend' : 'estimate', competitors.length ? [
      '| Competitor | What they do | Pricing |',
      '|---|---|---|',
      ...competitors.map((c) => `| **${c.name}** | ${String(c.detail).slice(0, 140)} | ${c.price} |`),
      '',
      '- Your wedge must be a job they do badly (trust, locality, speed, India-specific compliance) — not "more AI features".',
    ].join('\n') : [
      'Backend returned no structured competitor list in this run. **Demo frame — verify each row with live sources:**',
      '',
      '| Competitor type | Example behaviour | Your possible wedge |',
      '|---|---|---|',
      '| Free workaround | WhatsApp/Telegram groups, spreadsheets, ChatGPT | Trust, structure, accountability |',
      '| General marketplace/platform | Large, generic, no campus/niche focus | Hyperlocal verified community |',
      '| Direct niche startup | Same idea, maybe funded | Speed + one campus done perfectly |',
      '',
      '- Rule from our earlier research: if incumbents give it away free, sell a finished outcome, not advice.',
    ].join('\n')),

    S('validation', 'Validation evidence', 'Meera · Validation & Strategy', live ? 'Backend run' : 'Plan', live ? 'backend' : 'estimate', [
      deepFind(validation, ['validation_summary', 'evidence_summary', 'recommendation'])
        || (demo ? ['**Demo research findings (seeded for testing):**', ...demo.findings.map((f) => `- ${f}`)].join('\n')
                 : 'No scored validation evidence yet. Run the test below before building more.'),
      '',
      '**2-week test (pass/fail decided in advance):**',
      '- 30 problem interviews with the exact customer; record current workaround + cost.',
      '- Landing page / concierge offer with a real price; measure paid pre-orders, not signups.',
      '- **Pass:** ≥10 paid commitments or 1 institution pilot signed. **Fail:** praise only → pivot or kill.',
      ...(unknowns.length ? ['', '**Open unknowns from backend:**', ...unknowns.map((u) => `- ${u}`)] : []),
    ].join('\n')),

    S('legal', 'Legal & trademark checklist (India)', 'Ananya · Legal & Trademark', 'Information, not legal advice', 'estimate', [
      '- **Name check first:** exact-name conflicts kill brands later — search IP India trademark register + MCA + domain + social handles before printing anything.',
      '- **Trademark:** file in the right class(es); government fee is per class (startup/small-entity rate is lower) + professional fee. Search ≠ registrability opinion — get an advocate opinion before launch.',
      '- **Entity:** proprietorship/partnership is cheapest to start; Pvt Ltd adds yearly compliance cost — incorporate when revenue/investor/college-IP needs it, not before.',
      '- **College IP:** final-year project IP may be jointly owned — get a written NOC/assignment from your college before fundraising.',
      '- **DPIIT/Udyam:** registration is free on government portals; never pay an agent for a free filing.',
      '- **Data:** DPDP Act duties apply when you collect personal data — consent, purpose, security, deletion path.',
      '- **Sector licences:** check if your sector needs FSSAI/GST/professional registration before charging.',
    ].join('\n')),

    S('funding', 'Funding & schemes', 'Rohan · Funding & Finance', 'Verify live status', 'estimate', [
      `**Your stated need:** ${p.fundingNeed}`,
      '- **Bootstrap first:** revenue or a paid pilot is the cheapest funding and the best validation.',
      '- **Grants/schemes:** eligibility and windows change — verify on the official portal the week you apply; several national schemes exclude pure-software or need traction/matching money.',
      '- **College/incubator:** IICs and campus incubators give mentorship, space and credibility; flagship incubators want MVP + traction.',
      '- **Pre-seed:** only after paid traction; a deck without revenue rarely raises in this market.',
      '- **Never plan the business on a grant.** Base plan = customer money.',
    ].join('\n')),

    S('finance', 'Finance estimate', 'Rohan · Funding & Finance', 'Estimate — your inputs needed', 'estimate', [
      `**Revenue model (your entry):** ${p.revenueModel}`,
      '',
      '| Item | Lean monthly estimate | Note |',
      '|---|---|---|',
      '| Hosting + tools | ₹0–3,000 | Free tiers until traction |',
      '| AI/API usage | ₹500–5,000 | Per active user; cap free usage |',
      '| Marketing tests | ₹0–10,000 | Communities first, ads last |',
      '| Compliance (if Pvt Ltd) | ₹1,500–8,000/mo averaged | Audit + filings; avoid early |',
      '',
      '- **Break-even math:** monthly burn ÷ contribution per paying user = users needed. Write your real price here and compute it before pitching.',
      '- **Watch:** payment-gateway % + GST on revenue + refund rate — contribution margin, not price, pays salaries.',
    ].join('\n')),

    S('marketing', 'Marketing & growth plan', 'Sana · Marketing & Growth', 'Plan', 'estimate', [
      `- **First 100 users:** go where ${p.customer.toLowerCase()} already gather — campus groups, clubs, hostels, communities. No paid ads yet.`,
      '- **Content:** show the outcome (saved money/time), founder story, before/after — short video + LinkedIn/Instagram.',
      '- **Referral loop:** every completed transaction should invite the next user (invite both sides).',
      '- **Partnerships:** one college/club/association pilot beats 10,000 random impressions.',
      '- **Measure:** activation → first transaction → repeat. Vanity signups do not count.',
    ].join('\n')),

    S('roadmap', 'Roadmap — 30 / 60 / 90 days', 'Kabir · Planning & Product', 'Plan', 'estimate', [
      '| Window | Goal | Done when |',
      '|---|---|---|',
      '| Days 1–30 | Validate | 30 interviews + priced offer + paid commitments counted |',
      '| Days 31–60 | Pilot | One campus/community live, concierge-first, measure repeat use |',
      '| Days 61–90 | Decide | Revenue + retention numbers → scale, pivot, or kill with evidence |',
      '',
      `**Built so far:** ${p.built} · **Team:** ${p.team}`,
      '- Build only what the pilot cannot fake manually. Every feature needs a customer who asked twice.',
    ].join('\n')),

    S('risks', 'Risks & kill criteria', 'Vikram · Operations & Reporting', 'Honest list', 'estimate', [
      '- **Crowding:** most "AI cofounder / marketplace for X" ideas already have funded competitors — your wedge must be narrow and local.',
      '- **Free substitute:** if ChatGPT/WhatsApp does the job "good enough", price collapses to zero.',
      '- **Trust & safety:** verified identity, disputes, refunds — one bad incident can kill a campus launch.',
      '- **Unit economics:** acquisition + support + gateway fees can exceed a small ticket size.',
      '- **Kill criteria (decide now):** <10 paid commitments in 30 days, or repeat use <20%, or CAC > 3× first-month revenue → pivot or stop.',
    ].join('\n')),

    S('next', 'Next actions checklist', 'Vikram · Operations & Reporting', 'This week', 'estimate', [
      '- [ ] Confirm name availability (trademark/MCA/domain/handles)',
      '- [ ] Interview 10 customers this week; log exact quotes + current spend',
      '- [ ] Put a price on the offer and ask for pre-payment',
      '- [ ] Line up one pilot community/college with a named owner',
      '- [ ] Get college IP NOC in writing',
      '- [ ] Re-run this report after interviews; compare score and evidence',
    ].join('\n')),
  ]

  return { profile: p, live, demoResearch: Boolean(demo), score, generatedAt: new Date().toISOString(), sections, citations }
}

export function reportToMarkdown(report) {
  const p = report.profile
  const lines = [
    `# ${p.name} — Full Idea Detail Report`,
    '',
    `> ${p.pitch}`,
    '',
    `- Customer: ${p.customer} · Sector: ${p.sector} · Stage: ${p.stage} · Location: ${p.location}`,
    `- Generated: ${new Date(report.generatedAt).toLocaleString()} · Source: ${report.live ? 'backend agent run + labelled estimates' : 'demo estimate (backend offline)'}`,
    report.score != null ? `- Validation score: ${report.score}/100` : '- Validation score: not scored yet',
    '',
  ]
  for (const s of report.sections) {
    lines.push(`## ${s.title}`, `_${s.owner} · ${s.confidence}_`, '', s.body, '')
  }
  if (report.citations.length) {
    lines.push('## Sources', '', ...report.citations.map((c) => `- ${c.url ? `[${c.title}](${c.url})` : c.title}`), '')
  }
  lines.push('---', 'Guidance is information, not legal/financial advice. Estimates are labelled — verify before pitching or spending.')
  return lines.join('\n')
}
