// App.jsx — hash router only. Add a page: create src/pages/X.jsx, add one line below.
import { useEffect, useState } from 'react'
import PublicLayout from './layouts/PublicLayout.jsx'
import WorkspaceLayout from './layouts/WorkspaceLayout.jsx'
import Landing from './pages/Landing.jsx'
import SignIn from './pages/SignIn.jsx'
import SignUp from './pages/SignUp.jsx'
import Onboarding from './pages/Onboarding.jsx'
import Dashboard from './pages/Dashboard.jsx'
import Team from './pages/Team.jsx'
import Chat from './pages/Chat.jsx'
import Library from './pages/Library.jsx'
import StartupPulse from './pages/StartupPulse.jsx'
import Approvals from './pages/Approvals.jsx'
import Reports from './pages/Reports.jsx'
import IdeaReport from './pages/IdeaReport.jsx'
import Settings from './pages/Settings.jsx'
import Marketing from './pages/Marketing.jsx'
import Research from './pages/Research.jsx'
import Validation from './pages/Validation.jsx'
import Planning from './pages/Planning.jsx'
import Legal from './pages/Legal.jsx'
import NotFound from './pages/NotFound.jsx'

const WORKSPACE = {
  dashboard:['Dashboard',Dashboard], team:['Your Team',Team], chat:['Chat',Chat],
  library:['Library',Library], pulse:['Startup Pulse',StartupPulse],
  approvals:['Approvals',Approvals], reports:['Reports',Reports], report:['Full Idea Report',IdeaReport], settings:['Settings',Settings], marketing:['Marketing · Sana',Marketing], research:['Research · Aarav',Research], validation:['Validation · Meera',Validation], planning:['Planning · Kabir',Planning], legal:['Legal · Ananya',Legal],
}
function useHashRoute(){
  const [hash,setHash]=useState(location.hash||'#/')
  useEffect(()=>{ const fn=()=>setHash(location.hash||'#/'); addEventListener('hashchange',fn); return ()=>removeEventListener('hashchange',fn) },[])
  return hash.replace(/^#/,'').split('?')[0]
}
export default function App(){
  const route=useHashRoute()
  if(route==='/'||route==='') return <PublicLayout><Landing/></PublicLayout>
  if(route==='/signin') return <SignIn/>
  if(route==='/signup') return <SignUp/>
  if(route==='/app/onboarding') return <Onboarding/>
  const match=route.match(/^\/app\/(\w+)$/)
  if(match&&WORKSPACE[match[1]]){ const [title,Page]=WORKSPACE[match[1]]
    return <WorkspaceLayout route={match[1]} title={title}><Page/></WorkspaceLayout> }
  return <NotFound/>
}
