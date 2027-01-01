// Demo/sample data — always labelled "demo" in the UI. Replace with API data.
export const DEMO_DOCS = [
  { id:'demo-1', title:'CampusKart — Pitch Deck (demo)', type:'PPT', folder:'Generated', updated:'Today' },
  { id:'demo-2', title:'Market Research Report (demo)', type:'PDF', folder:'Generated', updated:'Yesterday' },
  { id:'demo-3', title:'Trademark Checklist (demo)', type:'DOC', folder:'Uploaded', updated:'2 days ago' },
  { id:'demo-4', title:'Finance Model (demo)', type:'XLS', folder:'Generated', updated:'3 days ago' },
]
export const DEMO_APPROVALS = [
  { id:1, member:'Ananya', title:'Trademark search checklist', detail:'Class 42 search plan for CampusKart. Information only, not legal advice.', risk:'Low' },
  { id:2, member:'Vikram', title:'Weekly founder report', detail:'Summary of tasks, outputs and next actions for this week.', risk:'Low' },
  { id:3, member:'Sana', title:'Launch post draft', detail:'LinkedIn launch announcement. Publishing needs your approval.', risk:'Medium' },
]
export const DEMO_PULSE = [
  { id:1, cat:'Schemes & Policy', title:'Student-startup grants get a simpler application window (demo headline)', source:'Demo source', time:'2h ago' },
  { id:2, cat:'Funding', title:'Early-stage funding activity in Pune ecosystem (demo headline)', source:'Demo source', time:'5h ago' },
  { id:3, cat:'Research & Reports', title:'India startup ecosystem report — key findings (demo)', source:'Demo report', time:'1d ago' },
  { id:4, cat:'Product & AI', title:'AI agents move into founder workflows (demo headline)', source:'Demo source', time:'1d ago' },
]
export const DEMO_TRENDING = [
  { topic:'DPIIT recognition', count:'2.4k founders' },
  { topic:'Student grants', count:'1.8k founders' },
  { topic:'Trademark filing', count:'1.2k founders' },
  { topic:'Pune incubators', count:'860 founders' },
]
export const DEMO_NEXT_ACTIONS = [
  'Interview 10 target customers this week',
  'Price-test one offer with a payment link',
  'Shortlist 3 competitors and their pricing',
  'Check trademark availability for your name',
  'Apply to one college incubator / IIC program',
]
export const DEMO_REPORTS = [
  { run_id:'demo-run-1', agent_id:'research_intelligence', status:'completed', started_at:new Date().toISOString() },
  { run_id:'demo-run-2', agent_id:'full_validation_workflow', status:'completed', started_at:new Date().toISOString() },
]
export const demoReply = (member, text) => [
  `## ${member.name} · ${member.role} (demo)`,
  '',
  `On **“${text.slice(0, 90)}”** — backend is offline, so this is a labelled demo structure. Connect the backend for a real cited run, or open the **Full Idea Report** page.`,
  '',
  '### What I would check first',
  '- **Evidence:** who already pays or spends time on this problem today',
  '- **Competitors:** free workaround first, funded startups second',
  '- **Willingness to pay:** a priced offer beats a survey every time',
  '',
  '| Next test | Pass signal |',
  '|---|---|',
  '| 30 customer interviews | 10 describe a recent costly incident |',
  '| Priced pre-order page | Paid commitments, not signups |',
].join('\n')
