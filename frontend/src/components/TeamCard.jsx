// TeamCard — one cofounder. Data comes from data/team.js.
import StatusPill from './StatusPill.jsx'
export default function TeamCard({member}){
  return <article className="card">
    <div style={{display:'flex',gap:'0.9rem',alignItems:'center'}}>
      <div className="avatar" aria-hidden>{member.name[0]}</div>
      <div style={{flex:1}}><strong>{member.name}</strong><div className="muted small">{member.role}</div></div>
      <StatusPill status={member.status}/>
    </div>
    <p className="small">{member.task}</p>
    <div className="progress" aria-label={`${member.progress}%`}><i style={{width:`${member.progress}%`}}/></div>
    <div style={{display:'flex',gap:'.4rem',flexWrap:'wrap',margin:'.8rem 0'}}>{member.skills.map(s=><span className="tag" key={s}>{s}</span>)}</div>
    <a className="btn btn-sm" href={`#/app/chat?member=${member.id}`}>Ask {member.name}</a>
  </article>
}
