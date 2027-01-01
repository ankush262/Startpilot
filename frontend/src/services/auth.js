// TODO(backend-auth): FastAPI backend has no auth endpoints yet.
// These are LOCAL sessions only — never treat them as real security.
// Session types: 'user' (email form), 'demo' (demo account), 'guest' (skip for now).
import { store } from './storage.js'
import { seedDemoData } from './profile.js'

export const getSession = () => store.get('session', null)

function save(session) { store.set('session', session); return session }

export function signInDemo({ name, email }) {
  return save({ type: 'user', name: name || email.split('@')[0], email, demo: true, at: new Date().toISOString() })
}

// Instant demo account: Dev, founder of the prefilled CampusKart profile.
export function demoLogin() {
  seedDemoData() // CampusKart idea + demo research, ready to test
  return save({ type: 'demo', name: 'Dev', email: 'demo@startpilot.app', startup: 'CampusKart', demo: true, at: new Date().toISOString() })
}

// Skip for now: browse the workspace as guest, no account needed.
export function guestLogin() {
  seedDemoData() // guests can test with the demo idea too
  return save({ type: 'guest', name: 'Guest', email: '', demo: true, at: new Date().toISOString() })
}

export const signOut = () => store.remove('session')

// One-shot toast shown after navigating into the workspace.
export const flashToast = (message) => { try { sessionStorage.setItem('sp-flash-toast', message) } catch {} }
export function takeFlashToast() {
  try {
    const message = sessionStorage.getItem('sp-flash-toast')
    if (message) sessionStorage.removeItem('sp-flash-toast')
    return message || ''
  } catch { return '' }
}
