// WorkspaceLayout — auto-hide sidebar + top bar; page content fades/slides in per route.
import Sidebar from '../components/Sidebar.jsx'
import TopBar from '../components/TopBar.jsx'

export default function WorkspaceLayout({ route, title, children }) {
  return (
    <div className="workspace">
      <Sidebar route={route} />
      <main className="main">
        <TopBar title={title} />
        <div className="page-enter" key={route}>{children}</div>
      </main>
    </div>
  )
}
