// Shared sign-in/sign-up form + demo login + skip-for-now guest entry.
// Local sessions only — backend has no auth endpoints yet (see services/auth.js).
import { useState } from 'react'
import { signInDemo, demoLogin, guestLogin, flashToast } from '../services/auth.js'
import Petals from '../components/Petals.jsx'
import Logo from '../components/Logo.jsx'

export default function AuthForm({ mode }) {
  const [form, setForm] = useState({ name: '', email: '', password: '' })
  const [error, setError] = useState('')
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value })

  const submit = (e) => {
    e.preventDefault()
    if (mode === 'signup' && form.name.trim().length < 2) return setError('Enter your name.')
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(form.email)) return setError('Enter a valid email.')
    if (form.password.length < 6) return setError('Password must be at least 6 characters.')
    signInDemo(form)
    flashToast(mode === 'signup' ? 'Workspace created — welcome to StartPilot' : 'Welcome back to StartPilot')
    location.hash = '#/app/onboarding'
  }

  const enterDemo = () => {
    demoLogin()
    flashToast('Signed in with demo account')
    location.hash = '#/app/dashboard'
  }

  const skipForNow = () => {
    guestLogin()
    flashToast('Browsing as guest — sign in anytime to save your work')
    location.hash = '#/app/dashboard'
  }

  return (
    <div className="auth dot-grid grain">
      <Petals />
      <form className="card glass" onSubmit={submit} noValidate>
        <Logo className="auth-logo" /><h2>{mode === 'signup' ? 'Create your workspace' : 'Welcome back'}</h2>
        <p className="muted small">Demo session stored locally — backend auth is not connected yet.</p>

        {mode === 'signup' && (
          <label className="field"><span>Full name</span>
            <input className="input" value={form.name} onChange={set('name')} autoComplete="name" />
          </label>
        )}
        <label className="field"><span>Email</span>
          <input className="input" type="email" value={form.email} onChange={set('email')} autoComplete="email" />
        </label>
        <label className="field"><span>Password</span>
          <input className="input" type="password" value={form.password} onChange={set('password')}
            autoComplete={mode === 'signup' ? 'new-password' : 'current-password'} />
        </label>
        {error && <p className="error" role="alert">{error}</p>}

        <button className="btn auth-main-btn">{mode === 'signup' ? 'Create account' : 'Sign in'}</button>

        <div className="auth-divider" aria-hidden="true"><span>or</span></div>

        <button type="button" className="btn btn-ghost auth-demo-btn" onClick={enterDemo}>
          Continue with demo account
        </button>
        <p className="small muted auth-hint">Instant entry as Dev from CampusKart — no password needed.</p>

        <button type="button" className="auth-skip" onClick={skipForNow}>Skip for now</button>

        <p className="small muted auth-switch">
          {mode === 'signup'
            ? <>Already have an account? <a href="#/signin">Sign in</a></>
            : <>New here? <a href="#/signup">Create account</a></>}
        </p>
      </form>
    </div>
  )
}
