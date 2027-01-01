// WorkspaceLayout — auto-hide sidebar + top bar around every app page.
import Sidebar from '../components/Sidebar.jsx'
import TopBar from '../components/TopBar.jsx'
export default function WorkspaceLayout({route,title,children}){
  return <div className="workspace"><Sidebar route={route}/><main className="main"><TopBar title={title}/>{children}</main></div>
}
