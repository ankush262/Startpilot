// Entry point — styles imported in order: tokens -> base -> motion -> components -> pages.
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import App from './App.jsx'
import './styles/tokens.css'
import './styles/base.css'
import './styles/motion.css'
import './styles/loader.css'
import './styles/text-input.css'
import './styles/components.css'
import './styles/pages.css'
import './styles/report.css'
import './styles/workspace.css'
import './styles/dashboard.css'
import './styles/marketing.css'
import './styles/research.css'
import './styles/logo.css'
import './styles/responsive.css' // last: breakpoint overrides win
createRoot(document.getElementById('root')).render(<StrictMode><App/></StrictMode>)
