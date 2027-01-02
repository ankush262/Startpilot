# StartPilot File Guide — which file does what

Every important file in the repo: what it does, what it's about, and when a human should edit it. Generated from actual file inspection. Rule of thumb: **one page = one file, one component = one file, one agent = one file.**

## Root

| File | What it does / about | Edit when |
|---|---|---|
| `README.md` | Project overview, team, features, architecture, run/deploy, roadmap | Features/team/status change |
| `vercel.json` | Vercel build (`frontend/dist`), Python function config (60s, includes `backend/app/**`), rewrites `/api/*` + `/health` → function, SPA fallback | Deploy routing/build changes |
| `api/index.py` | Vercel serverless entrypoint wrapping the FastAPI app; SQLite paths → `/tmp` | Serverless entry/env behaviour changes |
| `requirements.txt` | Light backend deps for the Vercel Python function | Backend dependency changes |
| `.env.example` | Environment variable **names only** (never real keys) | New env var added |
| `.gitignore` | Keeps `.env`, builds, caches out of Git | New generated files appear |
| `docker-compose.yml` | Local container setup (frontend/backend/db) | Local Docker workflow changes |
| `Figma design/*.png` | Reference design screenshots | Design references update |

## Frontend — entry & routing

| File | What it does / about | Edit when |
|---|---|---|
| `frontend/index.html` | HTML shell, title, fonts, root div | Title/meta/fonts change |
| `frontend/package.json` | React+Vite deps and `dev/build/preview` scripts | Adding a dependency/script |
| `frontend/vite.config.js` | Vite + React plugin, dev proxy `/api` → localhost:8000 | Dev server/proxy changes |
| `frontend/.env.example` | `VITE_API_BASE_URL` name only | API origin config changes |
| `frontend/README.md` | Frontend structure, run steps, backend mapping | Frontend structure changes |
| `frontend/src/main.jsx` | Entry point; imports styles **in order** and mounts App | Adding a global stylesheet |
| `frontend/src/App.jsx` | Hash router **only** — one import + one line per page | Adding/removing a page |

## Frontend — pages (`frontend/src/pages/`, one page per file)

| File | What it does / about | Edit when |
|---|---|---|
| `Landing.jsx` | Short 3-section landing: hero, team/how, CTA; petals, rotating word, count-up | Landing copy/sections |
| `SignIn.jsx` / `SignUp.jsx` | Thin wrappers rendering the shared auth form | Auth page titles |
| `AuthForm.jsx` | Sign-in/up form + **demo login** + **skip-for-now guest** | Auth behaviour/options |
| `Onboarding.jsx` | Enter your idea once → shared startup profile | Onboarding fields/flow |
| `Dashboard.jsx` | Founder dashboard composition: KPI row, score, tasks, trend, watch widgets, chat entry | Dashboard layout/widgets |
| `Team.jsx` | 7-member roster, filters, progress, Ask/Assign/Open workspace | Team page behaviour |
| `Chat.jsx` | ChatGPT-style 1:1 chat, member picker, history, suggested prompts | Chat behaviour |
| `Research.jsx` | **Aarav workspace**: brief form, run, bento results, download | Research UI |
| `Marketing.jsx` | **Sana workspace**: auto topics, composer, variants, queue, calendar | Marketing UI |
| `IdeaReport.jsx` | Full Idea Report, 12 sections, bento grid, download/print | Report sections/layout |
| `Library.jsx` | RAG documents: upload, search/filter, preview, delete+undo | Library behaviour |
| `StartupPulse.jsx` | News/research/discussions UI (demo data labelled) | Pulse content/filters |
| `Approvals.jsx` | Approval gate cards, diff, approve/reject + undo (demo) | Approvals UI |
| `Reports.jsx` | Agent-run history timeline, download JSON | Reports UI |
| `Settings.jsx` | Session, profile, project ID, backend status, export/delete/reset demo | Settings options |
| `NotFound.jsx` | Unknown-route page | 404 copy |

## Frontend — components (`frontend/src/components/`)

| File | What it does / about | Edit when |
|---|---|---|
| `Sidebar.jsx` | Auto-hide numbered sidebar, pin, mobile drawer/bottom nav | Nav items/behaviour |
| `TopBar.jsx` | Breadcrumb, Ctrl-K search, notifications, session/backend pills | Top bar |
| `TeamCard.jsx` | One cofounder card (avatar, role, status, progress) | Card design |
| `GlassCard.jsx` | Liquid-glass card wrapper | Glass style |
| `StatusPill.jsx` | Status/backend/demo pill | Pill variants |
| `Modal.jsx` / `Toast.jsx` / `EmptyState.jsx` | Dialog, toast notifications, empty states | Shared UI behaviour |
| `Petals.jsx` | Blossom airflow petals (landing) | Petal motion/density |
| `MagneticButton.jsx` | Gradient CTA with magnetic hover + sheen | CTA behaviour |
| `Markdown.jsx` | Safe structured rendering of agent replies (headings/bullets/tables) | Reply formatting |
| `IdeaForm.jsx` | Shared idea-entry form (onboarding/dashboard/report) | Idea fields |
| `Loader.jsx` + `styles/loader.css` | Uiverse five-square loader by Nawsome (MIT, credit in file) | Loading indicator |
| `TextInput.jsx` + `styles/text-input.css` | Uiverse soft-shadow input by adamgiebl (MIT, credit in file), all forms | Input style |
| `dashboard/KpiRow.jsx` | 4 KPI cards with delta + next action | KPI set |
| `dashboard/ReadinessScore.jsx` | Score ring + breakdown bars | Score display |
| `dashboard/FounderTasks.jsx` | Weekly task checklist, persisted | Tasks widget |
| `dashboard/ReadinessTrend.jsx` | Animated SVG trend chart + tabs | Trend chart |
| `dashboard/TeamActivity.jsx` | Activity bars + summary | Activity widget |
| `dashboard/WatchWidgets.jsx` | Competitor / funding / legal watch trio | Watch widgets |
| `dashboard/ChatWithCofounder.jsx` | Pick-one-cofounder tiles + mini composer | Dashboard chat entry |
| `dashboard/RecentActivity.jsx` | Recent items + activity log | Recent/activity |
| `marketing/PostCard.jsx` | LinkedIn-preview post variant card, edit/copy/schedule | Post card |
| `marketing/QueueList.jsx` | Post queue with statuses + approve/publish | Queue UI |
| `marketing/CalendarStrip.jsx` | 7-day content calendar, click-to-load topic | Calendar UI |
| `report/ScoreCard.jsx` | Report score ring card | Report score |
| `report/MarketBars.jsx` | TAM/SAM/SOM nested bars | Market visual |
| `report/RoadmapTimeline.jsx` | 30/60/90 roadmap timeline | Roadmap visual |
| `research/ResearchBrief.jsx` | Aarav brief form (focus/depth/geography) | Research form |
| `research/ResearchResults.jsx` | Aarav bento results + citations | Research results |

## Frontend — layouts, data, hooks, services, styles

| File | What it does / about | Edit when |
|---|---|---|
| `layouts/PublicLayout.jsx` | Landing/auth shell with glass pill nav | Public shell |
| `layouts/WorkspaceLayout.jsx` | Workspace shell: auto-hide sidebar, toasts | Workspace shell |
| `data/team.js` | **The 7 cofounders**: names, roles, status, quick prompts | Team changes |
| `data/demo.js` | Labelled demo data (pulse, approvals, tasks…) | Demo content |
| `data/demoResearch.js` | Seeded CampusKart demo idea research + local topic fallback | Demo seed |
| `hooks/useReveal.js` | Scroll-reveal animation | Reveal behaviour |
| `hooks/useCountUp.js` | Animated number counters | Counter behaviour |
| `hooks/useParallax.js` | Mouse/scroll parallax layers | Parallax |
| `hooks/useRotatingWord.js` | Rotating hero word | Hero rotation |
| `services/api.js` | **All backend calls** in one place + response validation | Any endpoint change |
| `services/auth.js` | Local demo/guest/user session (TODO: backend auth) | Auth/session |
| `services/profile.js` | Shared startup profile + demo seeding/reset | Profile fields/seed |
| `services/report.js` | Builds Full Idea Report sections from backend + labelled estimates | Report logic |
| `services/research.js` | Aarav research calls + last-research storage | Research client logic |
| `services/storage.js` | localStorage keys/helpers | Stored state |
| `styles/tokens.css` | **Colours, fonts, spacing, shadows — edit design here first** | Design tokens |
| `styles/base.css` | Reset, typography, hidden scrollbar | Base styles |
| `styles/components.css` | Cards, buttons, pills, modal, toast | Component styles |
| `styles/pages.css` | Page-level styles incl. auth | Page styles |
| `styles/motion.css` | Animation durations/easing/keyframes, reduced-motion | Motion system |
| `styles/dashboard.css` / `report.css` / `marketing.css` / `research.css` / `workspace.css` | Section styles incl. bento grids | Section layout |
| `styles/responsive.css` | Breakpoints 1440→320, bottom nav, overflow guards | Responsive behaviour |

## Backend — app (`backend/app/`)

| File | What it does / about | Edit when |
|---|---|---|
| `main.py` | FastAPI app, CORS, `/health`, router mount | App-level config |
| `core/config.py` | Settings from env (LLM/search/LinkedIn keys, frontend URL) | New env var |
| `api/router.py` | Mounts all routers under `/api/v1` | Adding a router |
| `api/intelligence.py` | Agent endpoints: capabilities, research, validation, branding, social, RAG assistant, runs | Agent endpoints |
| `api/marketing.py` | Sana endpoints: status/topics/generate/rewrite/calendar/queue/approve/publish | Marketing endpoints |
| `api/rag.py` | Library endpoints: upload/ingest/documents/folders | Library endpoints |
| `agents/base.py` | Base specialist agent + run context/metadata | Shared agent behaviour |
| `agents/research_intelligence.py` | **Aarav**: market/competitors/customer/trends, citations, confidence | Research logic |
| `agents/startup_validation.py` | **Meera core**: validation workflow + scoring | Validation logic |
| `agents/social_intelligence.py` | Social/trend signals agent | Social logic |
| `agents/branding_identity.py` | Names, domain/trademark mentions, logo concepts, taglines (Ananya-adjacent) | Branding logic |
| `agents/rag_assistant.py` | Document-grounded assistant answers with citations | RAG assistant |
| `agents/marketing_agent.py` | **Sana**: LinkedIn generation, topics, calendar, queue, official-API publish | Marketing logic |
| `orchestrator/intelligence_workflow.py` | Multi-agent full-validation workflow | Workflow order |
| `services/intelligence_service.py` | Wires agents + tools + run storage for the API | Service wiring |
| `integrations/llm_provider.py` | Gemini/OpenAI/Anthropic/OpenRouter provider abstraction | LLM providers |
| `tools/research_tools.py` | Web search (Serper/Tavily/free fallback), citations | Search tools |
| `tools/social_tools.py` | Social/public signal fetching | Social tools |
| `tools/base.py` | Tool base types/helpers | Shared tool code |
| `rag/document_loader.py` | Extract text/pages from uploaded docs (PDF etc.) | File formats |
| `rag/chunker.py` | Split documents into chunks | Chunking |
| `rag/embeddings.py` | Embedding provider (hashing fallback) | Embeddings |
| `rag/store.py` | In-memory/SQLite document + folder store, retrieval | RAG storage |
| `rag/models.py` | Document/folder record models | RAG models |
| `repositories/agent_runs.py` | SQLite agent-run history | Run storage |
| `schemas/*.py` | Pydantic request/response contracts per agent (`research_intelligence`, `startup_validation`, `marketing`, `branding_identity`, `social_intelligence`, `rag_assistant`, `evidence`, `files`) | API contract changes |
| `models/`, `workers/` | Scaffold packages (future DB models/background jobs) | When those land |
| `backend/requirements.txt` | Backend Python deps | Dependency changes |
| `backend/tests/test_*.py` | Pytest suite per agent/API (46 tests) | Every backend change |
| `backend/alembic/` | DB migration scaffold | Real DB migrations |

## Docs & scaffold

| File | What it does / about | Edit when |
|---|---|---|
| `docs/11-process-and-progress.md` | **Process + progress till now**, decisions, teammate plan | After each milestone |
| `docs/FILE-GUIDE.md` | This file | Files added/removed |
| `docs/marketing-agent.md` | Sana guide + LinkedIn connection steps | Marketing changes |
| `docs/01…10-*.md` | Product/architecture/agent/API/UI/RAG/security/plan/testing docs (some stubs) | Spec changes |
| `docs/AI_Cofounder_Document_*.md` | Full PRD + UI/UX specification source documents | Reference only |
| `database/`, `infrastructure/` | Schema/migration/Docker/monitoring scaffold folders | Infra work |

| `frontend/src/pages/Validation.jsx` | **Meera workspace** page | Validation UI |
| `frontend/src/services/validation.js` | Meera result normalise/demo/markdown | Validation data |
| `frontend/src/components/validation/ValidationResults.jsx` | Meera bento results | Validation cards |
