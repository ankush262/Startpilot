import { useCallback, useEffect, useRef, useState } from 'react'
import {
  createProjectFolder,
  deleteProjectDocument,
  deleteProjectFolder,
  getCapabilities,
  getProjectAgentRuns,
  getProjectDocuments,
  getProjectFolders,
  runFullValidation,
  runRagAssistant,
  runResearch,
  moveProjectDocument,
  renameProjectFolder,
  uploadProjectDocument,
} from './services/api'
import './styles.css'

const NAV_ITEMS = [
  { id: 'overview', label: 'Start Research', icon: 'grid' },
  { id: 'validation', label: 'Idea Validation', icon: 'check' },
  { id: 'research', label: 'Research Studio', icon: 'book' },
  { id: 'chat', label: 'Research Chat', icon: 'chat' },
  { id: 'files', label: 'Files & Folders', icon: 'folder' },
]

const RESEARCH_RESULT_TABS = [
  ['overview', 'Overview'],
  ['research', 'Customer Needs'],
  ['industry-market', 'Industry & Market'],
  ['papers-tech', 'Papers & Technology'],
  ['failure-evidence', 'Failure Evidence'],
  ['news-articles', 'News & Articles'],
  ['sources', 'Sources'],
  ['evidence', 'Evidence'],
  ['companies', 'Companies & Products'],
  ['gaps', 'Gaps'],
  ['social', 'Social Signals'],
  ['validation', 'Validation'],
]

function Icon({ name, size = 18 }) {
  const common = {
    width: size,
    height: size,
    viewBox: '0 0 24 24',
    fill: 'none',
    stroke: 'currentColor',
    strokeWidth: 1.7,
    strokeLinecap: 'round',
    strokeLinejoin: 'round',
    'aria-hidden': true,
  }
  const paths = {
    grid: <><rect x="4" y="4" width="6" height="6" rx="1" /><rect x="14" y="4" width="6" height="6" rx="1" /><rect x="4" y="14" width="6" height="6" rx="1" /><rect x="14" y="14" width="6" height="6" rx="1" /></>,
    check: <><circle cx="12" cy="12" r="8" /><path d="m8.5 12 2.2 2.2 4.8-5" /></>,
    chart: <><path d="M4 19V5" /><path d="M4 19h16" /><path d="m7 15 4-4 3 2 5-7" /></>,
    file: <><path d="M7 3h7l4 4v14H7z" /><path d="M14 3v5h5M10 13h5M10 17h5" /></>,
    book: <><path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v17H6.5A2.5 2.5 0 0 0 4 22z" /><path d="M4 5.5v14A2.5 2.5 0 0 1 6.5 17H20" /></>,
    flag: <><path d="M5 21V4" /><path d="M5 5c5-4 8 4 14 0v9c-6 4-9-4-14 0" /></>,
    briefcase: <><rect x="3" y="7" width="18" height="14" rx="2" /><path d="M8 7V4h8v3M3 12h18M10 12v2h4v-2" /></>,
    scale: <><path d="M12 3v18M5 6h14M7 6l-4 7h8zM17 6l-4 7h8zM8 21h8" /></>,
    folder: <><path d="M3 6a2 2 0 0 1 2-2h5l2 2h7a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z" /></>,
    chat: <><path d="M20 11.5a7.5 7.5 0 0 1-7.5 7.5H6l-3 2v-6.5A7.5 7.5 0 1 1 20 11.5Z" /><path d="M8 11h.01M12 11h.01M16 11h.01" /></>,
    spark: <><path d="m12 3 1.7 5.3L19 10l-5.3 1.7L12 17l-1.7-5.3L5 10l5.3-1.7z" /><path d="m19 16 .8 2.2L22 19l-2.2.8L19 22l-.8-2.2L16 19l2.2-.8z" /></>,
    search: <><circle cx="10.8" cy="10.8" r="6.8" /><path d="m16 16 4.5 4.5" /></>,
    bell: <><path d="M18 9a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9M10 21h4" /></>,
    arrow: <><path d="M5 12h14M13 6l6 6-6 6" /></>,
    plus: <><path d="M12 5v14M5 12h14" /></>,
    external: <><path d="M14 4h6v6M20 4l-9 9" /><path d="M18 13v6a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h6" /></>,
    shield: <><path d="M12 3 20 6v5c0 5-3.5 8-8 10-4.5-2-8-5-8-10V6z" /><path d="m9 12 2 2 4-5" /></>,
  }
  return <svg {...common}>{paths[name] || paths.spark}</svg>
}

function App() {
  const [page, setPage] = useState(() => window.location.hash.slice(1) || 'overview')
  const [capabilities, setCapabilities] = useState(null)
  const [capabilityError, setCapabilityError] = useState('')
  const [idea, setIdea] = useState(() => localStorage.getItem('startpilot.idea') || '')
  const [targetMarket, setTargetMarket] = useState(() => localStorage.getItem('startpilot.market') || '')
  const [targetCustomer, setTargetCustomer] = useState(() => localStorage.getItem('startpilot.customer') || '')
  const [geography, setGeography] = useState(() => localStorage.getItem('startpilot.geography') || 'Global')
  const [competitors, setCompetitors] = useState('')
  const [validationReport, setValidationReport] = useState(null)
  const [researchReport, setResearchReport] = useState(null)
  const [lastSubmittedIdea, setLastSubmittedIdea] = useState('')
  const [chatMessages, setChatMessages] = useState([])
  const [chatError, setChatError] = useState('')
  const [chatLoading, setChatLoading] = useState(false)
  const [globalError, setGlobalError] = useState('')
  const [globalLoading, setGlobalLoading] = useState(false)
  const pendingRunsRef = useRef(new Set())
  const hasSubmittedRunRef = useRef(false)
  useEffect(() => {
    const syncPage = () => setPage(window.location.hash.slice(1) || 'overview')
    window.addEventListener('hashchange', syncPage)
    getCapabilities()
      .then(setCapabilities)
      .catch((error) => setCapabilityError(error.message))
    return () => window.removeEventListener('hashchange', syncPage)
  }, [])

  const [projectId] = useState(() => {
    const storedProjectId = localStorage.getItem('startpilot.project-id')
    if (storedProjectId) return storedProjectId
    const initialIdea = localStorage.getItem('startpilot.idea') || ''
    const newProjectId = `workspace-${(initialIdea || 'new-startup').toLowerCase().replace(/[^a-z0-9]+/g, '-').slice(0, 36)}`
    localStorage.setItem('startpilot.project-id', newProjectId)
    return newProjectId
  })

  useEffect(() => {
    let active = true
    getProjectAgentRuns(projectId)
      .then((runs) => {
        if (!active || hasSubmittedRunRef.current) return
        const completedRuns = runs.filter(
          (run) => run.status === 'completed' && run.result,
        )
        const latestRun = (agentIds) =>
          completedRuns.find((run) => agentIds.includes(run.agent_id))

        const validationRun = latestRun([
          'full_validation_workflow',
          'startup_validation',
        ])
        const latestResearchRun = latestRun([
          'research_market_intelligence',
          'full_validation_workflow',
        ])
        const latestRagRuns = completedRuns
          .filter((run) => run.agent_id === 'ai_research_assistant_rag')
          .reverse()

        if (validationRun) {
          const result = validationRun.result
          setValidationReport(
            validationRun.agent_id === 'full_validation_workflow'
              ? result
              : {
                  project_id: validationRun.project_id,
                  briefing: {},
                  startup_validation: result,
                },
          )
          setLastSubmittedIdea(
            result.startup_validation?.startup_idea || result.startup_idea || '',
          )
        }

        if (latestResearchRun) {
          const result = latestResearchRun.result
          setResearchReport(
            latestResearchRun.agent_id === 'full_validation_workflow'
              ? result.briefing?.research_intelligence || null
              : result,
          )
        }

        setChatMessages(
          latestRagRuns.flatMap((run) => {
            const report = run.result
            if (!report?.query) return []
            return [
              { id: `${run.run_id}-user`, role: 'user', text: report.query },
              { id: run.run_id, role: 'assistant', report },
            ]
          }),
        )
      })
      .catch((error) => {
        if (active) setGlobalError(error.message)
      })

    return () => {
      active = false
    }
  }, [projectId])

  useEffect(() => {
    setChatMessages([])
    setChatError('')
  }, [projectId])

  function navigate(nextPage) {
    setPage(nextPage)
    window.location.hash = nextPage
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  function updateField(setter, storageKey, value) {
    setter(value)
    localStorage.setItem(storageKey, value)
    setGlobalError('')
  }

  async function submitValidation(event, stayOnOverview = false) {
    event.preventDefault()
    if (pendingRunsRef.current.has('validation')) return
    if (idea.trim().length < 3) {
      setGlobalError('Describe your business idea before starting research.')
      return
    }

    pendingRunsRef.current.add('validation')
    hasSubmittedRunRef.current = true
    const marketQuery = targetMarket.trim() || idea.trim()
    setGlobalLoading(true)
    setGlobalError('')
    try {
      const report = await runFullValidation({
        project_id: projectId,
        startup_idea: idea.trim(),
        target_market: marketQuery,
        target_customer: targetCustomer.trim() || null,
        geography: geography.trim() || 'Global',
        competitors: splitList(competitors),
        keywords: [
          idea.trim(),
          targetCustomer.trim(),
          ...splitList(competitors),
          'existing companies and competing products',
          'competitor and customer discussions',
          'latest industry news and market developments',
        ].filter(Boolean),
        problem_statement: null,
        proposed_solution: null,
      })
      setValidationReport(report)
      setResearchReport(report.briefing?.research_intelligence || null)
      setLastSubmittedIdea(idea.trim())
      if (!stayOnOverview) navigate('validation')
    } catch (error) {
      setGlobalError(error.message)
    } finally {
      pendingRunsRef.current.delete('validation')
      setGlobalLoading(
        pendingRunsRef.current.has('validation') ||
          pendingRunsRef.current.has('research'),
      )
    }
  }

  async function submitResearch(event, question = '') {
    event?.preventDefault()
    if (pendingRunsRef.current.has('research')) return
    if (idea.trim().length < 3) {
      setGlobalError('Add a startup idea before starting research.')
      return
    }

    pendingRunsRef.current.add('research')
    hasSubmittedRunRef.current = true
    const marketQuery = targetMarket.trim() || idea.trim()
    setGlobalLoading(true)
    setGlobalError('')
    try {
      const report = await runResearch({
        project_id: projectId,
        startup_idea: idea.trim(),
        target_market: marketQuery,
        target_customer: targetCustomer.trim() || null,
        geography: geography.trim() || 'Global',
        competitors: splitList(competitors),
        keywords: [
          question.trim(),
          targetCustomer.trim(),
          'existing companies and competing products',
          'latest industry news and market developments',
        ].filter(Boolean),
      })
      setResearchReport(report)
    } catch (error) {
      setGlobalError(error.message)
    } finally {
      pendingRunsRef.current.delete('research')
      setGlobalLoading(
        pendingRunsRef.current.has('validation') ||
          pendingRunsRef.current.has('research'),
      )
    }
  }

  async function submitChat(event, query) {
    event?.preventDefault()
    if (pendingRunsRef.current.has('rag')) return
    const prompt = query.trim()
    if (prompt.length < 2) {
      setChatError('Ask a question with at least two characters.')
      return
    }

    pendingRunsRef.current.add('rag')
    hasSubmittedRunRef.current = true
    const turnId = `${Date.now()}`
    setChatMessages((messages) => [...messages, { id: turnId, role: 'user', text: prompt }])
    setChatLoading(true)
    setChatError('')
    try {
      const report = await runRagAssistant({
        project_id: projectId,
        query: prompt,
        capabilities: ['startup_knowledge_base', 'ai_reports', 'citations'],
      })
      setChatMessages((messages) => [...messages, { id: `${turnId}-answer`, role: 'assistant', report }])
    } catch (error) {
      setChatError(error.message)
    } finally {
      pendingRunsRef.current.delete('rag')
      setChatLoading(false)
    }
  }

  if (page === 'landing') {
    return <LandingPage onNavigate={navigate} />
  }
  if (page === 'signup' || page === 'signin') {
    return <AuthPage page={page} onNavigate={navigate} />
  }

  return (
    <Workspace
      page={page}
      onNavigate={navigate}
      idea={idea}
      setIdea={(value) => updateField(setIdea, 'startpilot.idea', value)}
      targetMarket={targetMarket}
      setTargetMarket={(value) => updateField(setTargetMarket, 'startpilot.market', value)}
      targetCustomer={targetCustomer}
      setTargetCustomer={(value) => updateField(setTargetCustomer, 'startpilot.customer', value)}
      geography={geography}
      setGeography={(value) => updateField(setGeography, 'startpilot.geography', value)}
      competitors={competitors}
      setCompetitors={setCompetitors}
      validationReport={validationReport}
      researchReport={researchReport}
      projectId={projectId}
      chatMessages={chatMessages}
      chatError={chatError}
      chatLoading={chatLoading}
      capabilities={capabilities}
      capabilityError={capabilityError}
      error={globalError}
      loading={globalLoading}
      submitValidation={submitValidation}
      submitResearch={submitResearch}
      submitChat={submitChat}
    />
  )
}

function splitList(value) {
  return value.split(',').map((item) => item.trim()).filter(Boolean)
}

function BrandMark({ onClick }) {
  return (
    <button className="brand-mark" onClick={onClick} aria-label="Startpilot home">
      <span>startpilot</span>
      <small>A LITTLE MORE CLARITY.</small>
    </button>
  )
}

function LandingPage({ onNavigate }) {
  return (
    <div className="landing-page">
      <header className="landing-nav">
        <BrandMark onClick={() => onNavigate('landing')} />
        <nav aria-label="Main navigation">
          <a href="#how-it-works">How it works</a>
          <a href="#workspace">The workspace</a>
          <a href="#approach">Our approach</a>
          <button className="text-button" onClick={() => onNavigate('signin')}>Sign in</button>
          <button className="button button-primary button-small" onClick={() => onNavigate('overview')}>
            Start your workspace <Icon name="external" size={14} />
          </button>
        </nav>
      </header>

      <main>
        <section className="landing-hero">
          <div className="landing-copy">
            <Eyebrow>LESS GUESSWORK. MORE GROUNDWORK.</Eyebrow>
            <h1>Your idea deserves<br />a clearer next step.</h1>
            <p>A thinking partner and a working space for the messy middle of starting up. Turn questions into evidence, and evidence into a plan.</p>
            <div className="landing-actions">
              <button className="button button-primary" onClick={() => onNavigate('overview')}>
                Start your workspace <Icon name="external" size={15} />
              </button>
              <a className="inline-link" href="#how-it-works">Explore how it works ↓</a>
            </div>
            <small>For the first idea, the next decision, and everything in between.</small>
          </div>
          <div className="landing-preview">
            <div className="preview-top"><span>startpilot</span><Badge tone="sage">Fieldwork · Example workspace</Badge></div>
            <Eyebrow>IDEA VALIDATION</Eyebrow>
            <h2>First, prove the problem.</h2>
            <div className="preview-idea">
              <Eyebrow>THE WORKING HYPOTHESIS</Eyebrow>
              <p>Independent studios need a simpler way to manage client handoffs.</p>
              <Badge tone="neutral">Founder input · Not yet validated</Badge>
            </div>
            <div className="preview-columns">
              <div><strong>What you know</strong><span>Target customer defined</span><span>Problem written down</span></div>
              <div><strong>What to test</strong><span>How often the problem occurs</span><span>Willingness to pay</span></div>
            </div>
            <div className="preview-footer"><span><Eyebrow>NEXT USEFUL MOVE</Eyebrow>Plan five customer conversations</span><button onClick={() => onNavigate('validation')}>Open experiment ↗</button></div>
          </div>
        </section>

        <section className="landing-band" id="how-it-works">
          <div><h2>Not another answer.<br />A way to move forward.</h2></div>
          <p>A connected loop, from your first question to your next decision.</p>
          <div className="steps-row">
            <Step number="01" title="Ask something real" text="Frame the assumption that matters most." />
            <Step number="02" title="Follow the evidence" text="Keep sources, findings and unknowns together." />
            <Step number="03" title="Make your next move" text="Turn a decision into a task you can act on." />
          </div>
        </section>

        <section className="landing-section">
          <div className="section-copy">
            <Eyebrow>01 / FIND YOUR FOOTING</Eyebrow>
            <h2>Pressure-test the idea.<br />Not your optimism.</h2>
            <p>Separate what you know from what you hope. Define your customer, record the risky assumptions, and design a small experiment before making a big bet.</p>
            <button className="inline-link" onClick={() => onNavigate('validation')}>Explore Idea Validation ↗</button>
          </div>
          <div className="experiment-card">
            <div className="card-heading"><Eyebrow>EXPERIMENT 01</Eyebrow><Badge tone="sage">Planned</Badge></div>
            <h3>Listen before you build.</h3>
            <Detail label="QUESTION" value="Where do client handoffs break down?" />
            <Detail label="METHOD" value="Five open-ended customer interviews" />
            <Detail label="DECISION RULE" value="Look for repeated, specific examples—not polite interest." />
            <small>No findings yet. The next step is a conversation.</small>
          </div>
        </section>

        <section className="landing-section landing-section-cards" id="workspace">
          <div className="section-heading">
            <Eyebrow>02 / GET BEYOND THE GUESS</Eyebrow>
            <h2>A wider view. A stronger point of view.</h2>
          </div>
          <div className="landing-card-grid">
            <FeatureCard title="Follow the evidence." text="Explore detailed web research, public social signals, citations, and evidence gaps." link="Open Research Studio" onClick={() => onNavigate('research')} />
            <FeatureCard title="Ask your research." text="Chat with answers grounded in documents saved to your startup workspace." link="Open Research Chat" onClick={() => onNavigate('chat')} />
            <FeatureCard title="Keep sources together." text="Upload research files and organize them in project folders." link="Open Files & Folders" onClick={() => onNavigate('files')} />
          </div>
        </section>

        <section className="landing-band landing-work" id="approach">
          <h2>One idea. One connected research workspace.</h2>
          <p>Bring your idea in, follow public evidence, organize your sources, and ask grounded questions.</p>
          <div className="work-grid">
            {[
              ['01', 'Idea intake', 'Set your startup context'],
              ['02', 'Web research', 'Review dated citations'],
              ['03', 'Social signals', 'See public conversations'],
              ['04', 'Project files', 'Organize evidence in folders'],
              ['05', 'Research chat', 'Ask about saved sources'],
              ['06', 'Validation', 'Separate facts from unknowns'],
            ].map(([number, title, detail]) => <div key={title}><Eyebrow>{number}</Eyebrow><strong>{title}</strong><small>{detail}</small></div>)}
          </div>
        </section>

        <section className="landing-principles">
          <h2>A thinking partner.<br />Not an autopilot.</h2>
          <div>
            <Principle title="Evidence, not confidence theatre." text="Sources, dates, assumptions and unknowns stay visible. No unexplained startup score." />
            <Principle title="Your approval comes first." text="Review important changes before they affect your workspace or an external service." />
            <Principle title="Uncertainty is useful information." text="Missing or conflicting evidence is something to investigate—not something to hide." />
          </div>
        </section>
      </main>
      <footer className="landing-footer">
        <h2>You don't need every answer.<br />Just a better place to start.</h2>
        <button className="button button-light" onClick={() => onNavigate('overview')}>Start your workspace ↗</button>
        <div><BrandMark onClick={() => onNavigate('landing')} /><span>© 2026 Startpilot · Privacy · Terms</span><button className="text-button" onClick={() => onNavigate('signin')}>Sign in</button></div>
      </footer>
    </div>
  )
}

function AuthPage({ page, onNavigate }) {
  const isSignup = page === 'signup'
  const [notice, setNotice] = useState('')
  return (
    <main className="auth-page">
      <div className="auth-top">
        <BrandMark onClick={() => onNavigate('landing')} />
        <button className="text-button" onClick={() => onNavigate('landing')}>← Back to home</button>
        <span>{isSignup ? 'Already have an account?' : 'New to Startpilot?'} <button className="text-button" onClick={() => onNavigate(isSignup ? 'signin' : 'signup')}>{isSignup ? 'Sign in' : 'Create an account'} ↗</button></span>
      </div>
      <div className="auth-grid">
        <section className="auth-story">
          <Eyebrow>A LITTLE MORE CLARITY.</Eyebrow>
          <h1>{isSignup ? 'Big ideas start with honest questions.' : 'Your next move is waiting for you.'}</h1>
          <p>{isSignup ? 'A place to test your thinking, follow the evidence and put one useful thing in motion.' : 'Return to your research, revisit a decision, and keep the important work moving.'}</p>
          <div className="auth-note">
            <Eyebrow>{isSignup ? 'YOUR FIRST CHAPTER' : 'EVERYTHING, IN CONTEXT'}</Eyebrow>
            {(isSignup ? ['Bring an idea|A rough thought is enough to begin.', 'Name the unknowns|Separate assumptions from evidence.', 'Take a useful step|Make a plan you can actually act on.'] : ['The questions you saved|Research stays with its startup.', 'The thinking behind a decision|Keep the why—not just the what.', 'The work still ahead|Turn priorities into a next action.']).map((item, index) => {
              const [title, text] = item.split('|')
              return <div className="auth-note-row" key={title}><span>0{index + 1}</span><div><strong>{title}</strong><small>{text}</small></div></div>
            })}
          </div>
          <h3>Not an autopilot. A thinking partner.</h3>
          <small>Your judgement stays at the centre.</small>
        </section>
        <form className="auth-form" onSubmit={(event) => { event.preventDefault(); setNotice('Authentication is not connected to this backend yet. You can continue into the example workspace.')}}>
          <h2>{isSignup ? 'A place for your next chapter.' : 'Good to have you back.'}</h2>
          <p>{isSignup ? 'Create your account. Then make the idea your own.' : 'Sign in to your startup workspace.'}</p>
          {isSignup && <FormField label="Your name" placeholder="What should I call you?" />}
          <FormField label="Email address" type="email" placeholder="you@example.com" required />
          <FormField label="Password" type="password" placeholder={isSignup ? 'Create a password' : 'Enter your password'} required />
          {!isSignup && <label className="checkbox-line"><input type="checkbox" /> Keep me signed in <button type="button" className="text-button">Forgot password?</button></label>}
          {notice && <p className="notice-box">{notice}</p>}
          <button className="button button-primary button-wide" type="submit">{isSignup ? 'Create your account' : 'Sign in'} ↗</button>
          <small>{isSignup ? 'By creating an account, you agree to the Terms and acknowledge the Privacy Policy.' : 'Use the email associated with your workspace.'}</small>
          {notice && <button className="button button-outline button-wide" type="button" onClick={() => onNavigate('overview')}>Continue to example workspace</button>}
        </form>
      </div>
      <div className="auth-bottom"><span>© 2026 Startpilot</span><span>Privacy　 Terms　 Need help?</span></div>
    </main>
  )
}

function Workspace({
  page, onNavigate, idea, setIdea, targetMarket, setTargetMarket, targetCustomer,
  setTargetCustomer, geography, setGeography, competitors, setCompetitors,
  validationReport, researchReport, lastSubmittedIdea, projectId, chatMessages, chatError,
  chatLoading, capabilities, capabilityError, error, loading, submitValidation,
  submitResearch, submitChat,
}) {
  const currentNav = NAV_ITEMS.find((item) => item.id === page)
  return (
    <div className="workspace-shell">
      <aside className="sidebar">
        <BrandMark onClick={() => onNavigate('overview')} />
        <button className="workspace-switcher">
          <span><strong>Fieldwork</strong><small>{idea ? 'Your startup workspace' : 'Start a workspace'}</small></span>
          <span aria-hidden="true">⌄</span>
        </button>
        <nav className="sidebar-nav" aria-label="Workspace navigation">
          {NAV_ITEMS.map((item) => (
            <button key={item.id} className={`nav-item ${page === item.id ? 'active' : ''}`} onClick={() => onNavigate(item.id)}>
              <Icon name={item.icon} size={17} /><span>{item.label}</span>
            </button>
          ))}
        </nav>
        <div className="sidebar-note">
          <p>Evidence, organized.</p>
          <small>Research, public signals, and project sources stay together.</small>
        </div>
      </aside>

      <header className="workspace-topbar">
        <div className="breadcrumbs"><span>Fieldwork</span><span>/</span><strong>{currentNav?.label || 'Overview'}</strong></div>
        <div className="topbar-actions">
          <div className={`api-indicator ${capabilities ? 'online' : capabilityError ? 'offline' : ''}`} title={capabilityError || 'Connected to backend'}>
            <span />{capabilities ? 'Connected' : capabilityError ? 'Offline' : 'Checking'}
          </div>
        </div>
      </header>

      <main className="workspace-main">
        {page === 'overview' && <OverviewPage idea={idea} setIdea={setIdea} targetMarket={targetMarket} setTargetMarket={setTargetMarket} targetCustomer={targetCustomer} setTargetCustomer={setTargetCustomer} geography={geography} setGeography={setGeography} competitors={competitors} setCompetitors={setCompetitors} validationReport={validationReport} lastSubmittedIdea={lastSubmittedIdea} error={error} loading={loading} onSubmit={submitValidation} onNavigate={onNavigate} />}
        {page === 'validation' && <ValidationPage idea={idea} setIdea={setIdea} targetMarket={targetMarket} setTargetMarket={setTargetMarket} targetCustomer={targetCustomer} setTargetCustomer={setTargetCustomer} geography={geography} setGeography={setGeography} competitors={competitors} setCompetitors={setCompetitors} report={validationReport} error={error} loading={loading} onSubmit={submitValidation} />}
        {page === 'research' && <ResearchPage idea={idea} targetMarket={targetMarket} report={researchReport} error={error} loading={loading} onSubmit={submitResearch} />}
        {page === 'chat' && <ChatPage messages={chatMessages} error={chatError} loading={chatLoading} onSubmit={submitChat} onNavigate={onNavigate} />}
        {page === 'files' && <FilesPage projectId={projectId} />}
        {!['overview', 'validation', 'research', 'chat', 'files'].includes(page) && <OverviewPage idea={idea} setIdea={setIdea} targetMarket={targetMarket} setTargetMarket={setTargetMarket} targetCustomer={targetCustomer} setTargetCustomer={setTargetCustomer} geography={geography} setGeography={setGeography} competitors={competitors} setCompetitors={setCompetitors} validationReport={validationReport} lastSubmittedIdea={lastSubmittedIdea} error={error} loading={loading} onSubmit={submitValidation} onNavigate={onNavigate} />}
      </main>

      {capabilityError && <div className="connection-banner" role="status">Backend connection unavailable: {capabilityError}</div>}
    </div>
  )
}

function OverviewPage({
  idea, setIdea, targetMarket, setTargetMarket, targetCustomer, setTargetCustomer,
  geography, setGeography, competitors, setCompetitors, validationReport,
  lastSubmittedIdea, error, loading, onSubmit, onNavigate,
}) {
  return (
    <div className="page-content prompt-dashboard">
      <header className="prompt-welcome">
        <Badge tone="sage">STARTUP RESEARCH ASSISTANT</Badge>
        <h1>What are you building?</h1>
        <p>Describe the idea in your own words. I’ll research comparable companies and products, competitor positioning, public discussions, recent news, and the evidence gaps.</p>
      </header>

      <form className="idea-chat-composer" onSubmit={(event) => onSubmit(event, true)}>
        <label className="visually-hidden" htmlFor="idea-research-prompt">Describe your business idea</label>
        <textarea
          id="idea-research-prompt"
          value={idea}
          onChange={(event) => setIdea(event.target.value)}
          minLength={3}
          required
          placeholder="I’m thinking about building… Who is it for, what problem does it solve, and what would the product do?"
        />
        <details className="prompt-context-details">
          <summary>Add research context (optional)</summary>
          <div className="field-grid">
            <FormField label="Target market" value={targetMarket} onChange={setTargetMarket} placeholder="Leave blank to use the idea as context" />
            <FormField label="Target customer" value={targetCustomer} onChange={setTargetCustomer} placeholder="Who experiences the problem?" />
            <FormField label="Geography" value={geography} onChange={setGeography} placeholder="Global" />
            <FormField label="Known competitors or alternatives" value={competitors} onChange={setCompetitors} placeholder="Separate names with commas" />
          </div>
        </details>
        {error && <ErrorBanner message={error} />}
        <div className="prompt-composer-footer">
          <small role={loading ? 'status' : undefined} aria-live={loading ? 'polite' : undefined}>
            {loading
              ? 'Running research, social intelligence, and startup validation. This can take a few minutes.'
              : 'Web research and public social signals run alongside startup validation. Results include citations, coverage notes, and unknowns.'}
          </small>
          <button className="button button-primary" disabled={loading || idea.trim().length < 3}>
            {loading ? <><Spinner /> Researching your idea…</> : <>Research this idea <Icon name="arrow" size={16} /></>}
          </button>
        </div>
      </form>

      <div className="research-scope-row" aria-label="Research topics">
        <span>Research includes</span>
        {['Companies & products', 'Competitor discussions', 'Latest news', 'Public social signals', 'Source links & gaps'].map((topic) => <Badge key={topic} tone="neutral">{topic}</Badge>)}
      </div>

      {validationReport ? (
        <section className="prompt-results">
          <div className="prompt-results-heading">
            <div><Eyebrow>CONNECTED RESEARCH</Eyebrow><h2>Evidence about your idea.</h2><p>{lastSubmittedIdea || idea}</p></div>
            <div className="prompt-results-actions">
              <Badge tone="sage">{validationReport.briefing?.total_citations || 0} citations</Badge>
              <button className="text-button" onClick={() => onNavigate('validation')}>Open full report ↗</button>
            </div>
          </div>
          <ResearchAgentResults report={validationReport} />
        </section>
      ) : (
        <section className="prompt-first-run">
          <div><Icon name="search" size={19} /><strong>Find existing companies and products</strong><small>Compare how current businesses approach the same problem.</small></div>
          <div><Icon name="chat" size={19} /><strong>Listen to public discussions</strong><small>Review available community conversations and competitor signals.</small></div>
          <div><Icon name="book" size={19} /><strong>Follow recent news</strong><small>See dated sources, market developments, and evidence limitations.</small></div>
        </section>
      )}

      <div className="prompt-shortcuts">
        <button onClick={() => onNavigate('files')}>Add research files <Icon name="arrow" size={14} /></button>
        <button onClick={() => onNavigate('chat')}>Chat with saved sources <Icon name="arrow" size={14} /></button>
        <button onClick={() => onNavigate('research')}>Ask a focused web question <Icon name="arrow" size={14} /></button>
      </div>
    </div>
  )
}

function ResearchAgentResults({ report }) {
  const [activeTab, setActiveTab] = useState('overview')
  const startup = report?.startup_validation || {}
  const validation = startup.idea_validation
  const briefing = report?.briefing || {}
  const research = briefing.research_intelligence
  const social = briefing.social_intelligence
  const citations = [
    ...(startup.citations || []),
    ...(research?.citations || []),
    ...(social?.citations || []),
  ]
  const uniqueCitations = [...new Map(citations.filter((item) => item?.source_id).map((item) => [item.source_id, item])).values()]
  const evidenceCount = [
    startup.evidence_items,
    research?.evidence_items,
    social?.evidence_items,
  ].reduce((total, items) => total + (items?.length || 0), 0)
  const openItemsCount = [
    research?.gap_analysis,
    startup.unknowns,
    research?.unknowns,
    social?.unknowns,
    validation?.critical_unknowns,
    startup.problem_solution_fit?.unaddressed_gaps,
  ].reduce((total, items) => total + (items?.length || 0), 0)
  const stageRows = [
    ['Public web research', research, research?.metadata],
    ['Public social signals', social, social?.metadata],
    ['Startup validation', startup.idea_validation, startup.metadata],
  ]
  const evidenceReports = [
    { label: 'Validation', report: startup },
    { label: 'Web research', report: research },
    { label: 'Social intelligence', report: social },
  ]

  return (
    <section className="research-agent-results">
      <div className="research-metric-grid" aria-label="Research report summary">
        <ResearchMetric label="Sources" value={uniqueCitations.length} detail="linked citations" />
        <ResearchMetric label="Evidence" value={evidenceCount} detail="classified claims" />
        <ResearchMetric label="Companies & alternatives" value={(research?.competitor_analysis?.length || 0) + (research?.existing_solutions?.length || 0)} detail="identified profiles" />
        <ResearchMetric label="Social signals" value={countSocialSignals(social)} detail="public discussions" />
        <ResearchMetric label="Open questions" value={openItemsCount} detail="gaps & unknowns" />
      </div>

      <section className="research-pipeline" aria-label="Research workflow stages">
        {stageRows.map(([title, result, metadata], index) => {
          const state = getAgentStageState(result, metadata)
          return (
          <article className={`pipeline-stage ${state.tone === 'sage' ? 'pipeline-stage-ready' : state.tone !== 'neutral' ? 'pipeline-stage-attention' : ''}`} key={title}>
            <span className="pipeline-stage-number">0{index + 1}</span>
            <div>
              <div className="card-heading"><strong>{title}</strong><Badge tone={state.tone}>{state.label}</Badge></div>
              <small>{metadata?.duration_ms != null ? `Completed in ${(metadata.duration_ms / 1000).toFixed(1)}s` : 'Timing unavailable'}</small>
            </div>
          </article>
          )
        })}
      </section>

      <nav className="tab-row report-tab-row" aria-label="Research report sections">
        {RESEARCH_RESULT_TABS.map(([id, label]) => (
          <button
            type="button"
            className={activeTab === id ? 'selected' : ''}
            key={id}
            onClick={() => setActiveTab(id)}
            aria-pressed={activeTab === id}
          >
            {label}
          </button>
        ))}
      </nav>

      <div className="research-tab-panel" key={activeTab}>
        {activeTab === 'overview' && (
          <div className="report-area">
            {validation?.executive_summary && (
              <section className="result-summary card-sage">
                <Eyebrow>EARLY READ · EVIDENCE-LED, NOT A VERDICT</Eyebrow>
                <h3>{validation.executive_summary}</h3>
                {validation.verdict && <Badge tone={validation.verdict === 'strong_evidence' ? 'sage' : 'amber'}>{validation.verdict.replaceAll('_', ' ')}</Badge>}
              </section>
            )}
            <div className="report-grid">
              <ResultList title="Signals across research" items={briefing.cross_signal_pain_points} fallback="No shared themes were returned across the research agents." />
              <ResultList title="Key risks to test" items={validation?.key_risks} fallback="No validation risks were returned." />
              <ResultList title="What remains unknown" items={validation?.critical_unknowns} fallback="No critical unknowns were returned." />
              <ResultList title="Verified facts" items={validation?.verified_facts} fallback="No items were classified as verified facts." />
            </div>
          </div>
        )}
        {activeTab === 'research' && (research ? <CustomerNeedsResults report={research} /> : <EmptyState title="No customer research report" text="The workflow did not return a web research report." />)}
        {activeTab === 'industry-market' && (research ? <IndustryMarketResults report={research} /> : <EmptyState title="No industry research report" text="The workflow did not return a web research report." />)}
        {activeTab === 'papers-tech' && (research ? <PapersTechnologyResults report={research} /> : <EmptyState title="No papers or technology report" text="The workflow did not return a web research report." />)}
        {activeTab === 'failure-evidence' && (research ? <StartupFailureEvidenceResults report={research} /> : <EmptyState title="No failure evidence report" text="The workflow did not return a web research report." />)}
        {activeTab === 'news-articles' && (research ? <NewsAndBlogResults report={research} /> : <EmptyState title="No news and articles report" text="The workflow did not return a web research report." />)}
        {activeTab === 'sources' && <SourceBrowser citations={citations} />}
        {activeTab === 'evidence' && <EvidenceReview reports={evidenceReports} defaultOpen />}
        {activeTab === 'companies' && <CompanyProductResults report={research} social={social} />}
        {activeTab === 'gaps' && <ResearchGapResults startup={startup} research={research} social={social} />}
        {activeTab === 'social' && (social ? <SocialIntelligenceResults report={social} /> : <EmptyState title="No social intelligence report" text="The workflow did not return a public social intelligence report." />)}
        {activeTab === 'validation' && (
          <div className="report-area">
            {validation && (
              <div className="result-summary card-sage">
                <div className="section-title-row"><h2>Startup validation</h2><Badge tone={validation.verdict === 'strong_evidence' ? 'sage' : 'amber'}>{validation.verdict?.replaceAll('_', ' ') || 'Partial result'}</Badge></div>
                <p>{validation.executive_summary}</p>
                <div className="report-grid">
                  <ResultList title="Strengths" items={validation.strengths} />
                  <ResultList title="Key assumptions" items={validation.key_assumptions} />
                  <ResultList title="Testable hypotheses" items={validation.testable_hypotheses} />
                </div>
              </div>
            )}
            {Object.keys(startup).length > 0 && <ValidationAssessmentDetails report={startup} />}
            {!validation && !Object.keys(startup).length && <EmptyState title="No validation assessment" text="The workflow did not return a startup validation report." />}
          </div>
        )}
      </div>
    </section>
  )
}

function getAgentStageState(result, metadata) {
  if (!result) return { label: 'No report', tone: 'neutral' }
  const statuses = Object.values(metadata?.provider_status || {})
  if (!statuses.length) return { label: 'Report ready', tone: 'sage' }
  const unavailable = statuses.filter((status) => status !== 'live')
  if (!unavailable.length) return { label: 'Report ready', tone: 'sage' }
  if (unavailable.length < statuses.length) return { label: 'Partial results', tone: 'amber' }
  return {
    label: 'Needs attention',
    tone: statuses.every((status) => status === 'error') ? 'red' : 'amber',
  }
}

function ResearchMetric({ label, value, detail }) {
  return (
    <article className="research-metric">
      <span>{label}</span>
      <strong>{value}</strong>
      <small>{detail}</small>
    </article>
  )
}

function CompanyProductResults({ report, social }) {
  const competitors = report?.competitor_analysis || []
  const candidates = report?.competitor_candidates || []
  const alternatives = report?.existing_solutions || []
  const productHuntLaunches = social?.product_hunt_launches || []
  const productHuntStatus = social?.metadata?.provider_status?.product_hunt

  return (
    <section className="report-area">
      <div className="section-title-row">
        <div><Eyebrow>MARKET LANDSCAPE</Eyebrow><h2>Companies and existing products.</h2></div>
        <Badge tone="neutral">{competitors.length + candidates.length + alternatives.length + productHuntLaunches.length} findings</Badge>
      </div>
      <p className="report-disclaimer">Similar companies, Product Hunt launches, and existing solutions are surfaced as research leads. Verify current positioning and relevance at the linked sources.</p>
      {report?.competitor_discovery_query && (
        <div className="failure-search-query"><strong>Discovery query</strong><span>{report.competitor_discovery_query}</span></div>
      )}
      {report?.competitor_discovery_query && (
        <section className="report-subsection">
          <h3>Potential competitor and company matches</h3>
          {candidates.length ? (
            <>
              <p className="report-disclaimer">These are search leads, not confirmed direct competitors. Review each source and decide whether the company serves the same customer and problem.</p>
              <div className="report-card-grid">
                {candidates.map((item) => (
                  <article className="panel report-card" key={item.citation_id}>
                    <div className="card-heading"><h3>{item.name}</h3><Badge tone="amber">Unverified match</Badge></div>
                    <small>{item.publisher || 'Publisher unavailable'}</small>
                    <p>{item.summary}</p>
                    {item.url && <a className="inline-link" href={item.url} target="_blank" rel="noreferrer">Review source ↗</a>}
                  </article>
                ))}
              </div>
            </>
          ) : <EmptyState title="No similar companies returned" text="The web search did not return candidate companies for this idea." />}
        </section>
      )}
      {competitors.length > 0 && (
        <section className="report-subsection">
          <h3>Company profiles</h3>
          <div className="report-card-grid">
            {competitors.map((item) => (
              <article className="panel report-card" key={item.name}>
                <div className="card-heading"><h3>{item.name}</h3><Badge tone="neutral">Research candidate</Badge></div>
                {item.website && <a className="inline-link" href={item.website} target="_blank" rel="noreferrer">Company website ↗</a>}
                <p>{item.history || item.target_customers || 'No profile summary was returned.'}</p>
                <p><strong>Products:</strong> {(item.products || []).join(' · ') || 'Not found'}</p>
                <p><strong>Target customers:</strong> {item.target_customers || 'Not found'}</p>
                <p><strong>Strengths:</strong> {(item.strengths || []).join(' · ') || 'Not found'}</p>
                <p><strong>Weaknesses:</strong> {(item.weaknesses || []).join(' · ') || 'Not found'}</p>
                <p><strong>Funding / future plans:</strong> {[item.funding_summary, item.future_plans].filter(Boolean).join(' · ') || 'Not found'}</p>
                {item.evidence_gaps?.length > 0 && <small>Evidence gaps: {item.evidence_gaps.join(' · ')}</small>}
              </article>
            ))}
          </div>
        </section>
      )}
      {alternatives.length > 0 && (
        <section className="report-subsection">
          <h3>Existing solutions and alternatives</h3>
          <div className="report-card-grid">
            {alternatives.map((item, index) => (
              <article className="panel report-card" key={`${item.name}-${index}`}>
                <div className="card-heading"><h3>{item.name}</h3><Badge tone="neutral">{item.category || 'Alternative'}</Badge></div>
                <p>{item.how_users_solve_today || 'No product summary was returned.'}</p>
                <ResultList title="Known limitations" items={item.limitations} fallback="No limitations were returned." />
                {item.switching_cost && <small>Switching cost: {item.switching_cost}</small>}
              </article>
            ))}
          </div>
        </section>
      )}
      {!alternatives.length && <EmptyState title="No existing solutions returned" text="No comparable products or workarounds were found in the current research results." />}
      <section className="report-subsection">
        <div className="section-title-row"><h3>Similar Product Hunt launches</h3>{productHuntStatus && <Badge tone={productHuntStatus === 'live' ? 'sage' : productHuntStatus === 'error' ? 'red' : 'amber'}>Product Hunt · {productHuntStatus}</Badge>}</div>
        {productHuntLaunches.length ? (
          <div className="report-card-grid">
            {productHuntLaunches.map((item) => (
              <article className="panel report-card" key={item.citation_id}>
                <div className="card-heading"><Badge tone="amber">Launch lead</Badge>{item.launched_at && <small>{formatDate(item.launched_at)}</small>}</div>
                <h3>{item.name}</h3>
                {item.tagline && <p><strong>{item.tagline}</strong></p>}
                {item.description && <p>{item.description}</p>}
                <small>{[
                  item.votes_count ? `${item.votes_count} votes` : null,
                  item.comments_count ? `${item.comments_count} comments` : null,
                  item.reviews_count ? `${item.reviews_count} reviews` : null,
                  item.reviews_rating != null ? `${item.reviews_rating} rating` : null,
                ].filter(Boolean).join(' · ') || 'Engagement details unavailable'}</small>
                {item.topics?.length > 0 && <p><strong>Topics:</strong> {item.topics.join(' · ')}</p>}
                {item.matched_terms?.length > 0 && <p><strong>Matched idea terms:</strong> {item.matched_terms.join(' · ')}</p>}
                {item.makers?.length > 0 && <small>Makers: {item.makers.join(', ')}</small>}
                <div className="report-source-links">
                  {item.url && <a className="inline-link" href={item.url} target="_blank" rel="noreferrer">Product Hunt page ↗</a>}
                  {item.website && <a className="inline-link" href={item.website} target="_blank" rel="noreferrer">Product website ↗</a>}
                </div>
              </article>
            ))}
          </div>
        ) : <EmptyState title="No similar Product Hunt launches returned" text="Check Product Hunt provider status and search coverage; the source may have no matching launches." />}
      </section>
    </section>
  )
}

function ResearchGapResults({ startup, research, social }) {
  const gaps = research?.gap_analysis || []
  const unknowns = [
    ...(startup.unknowns || []).map((item) => ({ ...item, source: 'Validation' })),
    ...(research?.unknowns || []).map((item) => ({ ...item, source: 'Web research' })),
    ...(social?.unknowns || []).map((item) => ({ ...item, source: 'Social intelligence' })),
  ]
  const unaddressedGaps = startup.problem_solution_fit?.unaddressed_gaps || []
  const criticalUnknowns = startup.idea_validation?.critical_unknowns || []
  const openItemCount = gaps.length + unknowns.length + unaddressedGaps.length + criticalUnknowns.length

  return (
    <section className="report-area">
      <div className="section-title-row">
        <div><Eyebrow>UNRESOLVED EVIDENCE</Eyebrow><h2>Gaps and questions to investigate.</h2></div>
        <Badge tone="amber">{openItemCount} open items</Badge>
      </div>
      <p className="report-disclaimer">An empty result means the agent returned no structured item; it does not mean the risk is resolved.</p>
      {gaps.length > 0 && (
        <div className="report-card-grid">
          {gaps.map((item, index) => (
            <article className="panel report-card" key={`${item.gap_area}-${index}`}>
              <div className="card-heading"><h3>{item.gap_area}</h3><Badge tone="amber">{item.severity || 'Unrated'}</Badge></div>
              <p><strong>Current state:</strong> {item.current_market_state || 'Not reported'}</p>
              <p><strong>Desired state:</strong> {item.desired_state || 'Not reported'}</p>
            </article>
          ))}
        </div>
      )}
      <div className="report-grid">
        <ResultList title="Unaddressed problem–solution gaps" items={unaddressedGaps} fallback="No unaddressed fit gaps were returned." />
        <ResultList title="Critical validation unknowns" items={criticalUnknowns} fallback="No critical unknowns were returned." />
        <ResultList title="Unknowns and research questions" items={unknowns.map((item) => `${item.source}: ${item.topic}: ${item.question} · ${item.impact} impact${item.suggested_experiment ? ` · Suggested experiment: ${item.suggested_experiment}` : ''}`)} fallback="No structured unknowns were returned." />
      </div>
    </section>
  )
}

function ValidationPage({ idea, setIdea, targetMarket, setTargetMarket, targetCustomer, setTargetCustomer, geography, setGeography, competitors, setCompetitors, report, error, loading, onSubmit }) {
  const [editing, setEditing] = useState(!idea)
  const validation = report?.startup_validation?.idea_validation
  return (
    <div className="page-content">
      <PageIntro eyebrow="FIELDWORK / IDEA STAGE" title="First, prove the problem." subtitle="Make the assumptions visible. Find the smallest experiment that can change your mind.">
        <button className="button button-outline" onClick={() => setEditing(!editing)}>{editing ? 'Close editor' : 'Edit idea'}</button>
      </PageIntro>
      {editing ? (
        <form className="idea-form card-sage" onSubmit={onSubmit}>
          <div className="card-heading"><Eyebrow>YOUR WORKING IDEA</Eyebrow><span className="muted">Founder input · Not independently validated</span></div>
          <label className="field-label">What are you thinking of building?
            <textarea required minLength={3} value={idea} onChange={(event) => setIdea(event.target.value)} placeholder="Describe the product, service, or customer problem in your own words." />
          </label>
          <div className="field-grid">
            <FormField label="Target market" value={targetMarket} onChange={setTargetMarket} placeholder="e.g. tools for independent studios" required />
            <FormField label="Target customer" value={targetCustomer} onChange={setTargetCustomer} placeholder="Who experiences the problem?" />
            <FormField label="Geography" value={geography} onChange={setGeography} placeholder="Global" />
            <FormField label="Known competitors or alternatives" value={competitors} onChange={setCompetitors} placeholder="Separate names with commas" />
          </div>
          {error && <ErrorBanner message={error} />}
          <div className="form-footer"><small>Your input is treated as a hypothesis until evidence supports it.</small><button className="button button-primary" disabled={loading}>{loading ? <><Spinner /> Working through the idea…</> : <>Run validation workflow <Icon name="arrow" size={16} /></>}</button></div>
        </form>
      ) : (
        <section className="card-sage idea-summary">
          <div className="card-heading"><Eyebrow>THE WORKING IDEA</Eyebrow><Badge tone="sage">Founder input</Badge></div>
          <h2>{idea}</h2>
          <div className="idea-meta-grid"><Detail label="TARGET CUSTOMER" value={targetCustomer || 'Not specified'} /><Detail label="TARGET MARKET" value={targetMarket || 'Not specified'} /><Detail label="GEOGRAPHY" value={geography || 'Global'} /></div>
          <p className="footnote">These statements come from founder input, not independently validated findings.</p>
          <button className="button button-primary" onClick={() => setEditing(true)}>{loading ? 'Reviewing…' : 'Edit your working idea'}</button>
        </section>
      )}
      {report ? <ValidationResults report={report} /> : <EmptyState title="A report is not a verdict." text="Run the workflow to receive web research and public community signals alongside a validation assessment. Sources, assumptions, conflicts and unknowns remain visible." />}
      <WorkflowNote />
    </div>
  )
}

function ValidationResults({ report, compact = false, onNavigate }) {
  const startup = report?.startup_validation || {}
  const validation = startup.idea_validation
  const briefing = report?.briefing
  const research = briefing?.research_intelligence
  const social = briefing?.social_intelligence
  const citations = [
    ...(startup.citations || []),
    ...(research?.citations || []),
    ...(social?.citations || []),
  ]
  if (!validation && !research && !social) return null

  if (compact) {
    return (
      <section className="results-section compact-results">
        <div className="section-title-row">
          <div><Eyebrow>YOUR LATEST ASSESSMENT</Eyebrow><h2>What stands up—and what doesn't yet.</h2></div>
          <Badge tone={validation?.verdict === 'strong_evidence' ? 'sage' : 'amber'}>{validation?.verdict?.replaceAll('_', ' ') || 'Partial result'}</Badge>
        </div>
        {validation?.executive_summary && <p className="compact-summary">{validation.executive_summary}</p>}
        <div className="report-metrics">
          <span>{citations.length} source citations</span>
          <span>{research?.competitor_analysis?.length || 0} competitor profiles</span>
          <span>{countSocialSignals(social)} public social signals</span>
        </div>
        <button className="inline-link" onClick={() => onNavigate?.('validation')}>Review web, social, and validation details ↗</button>
      </section>
    )
  }

  return (
    <section className="results-section">
      <div className="section-title-row">
        <div><Eyebrow>YOUR LATEST ASSESSMENT</Eyebrow><h2>What stands up—and what doesn't yet.</h2></div>
        <Badge tone={validation?.verdict === 'strong_evidence' ? 'sage' : 'amber'}>{validation?.verdict?.replaceAll('_', ' ') || 'Partial result'}</Badge>
      </div>
      {validation && (
        <div className="result-summary card-sage">
          <h3>{validation.executive_summary}</h3>
          <div className="result-lists">
            <ResultList title="Strengths" items={validation.strengths} />
            <ResultList title="Key risks" items={validation.key_risks} />
            <ResultList title="Still unknown" items={validation.critical_unknowns} />
            <ResultList title="Verified facts" items={validation.verified_facts} />
            <ResultList title="Assumptions" items={validation.key_assumptions} />
            <ResultList title="Testable hypotheses" items={validation.testable_hypotheses} />
          </div>
        </div>
      )}
      {(startup.idea_validation || startup.problem_solution_fit || startup.product_market_fit_score || startup.recommendations?.length || startup.customer_personas?.length || startup.lean_canvas || startup.business_model_canvas) && <ValidationAssessmentDetails report={startup} />}
      {research && <ResearchIntelligenceResults report={research} />}
      {social && <SocialIntelligenceResults report={social} />}
      <EvidenceReview reports={[
        { label: 'Validation', report: startup },
        { label: 'Web research', report: research },
        { label: 'Social intelligence', report: social },
      ]} />
      <CitationList citations={citations} />
      {import.meta.env.DEV && (
        <details className="raw-report">
          <summary>Inspect the complete API report</summary>
          <pre>{JSON.stringify(report, null, 2)}</pre>
        </details>
      )}
    </section>
  )
}

function ValidationAssessmentDetails({ report }) {
  const validation = report.idea_validation
  const fit = report.problem_solution_fit
  const score = report.product_market_fit_score
  const canvases = [
    ['Lean Canvas', report.lean_canvas],
    ['Business Model Canvas', report.business_model_canvas],
  ].filter(([, canvas]) => canvas)
  const recommendations = report.recommendations || []
  const personas = report.customer_personas || []

  return (
    <details className="report-details">
      <summary>Full validation detail · {personas.length} customer personas · {recommendations.length} next steps</summary>
      <div className="report-details-body">
        <div className="report-metrics">
          <span>Assessment {report.assessment_id || 'completed'}</span>
          {report.revision && <span>Revision {report.revision}</span>}
          {report.metadata?.duration_ms != null && <span>Completed in {(report.metadata.duration_ms / 1000).toFixed(1)}s</span>}
        </div>
        {validation?.clarifying_questions?.length > 0 && (
          <div className="report-card-grid">
            {validation.clarifying_questions.map((item, index) => (
              <article className="panel report-card" key={`${item.field}-${index}`}>
                <Eyebrow>{item.priority || 'FOLLOW-UP'} · {item.field || 'CLARIFY'}</Eyebrow>
                <h3>{item.question}</h3>
                <p>{item.why_it_matters}</p>
              </article>
            ))}
          </div>
        )}
        {fit && (
          <section className="report-subsection">
            <div className="section-title-row"><h3>Problem–solution fit</h3><Badge tone="sage">{fit.fit_level} · {fit.fit_score}/100</Badge></div>
            <p>{fit.rationale}</p>
            <div className="report-grid">
              <ResultList title="Addressed problems" items={fit.addressed_pain_points} />
              <ResultList title="Remaining gaps" items={fit.unaddressed_gaps} />
            </div>
          </section>
        )}
        {score && (
          <section className="report-subsection">
            <div className="section-title-row"><h3>Explainable readiness score</h3><Badge tone="amber">{score.overall_score}/100 · {score.readiness_band?.replaceAll('_', ' ')}</Badge></div>
            <p>{score.disclaimer}</p>
            <div className="report-card-grid">
              {(score.criteria || []).map((item) => (
                <article className="panel report-card" key={item.name}>
                  <div className="card-heading"><strong>{item.name}</strong><Badge tone="neutral">{item.score}/100</Badge></div>
                  <p>{item.evidence_basis}</p>
                  <small>Weight {Math.round(item.weight * 100)}% · {item.limitation}</small>
                </article>
              ))}
            </div>
          </section>
        )}
        {personas.length > 0 && (
          <section className="report-subsection">
            <h3>Customer personas</h3>
            <div className="report-card-grid">
              {personas.map((persona) => (
                <article className="panel report-card" key={persona.persona_name}>
                  <div className="card-heading"><h3>{persona.persona_name}</h3><Badge tone="neutral">{persona.evidence_status}</Badge></div>
                  <p>{persona.profile_summary}</p>
                  <p><strong>Segment:</strong> {persona.segment}</p>
                  <p><strong>Jobs:</strong> {(persona.jobs_to_be_done || []).join(' · ') || 'Not specified'}</p>
                  <p><strong>Pain points:</strong> {(persona.pain_points || []).join(' · ') || 'Not specified'}</p>
                  <p><strong>Current alternatives:</strong> {(persona.current_alternatives || []).join(' · ') || 'Not specified'}</p>
                  <p><strong>Buying triggers:</strong> {(persona.buying_triggers || []).join(' · ') || 'Not specified'}</p>
                  <small>Willingness to pay hypothesis: {persona.willingness_to_pay_hypothesis}</small>
                </article>
              ))}
            </div>
          </section>
        )}
        {recommendations.length > 0 && (
          <section className="report-subsection">
            <h3>Recommended next steps</h3>
            <div className="report-card-grid">
              {recommendations.map((item, index) => (
                <article className="panel report-card" key={`${item.title}-${index}`}>
                  <div className="card-heading"><Eyebrow>{item.priority} · {item.category}</Eyebrow></div>
                  <h3>{item.title}</h3>
                  <p>{item.action}</p>
                  <small>{item.rationale}</small>
                  {item.experiment && <div className="experiment-detail">
                    <strong>Experiment:</strong> {item.experiment.experiment_design}
                    <span><strong>Success measure:</strong> {item.experiment.success_metric}</span>
                    <span><strong>Pass threshold:</strong> {item.experiment.pass_threshold}</span>
                  </div>}
                </article>
              ))}
            </div>
          </section>
        )}
        {canvases.map(([title, canvas]) => (
          <details className="report-details report-details-nested" key={title}>
            <summary>{title}</summary>
            <div className="canvas-grid">
              {Object.entries(canvas).map(([name, section]) => (
                <section className="panel canvas-block" key={name}>
                  <div className="card-heading"><h3>{name.replaceAll('_', ' ')}</h3><Badge tone="neutral">{section.status?.replaceAll('_', ' ')}</Badge></div>
                  <ResultList title="Items" items={section.items} fallback="No items provided." />
                </section>
              ))}
            </div>
          </details>
        ))}
      </div>
    </details>
  )
}

function ResearchIntelligenceResults({
  report,
  showFailureEvidence = true,
  showNewsArticles = true,
  showAdvancedResearch = true,
}) {
  const competitors = report.competitor_analysis || []
  const solutions = report.existing_solutions || []
  const trends = report.market_trends || []
  const pains = report.customer_pain_points || []
  const opportunities = report.opportunities || []
  const providerStatuses = Object.entries(report.metadata?.provider_status || {})

  return (
    <section className="report-area">
      <div className="section-title-row">
        <div><Eyebrow>WEB SEARCH · MARKET RESEARCH</Eyebrow><h2>What the public evidence suggests.</h2></div>
        <Badge tone="sage">{report.citations?.length || 0} web citations</Badge>
      </div>
      <p className="report-disclaimer">Search results are evidence leads, not proof of demand or a complete view of the market.</p>
      {providerStatuses.length > 0 && <div className="provider-status-row" aria-label="Web search provider status">
        {providerStatuses.map(([provider, status]) => <Badge key={provider} tone={status === 'live' ? 'sage' : status === 'error' ? 'red' : 'neutral'}>{provider.replaceAll('_', ' ')} · {status}</Badge>)}
      </div>}
      {report.metadata?.warnings?.length > 0 && <ResultList title="Search provider limitations" items={report.metadata.warnings} />}
      {showFailureEvidence && <StartupFailureEvidenceResults report={report} />}
      {showNewsArticles && <NewsAndBlogResults report={report} />}
      <div className="report-grid">
        <ResultList title="Market trends" items={trends.map((item) => `${item.trend} · ${item.direction} · ${item.time_horizon}; confidence ${Math.round(item.confidence * 100)}%${item.drivers?.length ? ` — ${item.drivers.join(', ')}` : ''}`)} fallback="No market trends were returned." />
        <ResultList title="Customer pain points" items={pains.map((item) => `${item.segment}: ${item.pain_point} · ${item.severity} severity, ${item.frequency_signal} frequency${item.current_workaround ? ` · workaround: ${item.current_workaround}` : ''}`)} fallback="No customer pain points were returned." />
        <ResultList title="Opportunities to test" items={opportunities.map((item) => `${item.title} — ${item.description} Target: ${item.target_segment}. Why now: ${item.why_now} Suggested experiment: ${item.recommended_experiment}`)} fallback="No opportunities were returned." />
        <ResultList title="Alternatives customers use" items={solutions.map((item) => `${item.name} (${item.category}) — ${item.how_users_solve_today} Limitations: ${item.limitations?.join(', ') || 'Not specified'}. Switching cost: ${item.switching_cost}`)} fallback="No existing-solution findings were returned." />
      </div>
      {competitors.length > 0 && (
        <section className="report-subsection">
          <h3>Competitors and alternatives</h3>
          <div className="report-card-grid">
            {competitors.map((item) => (
              <article className="panel report-card" key={item.name}>
                <div className="card-heading"><h3>{item.name}</h3><Badge tone="neutral">Web candidate</Badge></div>
                {item.website && <a className="inline-link" href={item.website} target="_blank" rel="noreferrer">Company source ↗</a>}
                <p>{item.history || item.target_customers || 'No profile details were found.'}</p>
                <p><strong>Products:</strong> {(item.products || []).join(' · ') || 'Not found'}</p>
                <p><strong>Target customers:</strong> {item.target_customers || 'Not found'}</p>
                <p><strong>Funding / future plans:</strong> {[item.funding_summary, item.future_plans].filter(Boolean).join(' · ') || 'Not found'}</p>
                <p><strong>Strengths:</strong> {(item.strengths || []).join(' · ') || 'Not found'}</p>
                <p><strong>Weaknesses:</strong> {(item.weaknesses || []).join(' · ') || 'Not found'}</p>
                {item.evidence_gaps?.length > 0 && <small>Evidence gaps: {item.evidence_gaps.join(' · ')}</small>}
              </article>
            ))}
          </div>
        </section>
      )}
      {report.tam_sam_som && (
        <section className="report-subsection">
          <div className="section-title-row"><h3>Market size estimates</h3><Badge tone="amber">Estimate · validate assumptions</Badge></div>
          <div className="market-sizing-grid">
            {['tam', 'sam', 'som'].map((key) => {
              const tier = report.tam_sam_som[key]
              return <article key={key}><Eyebrow>{key.toUpperCase()}</Eyebrow><h3>{formatMoney(tier?.value_usd)}</h3><p>{tier?.methodology}</p><small>{tier?.formula}</small><p>{tier?.assumptions?.join(' · ')}</p></article>
            })}
          </div>
          <p className="report-disclaimer">{report.tam_sam_som.methodology_notes}</p>
        </section>
      )}
      {showAdvancedResearch && <details className="report-details">
        <summary>More web research · news, papers, industry reports, SWOT, gaps, and emerging technology</summary>
        <div className="report-details-body">
          <div className="report-grid">
            <ResultList title="Industry reports" items={(report.industry_reports || []).map((item) => `${item.title}${item.publisher ? ` · ${item.publisher}` : ''}: ${(item.key_takeaways || []).join(' · ')}`)} fallback="No industry reports were returned." />
            <ResultList title="Research papers" items={(report.research_papers || []).map((item) => `${item.title} · ${item.source}${item.published_at ? ` · ${formatDate(item.published_at)}` : ''}: ${item.abstract_summary} Relevance: ${item.relevance_to_idea}`)} fallback="No research papers were returned." />
            <ResultList title="Emerging technologies" items={(report.emerging_technologies || []).map((item) => `${item.technology} · ${item.maturity_level}: ${item.adoption_signal} Implication: ${item.startup_implication}`)} fallback="No emerging-technology signals were returned." />
            <ResultList title="Market gaps" items={(report.gap_analysis || []).map((item) => `${item.gap_area} · ${item.severity}: ${item.current_market_state} → ${item.desired_state}`)} fallback="No market gaps were returned." />
            {report.swot && <>
              <ResultList title="SWOT · strengths" items={(report.swot.strengths || []).map((item) => `${item.point}: ${item.rationale}`)} fallback="None returned." />
              <ResultList title="SWOT · weaknesses" items={(report.swot.weaknesses || []).map((item) => `${item.point}: ${item.rationale}`)} fallback="None returned." />
              <ResultList title="SWOT · opportunities" items={(report.swot.opportunities || []).map((item) => `${item.point}: ${item.rationale}`)} fallback="None returned." />
              <ResultList title="SWOT · threats" items={(report.swot.threats || []).map((item) => `${item.point}: ${item.rationale}`)} fallback="None returned." />
            </>}
          </div>
        </div>
      </details>}
      <CitationList citations={report.citations} />
    </section>
  )
}

function IndustryMarketResults({ report }) {
  const industryReports = report?.industry_reports || []
  const trends = report?.market_trends || []

  return (
    <section className="report-area">
      <div className="section-title-row">
        <div><Eyebrow>MARKET EVIDENCE</Eyebrow><h2>Industry reports and market sizing.</h2></div>
        <Badge tone="neutral">{industryReports.length} reports</Badge>
      </div>
      <p className="report-disclaimer">Market-size values are estimates only when calculated from supplied assumptions. Search results are leads; verify the original reports.</p>
      <ResultList title="Market trends" items={trends.map((item) => `${item.trend} · ${item.direction} · ${item.time_horizon}; confidence ${Math.round(item.confidence * 100)}%${item.drivers?.length ? ` — ${item.drivers.join(', ')}` : ''}`)} fallback="No market trends were returned." />
      {report?.tam_sam_som && (
        <section className="report-subsection">
          <div className="section-title-row"><h3>Market size estimates</h3><Badge tone="amber">Estimate · validate assumptions</Badge></div>
          <div className="market-sizing-grid">
            {['tam', 'sam', 'som'].map((key) => {
              const tier = report.tam_sam_som[key]
              return <article key={key}><Eyebrow>{key.toUpperCase()}</Eyebrow><h3>{formatMoney(tier?.value_usd)}</h3><p>{tier?.methodology}</p><small>{tier?.formula}</small><p>{tier?.assumptions?.join(' · ')}</p></article>
            })}
          </div>
          <p className="report-disclaimer">{report.tam_sam_som.methodology_notes}</p>
        </section>
      )}
      {industryReports.length ? (
        <div className="report-card-grid">
          {industryReports.map((item) => (
            <article className="panel report-card" key={item.citation_id}>
              <div className="card-heading"><Badge tone="neutral">Industry report</Badge>{item.published_at && <small>{formatDate(item.published_at)}</small>}</div>
              <h3>{item.title}</h3>
              <small>{item.publisher || 'Publisher unavailable'}</small>
              <ResultList title="Key takeaways" items={item.key_takeaways} fallback="No report summary was returned." />
              {item.url && <a className="inline-link" href={item.url} target="_blank" rel="noreferrer">Read original source ↗</a>}
            </article>
          ))}
        </div>
      ) : <EmptyState title="No industry reports returned" text="Check web-search provider coverage or broaden the market context." />}
      {report?.swot && (
        <section className="report-subsection">
          <h3>Market SWOT</h3>
          <div className="report-grid">
            <ResultList title="Strengths" items={(report.swot.strengths || []).map((item) => `${item.point}: ${item.rationale}`)} fallback="None returned." />
            <ResultList title="Weaknesses" items={(report.swot.weaknesses || []).map((item) => `${item.point}: ${item.rationale}`)} fallback="None returned." />
            <ResultList title="Opportunities" items={(report.swot.opportunities || []).map((item) => `${item.point}: ${item.rationale}`)} fallback="None returned." />
            <ResultList title="Threats" items={(report.swot.threats || []).map((item) => `${item.point}: ${item.rationale}`)} fallback="None returned." />
          </div>
        </section>
      )}
    </section>
  )
}

function CustomerNeedsResults({ report }) {
  const painPoints = report?.customer_pain_points || []
  const opportunities = report?.opportunities || []
  const citations = report?.citations || []

  return (
    <section className="report-area">
      <div className="section-title-row">
        <div><Eyebrow>BUYER EVIDENCE</Eyebrow><h2>Customer needs and opportunities.</h2></div>
        <Badge tone="neutral">{painPoints.length + opportunities.length} findings</Badge>
      </div>
      <p className="report-disclaimer">Pain points and opportunity ideas are hypotheses from public evidence. Validate them with interviews and experiments.</p>
      <section className="report-subsection">
        <h3>Customer pain points</h3>
        {painPoints.length ? (
          <div className="report-card-grid">
            {painPoints.map((item, index) => (
              <article className="panel report-card" key={`${item.segment}-${item.pain_point}-${index}`}>
                <div className="card-heading"><h3>{item.pain_point}</h3><Badge tone="amber">{item.severity} severity</Badge></div>
                <p><strong>Customer segment:</strong> {item.segment}</p>
                <p><strong>Frequency:</strong> {item.frequency_signal}</p>
                {item.current_workaround && <p><strong>Current workaround:</strong> {item.current_workaround}</p>}
                <ReportSourceLinks citations={citations} sourceIds={item.citation_ids} />
              </article>
            ))}
          </div>
        ) : <EmptyState title="No customer pain points returned" text="No customer pain-point signals were found in this report." />}
      </section>
      <section className="report-subsection">
        <h3>Opportunities to test</h3>
        {opportunities.length ? (
          <div className="report-card-grid">
            {opportunities.map((item, index) => (
              <article className="panel report-card" key={`${item.title}-${index}`}>
                <h3>{item.title}</h3>
                <p>{item.description}</p>
                <p><strong>Target segment:</strong> {item.target_segment}</p>
                <p><strong>Why now:</strong> {item.why_now}</p>
                <p><strong>Suggested experiment:</strong> {item.recommended_experiment}</p>
                <ReportSourceLinks citations={citations} sourceIds={item.supporting_citation_ids} />
              </article>
            ))}
          </div>
        ) : <EmptyState title="No opportunities returned" text="No evidence-backed opportunity signals were returned." />}
      </section>
    </section>
  )
}

function ReportSourceLinks({ citations, sourceIds = [] }) {
  const sources = citations.filter((citation) => sourceIds.includes(citation.source_id) && citation.url)
  if (!sources.length) return null

  return (
    <div className="report-source-links">
      {sources.map((citation) => <a className="inline-link" href={citation.url} target="_blank" rel="noreferrer" key={citation.source_id}>{citation.publisher || citation.title} ↗</a>)}
    </div>
  )
}

function PapersTechnologyResults({ report }) {
  const papers = report?.research_papers || []
  const technologies = report?.emerging_technologies || []

  return (
    <section className="report-area">
      <div className="section-title-row">
        <div><Eyebrow>TECHNICAL EVIDENCE</Eyebrow><h2>Research papers and emerging technology.</h2></div>
        <Badge tone="neutral">{papers.length + technologies.length} findings</Badge>
      </div>
      <p className="report-disclaimer">Academic papers and technology signals provide context; they do not establish market demand on their own.</p>
      <section className="report-subsection">
        <h3>Research papers</h3>
        {papers.length ? (
          <div className="report-card-grid">
            {papers.map((item) => (
              <article className="panel report-card" key={item.citation_id}>
                <div className="card-heading"><Badge tone="neutral">{item.source}</Badge>{item.published_at && <small>{formatDate(item.published_at)}</small>}</div>
                <h3>{item.title}</h3>
                {item.authors?.length > 0 && <small>{item.authors.join(', ')}</small>}
                <p>{item.abstract_summary}</p>
                <p><strong>Relevance:</strong> {item.relevance_to_idea}</p>
                {item.url && <a className="inline-link" href={item.url} target="_blank" rel="noreferrer">Read paper ↗</a>}
              </article>
            ))}
          </div>
        ) : <EmptyState title="No research papers returned" text="No matching research papers were found across the configured academic sources." />}
      </section>
      <section className="report-subsection">
        <h3>Emerging technology</h3>
        {technologies.length ? (
          <div className="report-card-grid">
            {technologies.map((item, index) => (
              <article className="panel report-card" key={`${item.technology}-${index}`}>
                <div className="card-heading"><h3>{item.technology}</h3><Badge tone="amber">{item.maturity_level}</Badge></div>
                <p><strong>Adoption signal:</strong> {item.adoption_signal}</p>
                <p><strong>Startup implication:</strong> {item.startup_implication}</p>
                <CitationList citations={(report.citations || []).filter((citation) => item.citation_ids?.includes(citation.source_id))} />
              </article>
            ))}
          </div>
        ) : <EmptyState title="No emerging technology signals returned" text="No technology signals were linked to this idea." />}
      </section>
    </section>
  )
}

function StartupFailureEvidenceResults({ report }) {
  const findings = report?.startup_failure_evidence || []
  const providerStatuses = Object.entries(report?.metadata?.provider_status || {})
  const warnings = report?.metadata?.warnings || []

  return (
    <section className="failure-evidence-section">
      <div className="section-title-row">
        <div><Eyebrow>PUBLIC WEB SEARCH · EVIDENCE LEADS</Eyebrow><h2>Startup shutdowns and postmortems.</h2></div>
        <Badge tone={findings.length ? 'sage' : 'neutral'}>{findings.length} results</Badge>
      </div>
      <p className="report-disclaimer">Search results help find relevant stories; snippets alone do not verify why a company failed. Open and review each original source.</p>
      {report?.startup_failure_query && (
        <div className="failure-search-query"><strong>Search query</strong><span>{report.startup_failure_query}</span></div>
      )}
      {providerStatuses.length > 0 && (
        <div className="provider-status-row" aria-label="Search provider status">
          {providerStatuses.map(([provider, status]) => <Badge key={provider} tone={status === 'live' ? 'sage' : status === 'error' ? 'red' : 'amber'}>{provider.replaceAll('_', ' ')} · {status}</Badge>)}
        </div>
      )}
      {warnings.length > 0 && <ResultList title="Search provider limitations" items={warnings} />}
      {findings.length ? (
        <div className="report-card-grid">
          {findings.map((item) => (
            <article className="panel report-card failure-evidence-card" key={item.citation_id}>
              <div className="card-heading"><Badge tone="amber">Evidence lead</Badge>{item.published_at && <small>{formatDate(item.published_at)}</small>}</div>
              <h3>{item.title}</h3>
              <small>{item.publisher || 'Publisher unavailable'}</small>
              <p>{item.summary}</p>
              {item.url && <a className="inline-link" href={item.url} target="_blank" rel="noreferrer">Read original source ↗</a>}
            </article>
          ))}
        </div>
      ) : (
        <EmptyState title="No failure-related sources returned" text="Check web-search provider coverage or run a broader search for shutdown and postmortem evidence." />
      )}
    </section>
  )
}

function NewsAndBlogResults({ report }) {
  const news = report?.latest_news || []
  const articles = report?.blog_articles || []
  const providerStatuses = Object.entries(report?.metadata?.provider_status || {})
  const warnings = report?.metadata?.warnings || []

  return (
    <section className="failure-evidence-section news-articles-section">
      <div className="section-title-row">
        <div><Eyebrow>PUBLIC SOURCES · NEWSAPI / RSS / WEB SEARCH</Eyebrow><h2>News and blog articles.</h2></div>
        <Badge tone={news.length + articles.length ? 'sage' : 'neutral'}>{news.length + articles.length} results</Badge>
      </div>
      <p className="report-disclaimer">News items and web-search article leads are linked to their original sources. Search snippets are discovery aids, not independently verified claims.</p>
      {report?.blog_search_query && (
        <div className="failure-search-query"><strong>Blog search query</strong><span>{report.blog_search_query}</span></div>
      )}
      {providerStatuses.length > 0 && (
        <div className="provider-status-row" aria-label="News and articles provider status">
          {providerStatuses.map(([provider, status]) => <Badge key={provider} tone={status === 'live' ? 'sage' : status === 'error' ? 'red' : 'amber'}>{provider.replaceAll('_', ' ')} · {status}</Badge>)}
        </div>
      )}
      {warnings.length > 0 && <ResultList title="Provider limitations" items={warnings} />}
      <div className="report-grid">
        <section className="report-subsection">
          <h3>Latest news</h3>
          {news.length ? (
            <div className="report-card-grid">
              {news.map((item) => (
                <article className="panel report-card failure-evidence-card" key={item.citation_id}>
                  <div className="card-heading"><Badge tone="neutral">News</Badge>{item.published_at && <small>{formatDate(item.published_at)}</small>}</div>
                  <h3>{item.title}</h3>
                  <small>{item.publisher || 'Publisher unavailable'}</small>
                  <p>{item.source_content}</p>
                  <p><strong>Research note:</strong> {item.interpretation}</p>
                  {item.url && <a className="inline-link" href={item.url} target="_blank" rel="noreferrer">Read original source ↗</a>}
                </article>
              ))}
            </div>
          ) : <EmptyState title="No recent news returned" text="NewsAPI and its Google News RSS fallback did not return any articles for this report." />}
        </section>
        <section className="report-subsection">
          <h3>Blogs and editorial analysis</h3>
          {articles.length ? (
            <div className="report-card-grid">
              {articles.map((item) => (
                <article className="panel report-card failure-evidence-card" key={item.citation_id}>
                  <div className="card-heading"><Badge tone="amber">Article lead</Badge>{item.published_at && <small>{formatDate(item.published_at)}</small>}</div>
                  <h3>{item.title}</h3>
                  <small>{item.publisher || 'Publisher unavailable'}</small>
                  <p>{item.summary}</p>
                  {item.url && <a className="inline-link" href={item.url} target="_blank" rel="noreferrer">Read original source ↗</a>}
                </article>
              ))}
            </div>
          ) : <EmptyState title="No blog articles returned" text="Check web-search provider coverage or broaden the market keywords." />}
        </section>
      </div>
    </section>
  )
}

function SocialIntelligenceResults({ report }) {
  const groups = [
    ['Reddit', report.reddit_discussions],
    ['Hacker News', report.hacker_news_discussions],
    ['X', report.x_trends],
    ['Facebook communities', report.facebook_communities],
    ['Product Hunt launches', report.product_hunt_launches],
    ['LinkedIn updates', report.linkedin_updates],
    ['YouTube insights', report.youtube_insights],
  ].filter(([, items]) => Array.isArray(items) && items.length)
  const sentiment = report.community_sentiment
  const providerStatuses = Object.entries(report.metadata?.provider_status || {})

  return (
    <section className="report-area">
      <div className="section-title-row">
        <div><Eyebrow>SOCIAL INTELLIGENCE · PUBLIC SIGNALS</Eyebrow><h2>What communities are discussing.</h2></div>
        <Badge tone="sage">{countSocialSignals(report)} signals found</Badge>
      </div>
      <p className="report-disclaimer">Public-source coverage varies by platform and access. Sentiment is an automated signal, not a representative survey.</p>
      {sentiment && <section className="sentiment-card card-sage">
        <div className="section-title-row"><div><Eyebrow>COMMUNITY SENTIMENT</Eyebrow><h3>{sentiment.overall_sentiment} · score {sentiment.overall_score}</h3></div><Badge tone="neutral">{sentiment.total_items_analyzed} items analyzed</Badge></div>
        <div className="report-metrics"><span>{sentiment.positive_count} positive</span><span>{sentiment.neutral_count} neutral</span><span>{sentiment.negative_count} negative</span><span>{sentiment.mixed_count} mixed</span></div>
        <div className="report-grid">
          <ResultList title="Positive themes" items={sentiment.top_positive_themes} fallback="No positive themes identified." />
          <ResultList title="Negative themes" items={sentiment.top_negative_themes} fallback="No negative themes identified." />
        </div>
        <small>{sentiment.methodology_note}</small>
      </section>}
      {providerStatuses.length > 0 && <div className="provider-status-row" aria-label="Social provider status">
        {providerStatuses.map(([provider, status]) => <Badge key={provider} tone={status === 'live' ? 'sage' : status === 'error' ? 'red' : 'neutral'}>{provider.replaceAll('_', ' ')} · {status}</Badge>)}
      </div>}
      {groups.length > 0 ? groups.map(([platform, items]) => (
        <section className="report-subsection" key={platform}>
          <div className="section-title-row"><h3>{platform}</h3><Badge tone="neutral">{items.length} results</Badge></div>
          <div className="report-card-grid">
            {items.map((item, index) => <SocialSignalCard key={item.citation_id || item.external_id || `${platform}-${index}`} platform={platform} item={item} />)}
          </div>
        </section>
      )) : <EmptyState title="No public social results were returned." text="This can mean there were no relevant posts or that a platform was unavailable. Check provider status and coverage notes below." />}
      {(report.competitor_social_tracking || []).length > 0 && (
        <section className="report-subsection">
          <h3>Competitor social activity</h3>
          <div className="report-card-grid">
            {report.competitor_social_tracking.map((item) => (
              <article className="panel report-card" key={item.competitor_name}>
                <div className="card-heading"><h3>{item.competitor_name}</h3><Badge tone="neutral">{item.mention_count} mentions</Badge></div>
                <p>Observed on: {item.platforms_observed?.join(' · ') || 'No platforms'}</p>
                <p>Audience sentiment: {item.audience_sentiment}</p>
                <ResultList title="Recent highlights" items={item.recent_highlights} fallback="No highlights returned." />
                <ResultList title="Messaging themes" items={item.messaging_themes} fallback="No themes returned." />
                {item.evidence_gaps?.length > 0 && <small>Evidence gaps: {item.evidence_gaps.join(' · ')}</small>}
              </article>
            ))}
          </div>
        </section>
      )}
      {report.metadata?.warnings?.length > 0 && <ResultList title="Platform limitations" items={report.metadata.warnings} />}
      {report.unknowns?.length > 0 && <ResultList title="Social evidence gaps" items={report.unknowns.map((item) => `${item.topic}: ${item.question} · ${item.impact} impact${item.suggested_experiment ? ` · Next: ${item.suggested_experiment}` : ''}`)} />}
    </section>
  )
}

function SocialSignalCard({ platform, item }) {
  const title = item.title || item.name || item.company_name || 'Community signal'
  const summary = item.content_excerpt || item.tagline || item.post_excerpt || item.strategic_signal || (item.key_takeaways || []).join(' · ')
  const engagement = item.engagement || {}
  const source = item.community_or_channel || item.community || item.subreddit || item.group_name || item.channel || platform
  const author = item.author_or_handle || item.author || null
  const metrics = [
    engagement.score ? `${engagement.score} points` : null,
    engagement.likes ? `${engagement.likes} likes` : null,
    engagement.comments ? `${engagement.comments} comments` : null,
    engagement.shares ? `${engagement.shares} shares` : null,
    item.votes_count ? `${item.votes_count} votes` : null,
    item.views ? `${item.views} views` : null,
  ].filter(Boolean)

  return (
    <article className="panel report-card social-signal-card">
      <div className="card-heading"><Badge tone="neutral">{source}</Badge>{item.sentiment && <Badge tone={item.sentiment === 'negative' ? 'red' : 'sage'}>{item.sentiment}</Badge>}</div>
      <h3>{title}</h3>
      {summary && <p>{summary}</p>}
      <small>{[author, item.published_at ? formatDate(item.published_at) : null, ...metrics].filter(Boolean).join(' · ') || 'Source metadata unavailable'}</small>
      {item.strategic_signal && <p><strong>Signal:</strong> {item.strategic_signal}</p>}
      {item.url && <a className="inline-link" href={item.url} target="_blank" rel="noreferrer">Open original source ↗</a>}
    </article>
  )
}

function EvidenceReview({ reports, defaultOpen = false }) {
  const evidence = reports.flatMap(({ label, report }) => (report?.evidence_items || []).map((item) => ({ ...item, source: label })))
  const conflicts = reports.flatMap(({ label, report }) => (report?.conflicts || []).map((item, index) => ({ ...item, source: label, key: `${label}-${index}` })))
  const unknowns = reports.flatMap(({ label, report }) => (report?.unknowns || []).map((item, index) => ({ ...item, source: label, key: `${label}-${index}` })))

  return (
    <details className="report-details" open={defaultOpen}>
      <summary>Evidence quality · {evidence.length} claims · {conflicts.length} conflicts · {unknowns.length} unknowns</summary>
      <div className="report-details-body">
        <div className="report-grid">
          <div className="panel result-list">
            <h3>Evidence and assumptions</h3>
            {evidence.length ? <ul>{evidence.map((item) => <li key={`${item.source}-${item.id}`}><Badge tone={item.category === 'fact' ? 'sage' : 'neutral'}>{item.category}</Badge> {item.statement} <small>({item.source} · {Math.round(item.confidence * 100)}% confidence{item.is_stale ? ' · stale' : ''})</small></li>)}</ul> : <p className="muted">No classified evidence items were returned.</p>}
          </div>
          <ResultList title="Conflicting sources" items={conflicts.map((item) => `${item.topic}: ${item.claim_a} / ${item.claim_b}${item.resolution_note ? ` · ${item.resolution_note}` : ''}`)} fallback="No source conflicts were returned." />
          <ResultList title="Unknowns to investigate" items={unknowns.map((item) => `${item.topic}: ${item.question} · ${item.impact} impact${item.suggested_experiment ? ` · Try: ${item.suggested_experiment}` : ''}`)} fallback="No unknowns were reported." />
        </div>
      </div>
    </details>
  )
}

function countSocialSignals(report) {
  if (!report) return 0
  return [
    report.reddit_discussions,
    report.hacker_news_discussions,
    report.x_trends,
    report.facebook_communities,
    report.product_hunt_launches,
    report.linkedin_updates,
    report.youtube_insights,
  ].reduce((total, items) => total + (items?.length || 0), 0)
}

function ResearchPage({ idea, targetMarket, report, error, loading, onSubmit }) {
  const [question, setQuestion] = useState('')
  return (
    <div className="page-content">
      <PageIntro eyebrow="FIELDWORK / RESEARCH STUDIO" title="Follow the question." subtitle="Find the evidence behind your next decision—and keep the limits in view." />
      <form className="research-question-card card-sage" onSubmit={(event) => onSubmit(event, question)}>
        <div className="card-heading"><Eyebrow>A QUESTION WORTH INVESTIGATING</Eyebrow><Badge tone="sage">{report ? 'Report ready' : 'Draft · Not started'}</Badge></div>
        <label className="field-label">Research question
          <textarea value={question} onChange={(event) => setQuestion(event.target.value)} placeholder="e.g. How do customers solve this problem today?" />
        </label>
        <div className="research-question-footer"><div><span>Public web research</span><span>Review sources and dates</span></div><button className="button button-primary" disabled={loading}>{loading ? <><Spinner /> Gathering evidence…</> : <>Start research <Icon name="external" size={14} /></>}</button></div>
        {error && <ErrorBanner message={error} />}
        <small>Uses your saved idea and target market. Research may return incomplete evidence; review citations before relying on findings.</small>
      </form>
      {report ? <ResearchIntelligenceResults report={report} /> : (
        <section className="research-report-section">
          <div className="section-title-row"><div><h2>Research appears here.</h2><p>Web findings, provider coverage, detailed evidence, and source links.</p></div></div>
          <EmptyState title={idea ? 'Your idea is ready for a question.' : 'Start with a better question.'} text={idea ? `Research will use “${truncate(idea, 100)}”${targetMarket ? ` in ${targetMarket}` : ''} as context.` : 'Add an idea and target market in Idea Validation, then save a focused question and collect evidence.'} />
        </section>
      )}
      <WorkflowNote />
    </div>
  )
}

function ChatPage({ messages, error, loading, onSubmit, onNavigate }) {
  const [question, setQuestion] = useState('')

  function sendQuestion(event) {
    event.preventDefault()
    onSubmit(event, question)
    setQuestion('')
  }

  return (
    <div className="page-content">
      <PageIntro eyebrow="PROJECT KNOWLEDGE / RESEARCH CHAT" title="Ask what your sources can support." subtitle="Chat answers are grounded in files you upload to this project. For public web and social research, use Research Studio." />
      <section className="chat-panel panel">
        <div className="chat-history" aria-live="polite">
          {messages.length === 0 ? (
            <div className="chat-empty">
              <Icon name="chat" size={26} />
              <h2>Start with a research question.</h2>
              <p>Upload source documents in Files & Folders, then ask about their contents. Answers include source details and evidence gaps.</p>
              <button className="inline-link" onClick={() => onNavigate('files')}>Open Files & Folders ↗</button>
            </div>
          ) : messages.map((message) => message.role === 'user'
            ? <article className="chat-turn chat-turn-user" key={message.id}><span className="chat-role">YOU</span><p>{message.text}</p></article>
            : <ChatAnswer key={message.id} report={message.report} />)}
          {loading && <div className="chat-turn chat-turn-assistant"><span className="chat-role">RESEARCH ASSISTANT</span><p><Spinner /> Reviewing project sources…</p></div>}
        </div>
        {error && <ErrorBanner message={error} />}
        <form className="chat-composer" onSubmit={sendQuestion}>
          <label className="field-label" htmlFor="research-chat-question">Ask about your saved sources</label>
          <textarea id="research-chat-question" value={question} onChange={(event) => setQuestion(event.target.value)} placeholder="What are the strongest customer pain points in my research?" />
          <div className="chat-composer-footer"><small>Answers may be incomplete. Review citations before relying on a finding.</small><button className="button button-primary" disabled={loading || question.trim().length < 2}>{loading ? <><Spinner /> Searching…</> : <>Ask research assistant <Icon name="arrow" size={16} /></>}</button></div>
        </form>
      </section>
    </div>
  )
}

function ChatAnswer({ report }) {
  const answer = report.startup_kb_answer || report.pdf_chat_answer || report.paper_chat_answer || report.competitor_kb_answer
  const hasSources = (report.source_details || []).length > 0
  const response = report.ai_report?.executive_summary || answer?.answer || 'No answer was returned for this question.'

  return (
    <article className="chat-turn chat-turn-assistant">
      <span className="chat-role">RESEARCH ASSISTANT</span>
      <p>{response}</p>
      {report.ai_report && report.ai_report.sections?.length > 0 && (
        <details className="chat-answer-details">
          <summary>Detailed findings · {report.ai_report.sections.length} sections</summary>
          <section className="chat-answer-section">
            <h3>{report.ai_report.title}</h3>
          {report.ai_report.sections?.map((section) => (
            <div key={section.heading}>
              <strong>{section.heading}</strong>
              <p>{section.summary}</p>
              {section.key_findings?.length > 0 && <ResultList title="Key findings" items={section.key_findings} />}
            </div>
          ))}
          {report.ai_report.limitations?.length > 0 && <ResultList title="Limitations" items={report.ai_report.limitations} />}
          </section>
        </details>
      )}
      {hasSources ? (
        <div className="chat-sources">
          <strong>Sources</strong>
          {report.source_details.map((source) => (
            <article key={source.citation_id}>
              <div><strong>{source.title}</strong><small>{[source.file_name, source.page_number ? `Page ${source.page_number}` : null, `${Math.round(source.relevance_score * 100)}% match`].filter(Boolean).join(' · ')}</small></div>
              {source.url && <a href={source.url} target="_blank" rel="noreferrer">Open source ↗</a>}
              <p>{source.snippet}</p>
            </article>
          ))}
        </div>
      ) : <p className="chat-no-sources">Add and index documents in Files & Folders to ground future answers in project sources.</p>}
    </article>
  )
}

function FilesPage({ projectId }) {
  const [folders, setFolders] = useState([])
  const [documents, setDocuments] = useState([])
  const [selectedFolder, setSelectedFolder] = useState('all')
  const [uploadFolder, setUploadFolder] = useState('')
  const [newFolderName, setNewFolderName] = useState('')
  const [editingFolderId, setEditingFolderId] = useState('')
  const [editedFolderName, setEditedFolderName] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')

  const loadFiles = useCallback(async () => {
    const [nextFolders, nextDocuments] = await Promise.all([
      getProjectFolders(projectId),
      getProjectDocuments(projectId),
    ])
    setFolders(nextFolders)
    setDocuments(nextDocuments)
  }, [projectId])

  useEffect(() => {
    let active = true
    setLoading(true)
    setError('')
    setSelectedFolder('all')
    setUploadFolder('')
    Promise.all([getProjectFolders(projectId), getProjectDocuments(projectId)])
      .then(([nextFolders, nextDocuments]) => {
        if (!active) return
        setFolders(nextFolders)
        setDocuments(nextDocuments)
      })
      .catch((loadError) => {
        if (active) setError(loadError.message)
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => { active = false }
  }, [projectId])

  async function performFileAction(action, successMessage) {
    setError('')
    setNotice('')
    try {
      await action()
      await loadFiles()
      setNotice(successMessage)
    } catch (actionError) {
      setError(actionError.message)
    }
  }

  async function submitUpload(event) {
    event.preventDefault()
    const form = event.currentTarget
    const file = form.elements.namedItem('file')?.files?.[0]
    if (!file) {
      setError('Choose a file before uploading.')
      return
    }
    await performFileAction(
      () => uploadProjectDocument(projectId, file, uploadFolder || null),
      `${file.name} uploaded to this project.`,
    )
    form.reset()
  }

  const visibleDocuments = selectedFolder === 'all'
    ? documents
    : documents.filter((document) => selectedFolder === 'unfiled'
      ? !document.folder_id
      : document.folder_id === selectedFolder)

  return (
    <div className="page-content">
      <PageIntro eyebrow="PROJECT LIBRARY / FILES & FOLDERS" title="Keep your research together." subtitle="Upload source documents, organize them in project folders, and use them as grounded context in Research Chat." />
      <section className="files-upload-card card-sage">
        <div className="card-heading"><Eyebrow>ADD A SOURCE DOCUMENT</Eyebrow><Badge tone="neutral">PDF · Markdown · TXT · JSON · CSV</Badge></div>
        <form className="file-upload-form" onSubmit={submitUpload}>
          <label className="field-label">Choose file
            <input name="file" type="file" accept=".pdf,.md,.txt,.json,.csv,application/pdf,text/markdown,text/plain,application/json,text/csv" required />
          </label>
          <label className="field-label">Add to folder
            <select value={uploadFolder} onChange={(event) => setUploadFolder(event.target.value)}>
              <option value="">Unfiled</option>
              {folders.map((folder) => <option key={folder.folder_id} value={folder.folder_id}>{folder.name}</option>)}
            </select>
          </label>
          <button className="button button-primary" disabled={loading}>Upload and index <Icon name="arrow" size={16} /></button>
        </form>
        <small>Files are parsed and indexed into the active project's knowledge base for cited chat answers.</small>
      </section>

      <div className="file-workspace-grid">
        <section className="panel folders-panel">
          <div className="section-title-row"><h2>Folders</h2><Badge tone="neutral">{folders.length}</Badge></div>
          <form className="folder-create-form" onSubmit={(event) => {
            event.preventDefault()
            const name = newFolderName.trim()
            if (!name) return
            void performFileAction(() => createProjectFolder(projectId, name), `Folder “${name}” created.`)
            setNewFolderName('')
          }}>
            <label className="field-label" htmlFor="new-folder-name">Create a folder</label>
            <div><input id="new-folder-name" value={newFolderName} onChange={(event) => setNewFolderName(event.target.value)} maxLength={80} placeholder="e.g. Customer interviews" /><button className="button button-outline" disabled={!newFolderName.trim()}>Create</button></div>
          </form>
          <p className="folder-delete-note">Deleting a folder keeps its documents and moves them to Unfiled.</p>
          {folders.length === 0 ? <p className="muted">No folders yet. Create one to organize your sources.</p> : (
            <div className="folder-list">
              {folders.map((folder) => (
                <article className={`folder-row ${selectedFolder === folder.folder_id ? 'selected' : ''}`} key={folder.folder_id}>
                  {editingFolderId === folder.folder_id ? (
                    <form className="folder-rename-form" onSubmit={(event) => {
                      event.preventDefault()
                      const name = editedFolderName.trim()
                      if (!name) return
                      void performFileAction(
                        () => renameProjectFolder(projectId, folder.folder_id, name),
                        `Folder renamed to “${name}”.`,
                      )
                      setEditingFolderId('')
                    }}>
                      <input aria-label="New folder name" value={editedFolderName} onChange={(event) => setEditedFolderName(event.target.value)} maxLength={80} autoFocus />
                      <button className="text-button" type="submit">Save</button>
                      <button className="text-button" type="button" onClick={() => setEditingFolderId('')}>Cancel</button>
                    </form>
                  ) : (
                    <>
                      <button className="folder-select" onClick={() => setSelectedFolder(folder.folder_id)}><Icon name="folder" size={17} /><span><strong>{folder.name}</strong><small>{folder.document_count} files</small></span></button>
                      <div className="folder-actions">
                        <button className="text-button" aria-label={`Rename ${folder.name}`} onClick={() => { setEditingFolderId(folder.folder_id); setEditedFolderName(folder.name) }}>Rename</button>
                        <button className="text-button danger-text" aria-label={`Delete ${folder.name}`} onClick={() => {
                          void performFileAction(() => deleteProjectFolder(projectId, folder.folder_id), `Folder “${folder.name}” deleted. Its files are now unfiled.`)
                          if (selectedFolder === folder.folder_id) setSelectedFolder('unfiled')
                        }}>Delete</button>
                      </div>
                    </>
                  )}
                </article>
              ))}
            </div>
          )}
        </section>

        <section className="panel documents-panel">
          <div className="section-title-row"><div><h2>Files</h2><p>{documents.length} documents in this project</p></div><Badge tone="neutral">{visibleDocuments.length} shown</Badge></div>
          <div className="folder-filter-row" aria-label="Filter documents by folder">
            <button className={selectedFolder === 'all' ? 'selected' : ''} aria-pressed={selectedFolder === 'all'} onClick={() => setSelectedFolder('all')}>All files</button>
            <button className={selectedFolder === 'unfiled' ? 'selected' : ''} aria-pressed={selectedFolder === 'unfiled'} onClick={() => setSelectedFolder('unfiled')}>Unfiled</button>
            {folders.map((folder) => <button key={folder.folder_id} className={selectedFolder === folder.folder_id ? 'selected' : ''} aria-pressed={selectedFolder === folder.folder_id} onClick={() => setSelectedFolder(folder.folder_id)}>{folder.name}</button>)}
          </div>
          {error && <ErrorBanner message={error} />}
          {notice && <p className="notice-box" role="status">{notice}</p>}
          {loading ? <p className="muted">Loading project files…</p> : visibleDocuments.length === 0 ? (
            <EmptyState title={documents.length ? 'No files in this folder.' : 'Your source library is empty.'} text="Upload a PDF, Markdown, TXT, JSON, or CSV file. Indexed documents can be searched and cited in Research Chat." />
          ) : (
            <div className="document-list">
              {visibleDocuments.map((document) => (
                <article className="document-row" key={document.doc_id}>
                  <div className="document-icon"><Icon name="file" size={18} /></div>
                  <div className="document-details">
                    <strong>{document.file_name || document.title}</strong>
                    <small>{[document.title, document.page_count ? `${document.page_count} pages` : null, folders.find((folder) => folder.folder_id === document.folder_id)?.name || 'Unfiled'].filter(Boolean).join(' · ')}</small>
                    {document.error_message && <small className="danger-text">{document.error_message}</small>}
                  </div>
                  <Badge tone={document.status === 'indexed' ? 'sage' : document.status === 'failed' ? 'red' : 'amber'}>{document.status}</Badge>
                  <label className="document-move-label"><span className="visually-hidden">Move file</span>
                    <select aria-label={`Move ${document.file_name || document.title}`} value={document.folder_id || ''} onChange={(event) => {
                      void performFileAction(
                        () => moveProjectDocument(projectId, document.doc_id, event.target.value || null),
                        'File moved.',
                      )
                    }}>
                      <option value="">Unfiled</option>
                      {folders.map((folder) => <option key={folder.folder_id} value={folder.folder_id}>{folder.name}</option>)}
                    </select>
                  </label>
                  <button className="text-button danger-text" onClick={() => {
                    void performFileAction(() => deleteProjectDocument(projectId, document.doc_id), 'File deleted from this project.')
                  }}>Delete</button>
                </article>
              ))}
            </div>
          )}
        </section>
      </div>
    </div>
  )
}

function PageIntro({ eyebrow, title, subtitle, children }) {
  return <div className="page-heading page-intro"><div><Eyebrow>{eyebrow}</Eyebrow><h1>{title}</h1><p>{subtitle}</p></div>{children}</div>
}

function FormField({ label, value, onChange, placeholder = '', type = 'text', required = false, readOnly = false }) {
  return (
    <label className="field-label">{label}
      <input type={type} value={value ?? ''} onChange={onChange ? (event) => onChange(event.target.value) : undefined} placeholder={placeholder} required={required} readOnly={readOnly} />
    </label>
  )
}

function Eyebrow({ children }) {
  return <span className="eyebrow">{children}</span>
}

function Badge({ children, tone = 'neutral' }) {
  return <span className={`badge badge-${tone}`}>{children}</span>
}

function Step({ number, title, text }) {
  return <article className="step-card"><Eyebrow>{number}</Eyebrow><h3>{title}</h3><p>{text}</p></article>
}

function FeatureCard({ title, text, link, onClick }) {
  return <article className="feature-card"><h3>{title}</h3><p>{text}</p><button className="inline-link" onClick={onClick}>{link} ↗</button></article>
}

function Principle({ title, text }) {
  return <div className="principle"><strong>{title}</strong><p>{text}</p></div>
}

function Detail({ label, value }) {
  return <div className="detail"><Eyebrow>{label}</Eyebrow><span>{value || 'Not specified'}</span></div>
}

function TaskRow({ title, detail, onClick }) {
  return <button className="task-row" onClick={onClick}><span className="task-checkbox" /><span><strong>{title}</strong><small>{detail}</small></span><span className="task-date">Next</span></button>
}

function EmptyState({ title, text }) {
  return <section className="empty-state"><Badge tone="neutral">No report yet</Badge><h2>{title}</h2><p>{text}</p></section>
}

function ResultList({ title, items = [], fallback = 'No results were returned for this section.' }) {
  const visible = items.filter(Boolean)
  return <section className="panel result-list"><h3>{title}</h3>{visible.length ? <ul>{visible.map((item, index) => <li key={`${index}-${item}`}>{item}</li>)}</ul> : <p className="muted">{fallback}</p>}</section>
}

function SourceBrowser({ citations = [] }) {
  const [query, setQuery] = useState('')
  const [page, setPage] = useState(0)
  const pageSize = 10
  const unique = [...new Map(citations.filter((item) => item?.source_id).map((item) => [item.source_id, item])).values()]
  const normalizedQuery = query.trim().toLowerCase()
  const filtered = unique.filter((item) => [
    item.title,
    item.publisher,
    item.source_type,
    item.snippet,
    item.url,
  ].some((value) => String(value || '').toLowerCase().includes(normalizedQuery)))
  const pageCount = Math.ceil(filtered.length / pageSize)
  const visible = filtered.slice(page * pageSize, (page + 1) * pageSize)
  const firstResult = filtered.length ? page * pageSize + 1 : 0
  const lastResult = Math.min((page + 1) * pageSize, filtered.length)

  return (
    <section className="report-area source-browser">
      <div className="section-title-row">
        <div><Eyebrow>TRACEABLE RESEARCH</Eyebrow><h2>Sources and evidence links.</h2></div>
        <Badge tone="sage">{filtered.length} of {unique.length} sources</Badge>
      </div>
      <label className="source-search">Filter by title, publisher, type, or content
        <input type="search" value={query} onChange={(event) => { setQuery(event.target.value); setPage(0) }} placeholder="Search returned sources" />
      </label>
      {visible.length ? (
        <div className="source-result-list">
          {visible.map((citation) => (
            <article className="source-result-card" key={citation.source_id}>
              <div className="source-result-heading">
                <div>
                  <h3>{citation.title || 'Untitled source'}</h3>
                  <p>{citation.publisher || 'Publisher unavailable'} · {String(citation.source_type || 'source').replaceAll('_', ' ')}</p>
                </div>
                {citation.url && <a className="inline-link" href={citation.url} target="_blank" rel="noreferrer">Open source ↗</a>}
              </div>
              {citation.snippet && <p className="source-result-snippet">{citation.snippet}</p>}
              <div className="source-result-meta">
                <span>Retrieved {formatDate(citation.retrieved_at)}</span>
                <span>{Math.round((citation.confidence ?? 0) * 100)}% source confidence</span>
              </div>
            </article>
          ))}
        </div>
      ) : (
        <EmptyState title={unique.length ? 'No matching sources' : 'No citations returned'} text={unique.length ? 'Try another search term.' : 'The report did not include source links. Treat generated claims as unverified.'} />
      )}
      {pageCount > 1 && (
        <div className="source-pagination">
          <span>Showing {firstResult}–{lastResult} of {filtered.length}</span>
          <div>
            <button type="button" className="button button-outline" onClick={() => setPage((current) => Math.max(0, current - 1))} disabled={page === 0}>Previous</button>
            <span>Page {page + 1} of {pageCount}</span>
            <button type="button" className="button button-outline" onClick={() => setPage((current) => Math.min(pageCount - 1, current + 1))} disabled={page >= pageCount - 1}>Next</button>
          </div>
        </div>
      )}
    </section>
  )
}

function CitationList({ citations = [] }) {
  const unique = [...new Map(citations.filter((item) => item?.source_id).map((item) => [item.source_id, item])).values()]
  if (!unique.length) return <section className="panel citations-panel"><h3>Sources and dates</h3><p className="muted">No citations were returned. Treat generated claims as unverified.</p></section>
  return (
    <section className="panel citations-panel">
      <div className="section-title-row"><h3>Sources and dates</h3><Badge tone="sage">{unique.length} citations</Badge></div>
      <ul>{unique.slice(0, 8).map((citation) => <li key={citation.source_id}><div><strong>{citation.title}</strong><small>{citation.publisher || 'Publisher unavailable'} · {String(citation.source_type || 'source').replaceAll('_', ' ')} · Retrieved {formatDate(citation.retrieved_at)} · {Math.round((citation.confidence ?? 0) * 100)}% confidence</small>{citation.snippet && <small>{citation.snippet}</small>}</div>{citation.url && <a href={citation.url} target="_blank" rel="noreferrer" aria-label={`Open ${citation.title}`}><Icon name="external" size={15} /></a>}</li>)}</ul>
    </section>
  )
}

function WorkflowNote() {
  return <p className="workflow-note"><Icon name="shield" size={15} /> Research reports can be incomplete. Review sources, assumptions, and unknowns before acting.</p>
}

function ErrorBanner({ message }) {
  return <div className="error-banner" role="alert"><strong>Could not complete the request.</strong><span>{message}</span></div>
}

function Spinner() {
  return <span className="spinner" aria-label="Loading" />
}

function formatDate(value) {
  if (!value) return 'Date unavailable'
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? 'Date unavailable' : date.toLocaleDateString()
}

function formatMoney(value) {
  if (value == null) return 'Not estimated'
  return new Intl.NumberFormat(undefined, { style: 'currency', currency: 'USD', maximumFractionDigits: 0 }).format(value)
}

function truncate(value, limit) {
  if (!value || value.length <= limit) return value
  return `${value.slice(0, limit - 1)}…`
}

export default App
