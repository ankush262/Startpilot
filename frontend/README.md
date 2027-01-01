# StartPilot Frontend

React 18 + Vite. Warm Editorial design, **one page per file** — easy for any human to modify.
Live: https://startpilotapp.vercel.app · Full file guide: [`../docs/FILE-GUIDE.md`](../docs/FILE-GUIDE.md) · Process: [`../docs/11-process-and-progress.md`](../docs/11-process-and-progress.md)

## Run
```bash
cd frontend
npm install
npm run dev        # http://localhost:5173 (proxies /api to localhost:8000)
npm run build      # production build into dist/
```
Backend (separate terminal): `cd backend && pip install -r requirements.txt && uvicorn app.main:app --reload --port 8000`
Env: `VITE_API_BASE_URL` empty = same origin / dev proxy. No secrets in frontend env.

## Structure — where to edit what
```
src/
  main.jsx            entry + style imports (order matters)
  App.jsx             hash router ONLY — add a page = 1 import + 1 line
  pages/              Landing SignIn SignUp AuthForm Onboarding Dashboard Team
                      Chat Research(Aarav) Marketing(Sana) IdeaReport Library
                      StartupPulse Approvals Reports Settings NotFound
  components/         Sidebar TopBar TeamCard GlassCard StatusPill Modal Toast
                      EmptyState Petals MagneticButton Markdown IdeaForm
                      Loader(Uiverse/Nawsome) TextInput(Uiverse/adamgiebl)
    dashboard/        KpiRow ReadinessScore FounderTasks ReadinessTrend
                      TeamActivity WatchWidgets ChatWithCofounder RecentActivity
    marketing/        PostCard QueueList CalendarStrip
    report/           ScoreCard MarketBars RoadmapTimeline
    research/         ResearchBrief ResearchResults
  layouts/            PublicLayout · WorkspaceLayout (auto-hide sidebar)
  data/               team.js (7 cofounders) · demo.js · demoResearch.js (seed)
  hooks/              useReveal useCountUp useParallax useRotatingWord
  services/           api.js (ALL backend calls) auth.js profile.js
                      report.js research.js storage.js
  styles/             tokens base components pages motion dashboard report
                      marketing research workspace responsive loader text-input
```
Routes are hash-based (`#/app/chat`, `#/app/research`, `#/app/marketing`, `#/app/report`).

## Backend mapping (FastAPI, prefix `/api/v1`)
| Page | Endpoint |
|---|---|
| TopBar/Dashboard | `GET /health`, `GET /agents/capabilities` |
| Chat → Aarav / Meera / others | research run / full-validation run / rag-assistant run |
| Research (Aarav) | `GET /agents/research/status`, `POST /agents/research-intelligence/run` |
| Marketing (Sana) | `/agents/marketing/status|topics|generate-post|rewrite|calendar|queue…` |
| Idea Report | full-validation + research + rag-assistant with saved profile |
| Library | `/rag/projects/{id}/documents|folders`, `POST /rag/documents/upload` |
| Reports | `GET /agents/projects/{id}/runs` |

Every page falls back to clearly-labelled demo data when the backend is unreachable. Demo/guest login seeds CampusKart idea + demo research.

## Known gaps
- No backend auth yet — local demo/guest session (`services/auth.js`).
- Approvals & Startup Pulse: UI + demo data, no backend endpoints yet.
- Project ID defaults to `demo-project` (Settings/Library).
