// Shared sign-in/sign-up form. Local demo session — backend has no auth yet.
import { useState } from 'react'
import { signInDemo } from '../services/auth.js'
import Petals from '../components/Petals.jsx'
export default function AuthForm({mode}){
  const [form,setForm]=useState({name:'',email:'',password:''}); const [error,setError]=useState('')
  const submit=(e)=>{ e.preventDefault()
    if(mode==='signup'&&form.name.trim().length<2) return setError('Enter your name.')
    if(!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(form.email)) return setError('Enter a valid email.')
    if(form.password.length<6) return setError('Password must be at least 6 characters.')
    signInDemo(form); location.hash='#/app/onboarding' }
  const set=(k)=>(e)=>setForm({...form,[k]:e.target.value})
  return <div className="auth dot-grid grain"><Petals/><form className="card glass" onSubmit={submit} noValidate>
    <h2>{mode==='signup'?'Create your workspace':'Welcome back'}</h2>
    <p className="muted small">Demo session stored locally — backend auth is not connected yet.</p>
    {mode==='signup'&&<label className="field"><span>Full name</span><input className="input" value={form.name} onChange={set('name')} autoComplete="name"/></label>}
    <label className="field"><span>Email</span><input className="input" type="email" value={form.email} onChange={set('email')} autoComplete="email"/></label>
    <label className="field"><span>Password</span><input className="input" type="password" value={form.password} onChange={set('password')} autoComplete={mode==='signup'?'new-password':'current-password'}/></label>
    {error&&<p className="error" role="alert">{error}</p>}
    <button className="btn" style={{width:'100%',justifyContent:'center'}}>{mode==='signup'?'Create account':'Sign in'}</button>
    <p className="small muted" style={{textAlign:'center'}}>{mode==='signup'?<>Already have an account? <a href="#/signin">Sign in</a></>:<>New here? <a href="#/signup">Create account</a></>}</p>
  </form></div>
}
