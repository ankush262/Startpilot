// The 7-member AI cofounder team. Edit names/roles/skills here only.
export const TEAM = [
  { id:'aarav', quick:'Who are my competitors?', name:'Aarav', role:'Research & Intelligence', status:'Working', task:'Mapping competitors and market signals', progress:62, skills:['Market research','Competitors','Citations'], backend:'research', workspace:'research' },
  { id:'meera', quick:'Validate my idea honestly', name:'Meera', role:'Validation & Strategy', status:'Ready', task:'Ready to validate your idea end to end', progress:100, skills:['Validation','Strategy','Scoring'], backend:'validation', workspace:'validation' },
  { id:'kabir', quick:'Plan my MVP in 30 days', name:'Kabir', role:'Planning & Product', status:'Working', task:'Drafting MVP scope and roadmap', progress:38, skills:['Roadmap','MVP','Prioritisation'], backend:'planning', workspace:'planning' },
  { id:'ananya', quick:'Legal steps in India', name:'Ananya', role:'Legal & Trademark', status:'Ready', task:'Ready to build your India legal & trademark checklist', progress:100, skills:['Trademark','Compliance','Checklists'], backend:'legal', workspace:'legal' },
  { id:'rohan', quick:'Funding options for my stage', name:'Rohan', role:'Funding & Finance', status:'Ready', task:'Ready to match schemes and model runway', progress:100, skills:['Schemes','Finance','Runway'], backend:'rag' },
  { id:'sana', quick:'How do I get first 100 users?', name:'Sana', role:'Marketing & Growth', status:'Working', task:'Preparing launch content angles', progress:74, skills:['Branding','Content','Growth'], backend:'marketing' },
  { id:'vikram', quick:'What should I do this week?', name:'Vikram', role:'Operations & Reporting', status:'Waiting approval', task:'Weekly report awaiting your approval', progress:100, skills:['Operations','Reports','Monitoring'], backend:'rag' },
]
export const memberById = (id) => TEAM.find(m => m.id === id) || TEAM[1]
