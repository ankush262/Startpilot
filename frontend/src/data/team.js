// The 7-member AI cofounder team. Edit names/roles/skills here only.
export const TEAM = [
  { id:'aarav', name:'Aarav', role:'Research & Intelligence', status:'Working', task:'Mapping competitors and market signals', progress:62, skills:['Market research','Competitors','Citations'], backend:'research' },
  { id:'meera', name:'Meera', role:'Validation & Strategy', status:'Ready', task:'Ready to validate your idea end to end', progress:100, skills:['Validation','Strategy','Scoring'], backend:'validation' },
  { id:'kabir', name:'Kabir', role:'Planning & Product', status:'Working', task:'Drafting MVP scope and roadmap', progress:38, skills:['Roadmap','MVP','Prioritisation'], backend:'rag' },
  { id:'ananya', name:'Ananya', role:'Legal & Trademark', status:'Waiting approval', task:'Trademark checklist awaiting your approval', progress:100, skills:['Trademark','Compliance','Checklists'], backend:'rag' },
  { id:'rohan', name:'Rohan', role:'Funding & Finance', status:'Ready', task:'Ready to match schemes and model runway', progress:100, skills:['Schemes','Finance','Runway'], backend:'rag' },
  { id:'sana', name:'Sana', role:'Marketing & Growth', status:'Working', task:'Preparing launch content angles', progress:74, skills:['Branding','Content','Growth'], backend:'rag' },
  { id:'vikram', name:'Vikram', role:'Operations & Reporting', status:'Waiting approval', task:'Weekly report awaiting your approval', progress:100, skills:['Operations','Reports','Monitoring'], backend:'rag' },
]
export const memberById = (id) => TEAM.find(m => m.id === id) || TEAM[1]
