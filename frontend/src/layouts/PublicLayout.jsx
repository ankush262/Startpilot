// PublicLayout — landing shell: floating liquid-glass pill nav with gliding
// indicator, deeper shadow once scrolled, quiet footer.
import { useEffect, useRef, useState } from 'react'
import MagneticButton from '../components/MagneticButton.jsx'
import Logo from '../components/Logo.jsx'

const LINKS = [['#/app/team', 'Team'], ['#/app/pulse', 'Startup Pulse'], ['#/signin', 'Sign in']]

export default function PublicLayout({ children }) {
  const [scrolled, setScrolled] = useState(false)
  const linksRef = useRef(null)
  const glideRef = useRef(null)

  useEffect(() => {
    const onScroll = () => setScrolled(scrollY > 24)
    onScroll(); addEventListener('scroll', onScroll, { passive: true })
    return () => removeEventListener('scroll', onScroll)
  }, [])

  const glideTo = (e) => {
    const glide = glideRef.current, wrap = linksRef.current
    if (!glide || !wrap) return
    const a = e.currentTarget.getBoundingClientRect(), w = wrap.getBoundingClientRect()
    glide.style.left = `${a.left - w.left}px`
    glide.style.width = `${a.width}px`
    glide.style.opacity = '1'
  }
  const glideOff = () => { if (glideRef.current) glideRef.current.style.opacity = '0' }

  return (
    <>
      <nav className={`nav glass ${scrolled ? 'scrolled' : ''}`} aria-label="Main">
        <a href="#/" className="logo" aria-label="StartPilot home"><Logo /></a>
        <div className="spacer" />
        <div className="nav-links" ref={linksRef} onMouseLeave={glideOff}>
          <span className="nav-glide" ref={glideRef} aria-hidden />
          {LINKS.map(([href, label]) => (
            <a key={href} href={href} onMouseEnter={glideTo} onFocus={glideTo}>{label}</a>
          ))}
        </div>
        <MagneticButton href="#/signup" className="btn-sm">Start free</MagneticButton>
      </nav>
      {children}
      <footer className="footer wrap muted small">
        <Logo className="footer-logo" />StartPilot — India-first AI cofounder team. Guidance is information, not legal/financial advice.
      </footer>
    </>
  )
}
