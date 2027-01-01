// Landing — short by design: hero, team/how, CTA. Do not expand to many sections.
import { TEAM } from '../data/team.js'
import TeamCard from '../components/TeamCard.jsx'
import Petals from '../components/Petals.jsx'
export default function Landing(){
  return <>
    <section className="hero"><Petals/>
      <span className="pill">Your 7-member AI cofounder team</span>
      <h1>Build your startup,<br/>with a team that <span className="grad-text">never sleeps.</span></h1>
      <p className="lead">Research, validation, legal checklists, funding and growth — one shared startup profile, cited outputs, and your approval before anything is published.</p>
      <a className="btn" href="#/signup">Start free</a>{' '}<a className="btn btn-ghost" href="#/app/dashboard">View dashboard</a>
      <p className="muted small" style={{marginTop:'1.4rem'}}>7 specialists · 1 shared profile · 0 group chats</p>
    </section>
    <section className="section wrap"><h2>Meet your team</h2>
      <p className="muted">Ask one specialist at a time, like a real cofounder.</p>
      <div className="grid grid-3" style={{marginTop:'1.4rem'}}>{TEAM.map(m=><TeamCard key={m.id} member={m}/>)}</div>
      <div className="grid grid-3" style={{marginTop:'1rem'}}>
        {[['1 · Share your idea','Onboarding builds one shared startup profile.'],['2 · Team researches','Agents return cited, structured outputs.'],['3 · You approve','Nothing publishes or files without you.']].map(([t,d])=><div className="card" key={t}><h3>{t}</h3><p className="muted">{d}</p></div>)}
      </div>
    </section>
    <section className="section wrap"><div className="glass" style={{padding:'3rem',textAlign:'center'}}>
      <h2>Ready to <span className="grad-text">launch?</span></h2>
      <p className="muted">Start with validation. Bring evidence, not just an idea.</p>
      <a className="btn" href="#/signup">Create your workspace</a></div></section>
  </>
}
