// profile.js — the ONE shared startup profile. User enters their idea once;
// every agent, chat and report reads it from here automatically.
import { store } from './storage.js'
import { DEMO_RESEARCH } from '../data/demoResearch.js'

export const DEMO_PROFILE = {
  name: 'CampusKart',
  pitch: 'Campus marketplace where students buy, sell and rent essentials within their college.',
  idea: 'Campus marketplace for students to buy, sell and rent books, gadgets and hostel essentials within their college',
  problem: 'Students waste money buying new items they need for one semester, and graduating students throw away usable goods. Existing marketplaces are not campus-trusted or hyperlocal.',
  solution: 'Verified college-only marketplace with student ID login, in-campus pickup points, and rental options for short-term needs.',
  customer: 'College students in Pune hostels and PGs',
  sector: 'EdTech / Consumer marketplace',
  stage: 'Idea / prototype',
  market: 'India',
  geography: 'Pune, India',
  location: 'Pune, India',
  revenueModel: 'Commission on sales + rental fee share; premium listings for sellers',
  built: 'UI prototype and landing page; no live transactions yet',
  team: 'Final-year student founder + college project team',
  fundingNeed: 'Bootstrap first; small grant/pre-seed after pilot traction',
}

export const PROFILE_FIELDS = [
  ['name', 'Idea / startup name *', 'text', 'e.g. CampusKart'],
  ['pitch', 'One-line pitch *', 'text', 'What it is, for whom, in one line'],
  ['problem', 'Problem you solve *', 'textarea', 'Who hurts, how often, what they do today'],
  ['solution', 'Your solution *', 'textarea', 'How your product fixes it, differently'],
  ['customer', 'Target customer *', 'text', 'e.g. College students in Pune hostels'],
  ['sector', 'Sector', 'text', 'e.g. EdTech, HealthTech, FinTech, D2C'],
  ['stage', 'Stage', 'select', ''],
  ['location', 'Location', 'text', 'Pune, India'],
  ['revenueModel', 'Revenue model', 'text', 'How money comes in'],
  ['built', 'What have you built so far?', 'textarea', 'Prototype, waitlist, pilot, revenue…'],
  ['team', 'Team', 'text', 'Who is building it'],
  ['fundingNeed', 'Funding need', 'text', 'Bootstrap / grant / pre-seed amount'],
]
export const STAGES = ['Idea', 'Idea / prototype', 'MVP built', 'Pilot users', 'Revenue', 'Scaling']

export function getProfile() {
  const saved = store.get('profile', null)
  if (!saved) return { ...DEMO_PROFILE, isDemo: true }
  if (saved.seededDemo) return { ...DEMO_PROFILE, ...saved, isDemo: true }
  // Back-compat with the old onboarding shape {idea, market, customer, geography}
  return { ...DEMO_PROFILE, ...saved, isDemo: false,
    name: saved.name || DEMO_PROFILE.name,
    pitch: saved.pitch || saved.idea || DEMO_PROFILE.pitch,
    location: saved.location || saved.geography || 'Pune, India' }
}

export function saveProfile(form) {
  const profile = { ...form,
    idea: form.idea || form.pitch,
    market: 'India',
    geography: form.location || 'Pune, India' }
  store.set('profile', profile)
  store.remove('demoResearch'); store.remove('lastScore'); store.remove('lastValidation'); store.remove('lastPlan'); store.remove('lastLegal') // new idea -> fresh research/topics
  return profile
}

export const hasOwnProfile = () => {
  const saved = store.get('profile', null)
  return Boolean(saved && !saved.seededDemo && (saved.name || saved.pitch))
}

// Seed the demo idea + demo research for demo/guest testing. Never overwrites
// the user's own entered idea. Returns true when seeded.
export function seedDemoData(force = false) {
  if (!force && hasOwnProfile()) return false
  store.set('profile', { ...DEMO_PROFILE, seededDemo: true })
  store.set('demoResearch', DEMO_RESEARCH)
  store.set('lastScore', DEMO_RESEARCH.score)
  return true
}
export const getDemoResearch = () =>
  getProfile().isDemo ? (store.get('demoResearch', null) || DEMO_RESEARCH) : null

// Compact context block injected into every agent call.
export function profileContext(p = getProfile()) {
  return [
    `Startup: ${p.name} — ${p.pitch}`,
    `Problem: ${p.problem}`,
    `Solution: ${p.solution}`,
    `Customer: ${p.customer} | Sector: ${p.sector} | Stage: ${p.stage} | Location: ${p.location}`,
    `Revenue model: ${p.revenueModel}`,
    `Built so far: ${p.built} | Team: ${p.team} | Funding need: ${p.fundingNeed}`,
  ].join('\n')
}
