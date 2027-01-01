// demoResearch.js — seeded DEMO idea research for CampusKart so the demo /
// guest account can test Dashboard, Full Idea Report, Chat and Marketing
// immediately. Clearly labelled demo research everywhere it shows — these
// are illustrative findings for testing, not verified market facts.

export const DEMO_RESEARCH = {
  label: 'Demo research — seeded for testing',
  score: 68,
  breakdown: [
    ['Validation', 62], ['Planning', 71], ['Legal', 58], ['Funding', 64], ['Marketing', 76],
  ],
  verdict:
    'CampusKart targets a real, repeatable pain: students in Pune hostels/PGs re-buy semester essentials while seniors discard usable goods. Demo research reading: promising but unproven — the wedge is campus trust + hyperlocal pickup, the risk is willingness to pay when WhatsApp groups are free. Decision rule: continue only if one campus pilot produces paid transactions and repeat use.',
  findings: [
    'Students re-buy books, kettles, cycles and hostel essentials every semester while graduating seniors discard the same items (demo finding).',
    'WhatsApp/Telegram buy-sell groups are the free incumbent — trust, search and pickup coordination are their weak points (demo finding).',
    'Verified student-ID login + fixed in-campus pickup points is the clearest wedge vs general marketplaces (demo finding).',
    'Rental for one-semester needs fits student budgets better than purchase for high-value items (demo finding).',
  ],
  competitors: [
    { name: 'Campus WhatsApp groups', detail: 'Free, chaotic, no trust/search/pickup structure', price: 'Free' },
    { name: 'OLX / Facebook Marketplace', detail: 'Large and generic, not campus-verified or hyperlocal', price: 'Free listings' },
    { name: 'Local second-hand shops', detail: 'Offline, limited range, no rentals or student verification', price: 'Shop margin' },
  ],
  marketNote:
    'Demo sizing frame: TAM = college students in India × yearly spend on semester essentials; SAM = Pune campuses reachable in year 1; SOM = paying users on 3 pilot campuses. Replace each input with a cited source before pitching.',
  tasks: [
    'Interview 10 hostel students about last semester purchases',
    'Confirm CampusKart name on trademark/MCA/domain/handles',
    'Line up one campus pilot owner (club/hostel warden)',
    'Put a price on listings and test paid pre-orders',
    'Post Sana’s first LinkedIn story post',
  ],
  chatPrompts: [
    'What did the demo research find about CampusKart?',
    'Who are CampusKart’s competitors and what is our wedge?',
    'Give me a LinkedIn post topic from our research',
  ],
}

// Local fallback: same shape as backend POST /agents/marketing/topics.
export function localTopics(profile, findings = []) {
  const p = profile
  const cust = p.customer || 'our first customers'
  const rows = [
    [`Why I started ${p.name}`, `I almost didn't start ${p.name}. Here's the moment that changed my mind.`, `Founder story: ${p.problem}`, 'founder story', 'awareness', 'Story post'],
    [`The hidden cost ${cust} pay every cycle`, `Nobody talks about what ${cust.toLowerCase()} quietly waste — until you add it up.`, `Problem education: ${p.problem}`, 'problem education', 'engagement', 'Carousel/list'],
    [`Building ${p.name} in public — honest week-one notes`, `Week 1 of building ${p.name} in ${p.location}. What worked, what flopped:`, `Build-in-public from stage ${p.stage}; built: ${p.built}`, 'build-in-public', 'awareness', 'Text post + screenshot'],
    [`What ${cust} told us when we actually asked`, `We asked ${cust.toLowerCase()} one question. The answers broke our first plan.`, 'Customer pain in their words', 'customer pain', 'engagement', 'Quote + takeaway'],
    [`Why now for ${p.sector} in ${p.location}`, `${p.sector} in ${p.location} is changing faster than people think.`, `Market insight for ${cust}`, 'market insight', 'awareness', 'Educational post'],
    [`Introducing ${p.name}`, `Excited to share what we're building: ${p.name} 🚀`, `Product update: ${p.solution}`, 'product update', 'launch', 'Announcement + demo'],
    ['3 lessons from validating before building', 'I was wrong about validation. It cost us weeks — here is the cheaper way:', 'Lesson learned: paid commitments over praise', 'lesson learned', 'engagement', 'List post'],
    [`How ${p.name} will make money (honestly)`, `Our revenue model, in plain words: ${p.revenueModel}`, 'Transparent pricing post', 'market insight', 'leads', 'Educational post'],
    [`Calling ${cust}: help us get this right`, `If you're one of ${cust.toLowerCase()}, I need 15 minutes of your honesty.`, 'Recruit pilot users, DM call-to-action', 'community', 'leads', 'Question post'],
    [`From ${p.stage} to first pilot in ${p.location}`, `The 30-day plan to take ${p.name} to a real pilot:`, 'Roadmap transparency', 'build-in-public', 'awareness', 'Roadmap post'],
  ]
  const topics = rows.map(([title, hook, angle, category, goal, format]) =>
    ({ title, hook, angle, category, goal, format }))
  findings.slice(0, 2).forEach((f) => topics.push({
    title: `What our research found: ${String(f).slice(0, 70)}`,
    hook: `Our research on ${p.name} surfaced something we didn't expect:`,
    angle: `Report finding — ${f}`, category: 'market insight',
    goal: 'engagement', format: 'Research insight post',
  }))
  return topics.slice(0, 12)
}
