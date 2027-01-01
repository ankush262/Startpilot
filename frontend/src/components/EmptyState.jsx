// EmptyState — shown when a list has nothing yet.
export default function EmptyState({title,hint}){ return <div className="card" style={{textAlign:'center',padding:'2.5rem'}}><h3>{title}</h3><p className="muted">{hint}</p></div> }
