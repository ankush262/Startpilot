// PublicLayout — landing/auth shell with floating glass pill nav.
export default function PublicLayout({children}){
  return <><nav className="nav glass" aria-label="Main">
    <a href="#/" className="logo">StartPilot</a><div className="spacer"/>
    <a className="hide-m" href="#/app/team">Team</a><a className="hide-m" href="#/signin">Sign in</a>
    <a className="btn btn-sm" href="#/signup">Start free</a></nav>{children}
    <footer className="wrap muted small" style={{padding:'2rem 1.25rem'}}>StartPilot — India-first AI cofounder team. Guidance is information, not legal/financial advice.</footer></>
}
