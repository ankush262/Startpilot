// TODO(backend-auth): FastAPI backend has no auth endpoints yet.
// This is a LOCAL DEMO session only — never treat it as real security.
import { store } from './storage.js'
export const getSession = () => store.get('session', null)
export function signInDemo({ name, email }) {
  const session = { name: name || email.split('@')[0], email, demo:true, at:new Date().toISOString() }
  store.set('session', session); return session
}
export const signOut = () => store.remove('session')
