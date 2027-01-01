// Onboarding — enter your idea once; the whole team works from this profile.
import Petals from '../components/Petals.jsx'
import IdeaForm from '../components/IdeaForm.jsx'
import Logo from '../components/Logo.jsx'

export default function Onboarding() {
  return (
    <div className="auth dot-grid grain" style={{ alignItems: 'start', paddingTop: '3rem' }}>
      <Petals />
      <div className="card glass" style={{ width: 'min(860px, 100%)', position: 'relative', zIndex: 2 }}>
        <Logo className="onboarding-logo" /><p className="eyebrow">Enter your idea</p>
        <h2 style={{ marginTop: '.3rem' }}>Tell your team everything</h2>
        <p className="muted">
          The more detail you give, the better the full report — market, competitors, legal,
          funding, finance and roadmap. You enter it once; every cofounder uses it automatically.
        </p>
        <IdeaForm onSaved={() => { location.hash = '#/app/report' }} />
      </div>
    </div>
  )
}
