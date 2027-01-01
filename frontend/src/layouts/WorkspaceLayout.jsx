// WorkspaceLayout — auto-hide sidebar + top bar; page content fades/slides in per route.
import Sidebar from '../components/Sidebar.jsx'
import TopBar from '../components/TopBar.jsx'
import Toast from '../components/Toast.jsx'
import { useEffect, useState } from 'react'
import { takeFlashToast } from '../services/auth.js'

export default function WorkspaceLayout({ route, title, children }) {
  const [toast, setToast] = useState('')
  useEffect(() => { const m = takeFlashToast(); if (m) { setToast(m); const t = setTimeout(() => setToast(''), 4200); return () => clearTimeout(t) } }, [])
  return (
    <div className="workspace">
      <Sidebar route={route} />
      <main className="main">
        <TopBar title={title} />
        <div className="page-enter" key={route}>{children}</div>
      </main>
      <Toast message={toast} />
    </div>
  )
}
