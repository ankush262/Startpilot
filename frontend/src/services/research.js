// research.js — Aarav research result handling: normalise the backend
// report (fields vary in shape), adapt the seeded demo research into the
// same shape, persist the last run for Report/Marketing, export markdown.
// Normalised shape is what components/research/ResearchResults.jsx renders.
import { store } from './storage.js'

const isObj = (v) => v && typeof v === 'object' && !Array.isArray(v)

// Any value -> readable text. Objects: pick the first meaningful field.
export function asText(v) {
  if (v == null) return ''
  if (typeof v === 'string') return v.trim()
  if (typeof v === 'number' || typeof v === 'boolean') return String(v)
  if (Array.isArray(v)) return v.map(asText).filter(Boolean).join('; ')
  if (isObj(v)) {
    for (const k of ['summary', 'description', 'detail', 'details', 'text', 'value',
      'estimate', 'finding', 'insight', 'title', 'name', 'label']) {
      const t = asText(v[k])
      if (t) return t
    }
  }
  return ''
}

// Any value -> array. Strings split on lines/bullets; objects wrap.
export function asList(v) {
  if (v == null) return []
  if (Array.isArray(v)) return v.filter((x) => x != null && x !== '')
  if (typeof v === 'string') {
    return v.split(/\n|•/).map((s) => s.replace(/^[-*\s]+/, '').trim()).filter(Boolean)
  }
  if (isObj(v)) {
    for (const k of ['items', 'results', 'list', 'entries']) if (Array.isArray(v[k])) return asList(v[k])
    return [v]
  }
  return [v]
}

const textList = (v) => asList(v).map(asText).filter(Boolean)

// Generic list item -> { title, detail, meta, url }
function itemize(v, titleKeys = [], detailKeys = []) {
  return asList(v).map((item) => {
    if (!isObj(item)) return { title: '', detail: asText(item), meta: '', url: null }
    const pick = (keys) => { for (const k of keys) { const t = asText(item[k]); if (t) return t } return '' }
    const title = pick([...titleKeys, 'title', 'name', 'topic', 'headline', 'action', 'pain', 'trend', 'opportunity', 'gap', 'question'])
    let detail = pick([...detailKeys, 'description', 'detail', 'details', 'summary', 'insight',
      'evidence', 'rationale', 'why_it_matters', 'how_to_verify', 'impact', 'text', 'finding'])
    if (detail === title) detail = ''
    const meta = [item.severity, item.priority, item.frequency, item.timeline, item.source]
      .map(asText).filter(Boolean).join(' · ')
    return { title, detail: detail || (title ? '' : asText(item)), meta, url: safeUrl(item.url || item.link) }
  }).filter((i) => i.title || i.detail)
}

export const safeUrl = (u) => (typeof u === 'string' && /^https?:\/\//i.test(u) ? u : null)

function parseConfidence(raw) {
  const out = { score: null, label: '', rationale: '' }
  if (raw == null) return out
  if (isObj(raw)) {
    out.rationale = asText(raw.rationale || raw.reason || raw.note || raw.basis)
    out.label = asText(raw.level || raw.label || raw.rating)
    return { ...out, ...parseConfidence(raw.score ?? raw.value ?? raw.confidence), rationale: out.rationale, label: out.label || parseConfidence(raw.score ?? raw.value).label }
  }
  if (typeof raw === 'number' && Number.isFinite(raw)) {
    out.score = Math.max(0, Math.min(100, Math.round(raw <= 1 ? raw * 100 : raw)))
  } else if (typeof raw === 'string') {
    const num = parseFloat(raw)
    if (Number.isFinite(num) && /\d/.test(raw)) out.score = Math.max(0, Math.min(100, Math.round(num <= 1 ? num * 100 : num)))
    else out.label = raw.trim()
  }
  if (out.score != null && !out.label) {
    out.label = out.score >= 75 ? 'High' : out.score >= 50 ? 'Medium' : out.score >= 25 ? 'Low' : 'Very low'
  }
  return out
}

function parseMarket(raw, fallbackNote = '') {
  const market = { note: fallbackNote, tam: '', sam: '', som: '', assumptions: [] }
  if (!raw) return market
  if (typeof raw === 'string') { market.note = raw.trim() || market.note; return market }
  if (isObj(raw)) {
    const get = (...keys) => { for (const k of keys) { const t = asText(raw[k]); if (t) return t } return '' }
    market.tam = get('tam', 'TAM', 'total_addressable_market')
    market.sam = get('sam', 'SAM', 'serviceable_available_market', 'serviceable_addressable_market')
    market.som = get('som', 'SOM', 'serviceable_obtainable_market')
    market.note = get('note', 'notes', 'summary', 'methodology', 'method', 'description') || market.note
    market.assumptions = textList(raw.assumptions || raw.inputs || raw.basis)
    if (!market.note && !market.tam && !market.sam && !market.som) market.note = asText(raw)
  }
  return market
}

function parseCompetitors(report) {
  const sources = []
  const ca = report.competitor_analysis
  if (isObj(ca)) sources.push(ca.competitors, ca.candidates, ca.competitor_candidates, ca.items)
  else if (ca) sources.push(ca)
  sources.push(report.competitors, report.competitor_candidates, report.candidates)
  const seen = new Set()
  const out = []
  for (const src of sources) {
    for (const c of asList(src)) {
      if (!isObj(c)) {
        const name = asText(c)
        if (name && !seen.has(name.toLowerCase())) { seen.add(name.toLowerCase()); out.push({ name, detail: '', price: '', strengths: [], weaknesses: [], threat: '', url: null }) }
        continue
      }
      const name = asText(c.name || c.competitor || c.company || c.title)
      if (!name || seen.has(name.toLowerCase())) continue
      seen.add(name.toLowerCase())
      out.push({
        name,
        detail: asText(c.description || c.detail || c.positioning || c.summary || c.overview || c.what_they_do),
        price: asText(c.pricing || c.price || c.pricing_model),
        strengths: textList(c.strengths || c.strength),
        weaknesses: textList(c.weaknesses || c.weakness || c.gaps),
        threat: asText(c.threat_level || c.threat || c.risk_level),
        url: safeUrl(c.url || c.website || c.link),
      })
    }
  }
  // A prose competitor_analysis with no structured rows still counts.
  const note = typeof ca === 'string' ? ca.trim() : isObj(ca) ? asText(ca.summary || ca.note || ca.wedge) : ''
  return { competitors: out, competitorNote: out.length ? note : note }
}

function parseCitations(report) {
  const seen = new Set()
  const out = []
  for (const src of [report.citations, report.sources, report.source_details, report.references]) {
    for (const c of asList(src)) {
      const title = isObj(c) ? asText(c.title || c.name || c.citation_id || c.source) : asText(c)
      const url = isObj(c) ? safeUrl(c.url || c.link) : safeUrl(c)
      const key = url || title
      if (!key || seen.has(key)) continue
      seen.add(key)
      out.push({
        title: title || url || 'Source', url,
        source: isObj(c) ? asText(c.publisher || c.domain || (c.title ? c.source : '')) : '',
        snippet: isObj(c) ? asText(c.snippet || c.excerpt || c.summary) : '',
      })
    }
  }
  return out.slice(0, 20)
}

function parseSwot(raw) {
  const swot = { strengths: [], weaknesses: [], opportunities: [], threats: [] }
  if (!isObj(raw)) return swot
  for (const k of Object.keys(swot)) swot[k] = textList(raw[k] || raw[k.slice(0, -1)])
  return swot
}

// Backend may nest the report; pick the object carrying the most known fields.
const KNOWN = ['executive_summary', 'summary', 'confidence', 'market_trends', 'tam_sam_som',
  'competitor_analysis', 'competitors', 'candidates', 'customer_pain_points', 'opportunities',
  'gap_analysis', 'swot', 'citations', 'unknowns', 'next_research_actions', 'latest_news']
function unwrap(report) {
  if (!isObj(report)) return {}
  const candidates = [report, report.research_intelligence, report.ai_report, report.report,
    report.result, report.data, report.briefing?.research_intelligence].filter(isObj)
  return candidates.sort((a, b) =>
    KNOWN.filter((k) => b[k] != null).length - KNOWN.filter((k) => a[k] != null).length)[0] || report
}

export function normalizeResearch(report, profile, brief = {}) {
  const r = unwrap(report)
  const { competitors, competitorNote } = parseCompetitors(r)
  const gapsRaw = isObj(r.gap_analysis) ? (r.gap_analysis.gaps || r.gap_analysis.items || r.gap_analysis) : r.gap_analysis
  const trends = itemize(r.market_trends || r.trends)
  const opportunities = itemize(r.opportunities)
  const painPoints = itemize(r.customer_pain_points || r.pain_points)
  const summary = asText(r.executive_summary || r.summary || r.overview)
  const findings = [
    ...(summary ? [summary] : []),
    ...trends.map((t) => t.detail || t.title),
    ...opportunities.map((o) => o.detail || o.title),
    ...painPoints.map((p) => p.detail || p.title),
  ].filter(Boolean).slice(0, 12)
  return {
    source: 'live', isDemo: false,
    label: 'Live backend research run',
    profileName: profile?.name || '',
    focus: brief.focus || '', geography: brief.geography || '',
    generatedAt: new Date().toISOString(),
    summary,
    confidence: parseConfidence(r.confidence ?? r.confidence_score),
    breakdown: [],
    market: parseMarket(r.tam_sam_som || r.market_size || r.market, asText(r.market_summary)),
    trends,
    news: itemize(r.latest_news || r.news).map((n, i) => ({
      ...n, date: asText(asList(r.latest_news || r.news)[i]?.published_at || asList(r.latest_news || r.news)[i]?.date),
    })),
    competitors, competitorNote,
    painPoints, opportunities,
    gaps: itemize(gapsRaw),
    swot: parseSwot(r.swot),
    citations: parseCitations(r),
    unknowns: itemize(r.unknowns),
    nextActions: itemize(r.next_research_actions || r.next_actions || r.recommendations),
    findings,
  }
}

// Seeded CampusKart demo research -> same normalised shape, labelled demo.
export function demoResearchResult(profile, demo) {
  if (!demo) return null
  const findings = demo.findings || []
  return {
    source: 'demo', isDemo: true,
    label: demo.label || 'Demo research — seeded for testing',
    profileName: profile?.name || 'CampusKart',
    focus: 'full', geography: profile?.location || 'Pune, India',
    generatedAt: null,
    summary: demo.verdict || '',
    confidence: { score: demo.score ?? null, label: 'Demo score', rationale: 'Seeded demo score for testing — not a live research confidence.' },
    breakdown: demo.breakdown || [],
    market: { note: demo.marketNote || '', tam: '', sam: '', som: '', assumptions: [] },
    trends: findings.map((f) => ({ title: '', detail: f, meta: 'demo finding', url: null })),
    news: [],
    competitors: (demo.competitors || []).map((c) => ({
      name: c.name, detail: c.detail || '', price: c.price || '',
      strengths: [], weaknesses: [], threat: '', url: null,
    })),
    competitorNote: '',
    painPoints: profile?.problem
      ? [{ title: profile.customer || 'Target customer', detail: profile.problem, meta: 'from demo profile', url: null }] : [],
    opportunities: findings.slice(2).map((f) => ({ title: '', detail: f, meta: 'demo finding', url: null })),
    gaps: [{ title: 'Willingness to pay is unproven', detail: 'Free WhatsApp groups set the price ceiling. Continue only if one campus pilot produces paid transactions and repeat use (demo decision rule).', meta: '', url: null }],
    swot: { strengths: [], weaknesses: [], opportunities: [], threats: [] },
    citations: [],
    unknowns: [{ title: 'Will students pay when WhatsApp groups are free?', detail: 'Needs a priced pilot on one campus — demo research cannot answer this.', meta: '', url: null }],
    nextActions: (demo.tasks || []).map((t) => ({ title: '', detail: t, meta: '', url: null })),
    findings,
  }
}

// Persist last run so Full Idea Report / Marketing can reuse findings.
export function saveLastResearch(result) {
  if (result) store.set('lastResearch', result)
}
export function getLastResearch(profileName) {
  const saved = store.get('lastResearch', null)
  if (!saved || typeof saved !== 'object' || !saved.summary && !saved.findings?.length) return null
  if (profileName && saved.profileName && saved.profileName !== profileName) return null
  return saved
}

const itemLines = (items) => items.map((i) =>
  `- ${[i.title && `**${i.title}**`, i.detail, i.meta && `(${i.meta})`].filter(Boolean).join(' — ')}`)

export function researchToMarkdown(result, profile) {
  if (!result) return ''
  const r = result
  const lines = [
    `# ${profile?.name || r.profileName || 'Startup'} — Research by Aarav`,
    '',
    `> ${profile?.pitch || ''}`,
    '',
    `- Source: ${r.label}`,
    r.generatedAt ? `- Generated: ${new Date(r.generatedAt).toLocaleString()}` : '- Generated: seeded demo (no live run yet)',
    `- Customer: ${profile?.customer || '—'} · Sector: ${profile?.sector || '—'} · Geography: ${r.geography || profile?.location || '—'}`,
    r.confidence?.score != null ? `- Confidence: ${r.confidence.score}/100 (${r.confidence.label})` : `- Confidence: ${r.confidence?.label || 'not reported'}`,
    '',
    '## Executive summary', '', r.summary || '_Not returned in this run._', '',
    '## Market — TAM / SAM / SOM', '',
    ...(r.market.tam ? [`- **TAM:** ${r.market.tam}`] : []),
    ...(r.market.sam ? [`- **SAM:** ${r.market.sam}`] : []),
    ...(r.market.som ? [`- **SOM:** ${r.market.som}`] : []),
    r.market.note || '_No market sizing returned in this run._',
    ...(r.market.assumptions.length ? ['', 'Assumptions:', ...r.market.assumptions.map((a) => `- ${a}`)] : []),
    '',
    '## Market trends', '', ...(r.trends.length ? itemLines(r.trends) : ['_None returned._']), '',
    ...(r.news.length ? ['## Latest news', '', ...r.news.map((n) => `- ${n.url ? `[${n.title || n.detail}](${n.url})` : n.title || n.detail}${n.date ? ` (${n.date})` : ''}`), ''] : []),
    '## Competitors', '',
    ...(r.competitorNote ? [r.competitorNote, ''] : []),
    ...(r.competitors.length ? [
      '| Competitor | What they do | Pricing |', '|---|---|---|',
      ...r.competitors.map((c) => `| **${c.name}** | ${String(c.detail || '—').replace(/\|/g, '/')} | ${c.price || '—'} |`),
    ] : ['_None returned._']),
    '',
    '## Customer pain points', '', ...(r.painPoints.length ? itemLines(r.painPoints) : ['_None returned._']), '',
    '## Opportunities', '', ...(r.opportunities.length ? itemLines(r.opportunities) : ['_None returned._']), '',
    '## Gaps', '', ...(r.gaps.length ? itemLines(r.gaps) : ['_None returned._']), '',
    ...(Object.values(r.swot).some((v) => v.length) ? [
      '## SWOT', '',
      ...Object.entries(r.swot).flatMap(([k, v]) => v.length ? [`**${k[0].toUpperCase() + k.slice(1)}**`, ...v.map((x) => `- ${x}`), ''] : []),
    ] : []),
    '## Evidence & citations', '',
    ...(r.citations.length ? r.citations.map((c) => `- ${c.url ? `[${c.title}](${c.url})` : c.title}`) : ['_No citations in this run — treat findings as unverified._']),
    '',
    '## Unknowns', '', ...(r.unknowns.length ? itemLines(r.unknowns) : ['_None reported._']), '',
    '## Next research actions', '', ...(r.nextActions.length ? itemLines(r.nextActions) : ['_None reported._']), '',
    '---',
    r.isDemo ? 'Demo research — seeded for testing, not verified market facts.' : 'Verify cited sources before pitching or spending.',
  ]
  return lines.join('\n')
}
