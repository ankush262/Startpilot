# StartPilot

![StartPilot logo](frontend/public/logo.png)

**Your AI cofounder team — enter your idea once, get research, validation, a full report, and marketing, from seven specialist teammates.**

🌐 **Live:** https://startpilotapp.vercel.app · Try **Continue with demo account** or **Skip for now** on the sign-in page — a seeded demo idea (CampusKart) with demo research is ready to test.

📖 **Docs:** [Process & progress](docs/11-process-and-progress.md) · [File guide — which file does what](docs/FILE-GUIDE.md) · [Marketing agent](docs/marketing-agent.md) · [Frontend README](frontend/README.md)

StartPilot is an India-first multi-agent AI cofounder platform for student founders, first-time founders and MSMEs, built as a final-year project. One shared startup profile feeds seven named AI teammates. Outputs are structured, approval-gated, and honest about evidence: citations when sources exist, `unknown` / labelled estimates when they do not — never fabricated facts.

## The team

| Teammate | Role | Status |
|---|---|---|
| **Aarav** | Research & Intelligence | ✅ Built + tested — own workspace, focus modes, cited report |
| **Meera** | Validation & Strategy | ✅ Done — workspace, score/verdict, 2-week experiment, tests |
| **Kabir** | Planning & Product | ✅ Built — MVP scope, roadmap, sprint board workspace |
| **Ananya** | Legal & Trademark | ✅ Built — entity comparison, registration/trademark/compliance checklists workspace (information only) |
| **Rohan** | Funding & Finance | ⏳ Planned |
| **Sana** | Marketing & Growth | ✅ Built + tested — LinkedIn agent, approval queue, auto topics |
| **Vikram** | Operations & Reporting | ⏳ Planned |

Teammates are built **one at a time and tested** before the next starts.

## Features done till now

- **Clean frontend, one page per file** — React + Vite, Warm Editorial design (alabaster `#FAF9F6`, stone `#F1EFEA`, charcoal `#1C1B19`, taupe `#6E6A63`, terracotta `#C85A32`), liquid glass, blossom airflow, layered shadows, hidden scrollbar, short landing.
- **Animation + responsive** — blur-text hero, rotating word, petals, spotlight cards, count-ups, page transitions, skeletons; breakpoints 1440→320, mobile bottom nav, no overflow; reduced-motion respected.
- **Auth entry** — sign-in/up (local demo session), **demo login**, **skip-for-now guest**.
- **Idea entry + shared profile** — enter once; every teammate/report/topic uses it. Demo/guest seeds CampusKart idea + labelled demo research for instant testing.
- **Dashboard** — KPI row, readiness score ring + breakdown, founder tasks, trend chart, team activity, competitor/funding/legal watch, chat-with-one-cofounder, approvals banner, Ctrl-K, auto-hide sidebar.
- **Full Idea Report** — 12 sections in an organised bento grid (33/67, 50/50, 33/33/33): verdict+score, market, competitors, validation, legal, funding, finance, marketing, roadmap, risks, next actions; downloadable Markdown.
- **Chat** — ChatGPT-style 1:1 only, structured replies, per-member history, prompt chips.
- **Aarav · Research** — focus modes, depth, citations/unknowns/confidence, bento results, download.
- **Sana · Marketing** — LinkedIn generation (3 variants), auto topics from your idea, rewrite, 7-day calendar, scheduling queue with approval gate, dummy mode, official LinkedIn API when connected.
- **Library / Pulse / Approvals / Reports / Settings** — RAG documents, demo-labelled news/discussions, approval diffs+undo, run timeline, export/delete/reset demo.
- **Uiverse components** — loader by [Nawsome](https://uiverse.io/Nawsome/slimy-tiger-93), input by [adamgiebl](https://uiverse.io/adamgiebl/ordinary-impala-4) (MIT, credits in files).

## Architecture

```text
Browser → Vercel (free Hobby, one domain: startpilotapp.vercel.app)
  ├── Static frontend   React + Vite (frontend/dist)
  └── Python serverless api/index.py → FastAPI (backend/app)
        ├── /health
        ├── /api/v1/agents/...  research · validation · branding · social · RAG · marketing
        └── /api/v1/rag/...     documents, folders, retrieval
              ├── LLM (optional: Gemini/OpenAI/Anthropic/OpenRouter)
              ├── Web search (Serper/Tavily or free fallback)
              └── SQLite in /tmp (EPHEMERAL on Vercel)
```

Same domain = frontend calls same-origin `/api/v1`, no production CORS setup. Every page falls back to labelled demo data when backend/keys are unavailable.

## Which file does what (summary)

Full guide: **[docs/FILE-GUIDE.md](docs/FILE-GUIDE.md)** — every file, what it's about, when to edit it.

| Area | Files | About |
|---|---|---|
| Pages | `frontend/src/pages/*.jsx` | One page per file: Landing, Dashboard, Chat, Research, Marketing, IdeaReport, Library… |
| Components | `frontend/src/components/` (+ `dashboard/ marketing/ report/ research/`) | Sidebar, TopBar, cards, widgets, Loader, TextInput |
| Design | `frontend/src/styles/tokens.css` + section CSS | Colours/fonts first, then base/components/motion/responsive |
| Team/demo data | `frontend/src/data/team.js`, `demo.js`, `demoResearch.js` | 7 cofounders, labelled demo data, seeded research |
| Client logic | `frontend/src/services/` | `api.js` all backend calls, `auth.js`, `profile.js`, `report.js`, `research.js` |
| Agents | `backend/app/agents/*.py` | One teammate/agent per file |
| API | `backend/app/api/*.py` | FastAPI routers under `/api/v1` |
| Contracts | `backend/app/schemas/*.py` | Pydantic request/response models |
| Knowledge | `backend/app/rag/`, `tools/`, `integrations/` | Documents/retrieval, search tools, LLM providers |
| Deploy | `api/index.py`, `vercel.json`, `requirements.txt` | Serverless entry, routing, deps |
| Docs | `docs/` | PRD/specs, process, file guide, marketing guide |

## Run locally

```bash
# Backend
cd backend && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn app.main:app --reload --port 8000   # docs at /docs

# Frontend (separate terminal)
cd frontend && npm install && npm run dev             # http://localhost:5173
npm run build                                          # production build
```

## Environment variables (names only)

Values live in **Vercel → `startpilot` → Settings → Environment Variables** or local `.env` (never committed).

`DEFAULT_AI_PROVIDER` · `GEMINI_API_KEY/MODEL` · `OPENAI_API_KEY/MODEL` · `ANTHROPIC_API_KEY/MODEL` · `OPENROUTER_API_KEY/MODEL/BASE_URL` · `SERPER_API_KEY` · `TAVILY_API_KEY` · `BRAVE_SEARCH_API_KEY` · `GOOGLE_SEARCH_API_KEY` · `GOOGLE_SEARCH_CX` · `LINKEDIN_ACCESS_TOKEN` · `LINKEDIN_PERSON_URN` · `FRONTEND_URL` · `VITE_API_BASE_URL` · `SECRET_KEY` · `DATABASE_URL`

> 🔐 **Keys only in Vercel env (or local `.env`). Never paste keys in chat, never commit them.** A pasted key is exposed — rotate it. All keys optional; fallbacks label missing evidence.

**Search needs no key:** Social Intelligence and Aarav research use a search provider layer (`backend/app/tools/search_providers.py`) — keyed Serper/Tavily/Brave/Google Programmable Search first when configured, always augmented by free Google News RSS (India locale), Bing RSS, DuckDuckGo, Reddit and Hacker News. A dead key (e.g. Serper 403) no longer empties results; providers tried/failed are reported in warnings/unknowns.

## API endpoints (prefix `/api/v1`)

| Area | Endpoints |
|---|---|
| Health/agents | `GET /health`, `GET /agents/capabilities`, `GET /agents/projects/{id}/runs` |
| Aarav | `GET /agents/research/status`, `POST /agents/research-intelligence/run` |
| Validation/branding/social/RAG | full-validation, branding-identity, social-intelligence, rag-assistant runs |
| Sana | `GET /agents/marketing/status`, `POST …/topics`, `POST …/generate-post`, `POST …/rewrite`, `GET …/calendar`, queue CRUD + approve/publish |
| Library | `POST /rag/documents/upload`, ingest-text, project documents/folders |

## Deployment & testing

Free Vercel Hobby, branch **`startpilot-frontend`** (`main` untouched until review): build frontend → deploy static + Python function → verify `/`, `/health`, capabilities live.

```bash
cd backend && .venv/bin/pytest   # 46 tests
cd frontend && npm run build     # must pass
```

## Roadmap & limitations

Next: **Rohan → Vikram**, then backend auth, persistent DB, post-scheduling cron, merge to `main`.

Limitations: no backend auth yet (demo session); ephemeral SQLite/RAG on Vercel; 60s function cap + cold starts; LinkedIn real posting needs official OAuth token in Vercel env; cited research needs a working search key; Approvals/Pulse are demo UI; legal/funding output is information, not professional advice.

## How a human modifies this

Change a page → its one file in `frontend/src/pages/`. Colours → `styles/tokens.css`. Team → `data/team.js`. Backend calls → `services/api.js`. Add a page → new file + one route line in `App.jsx` + sidebar entry. Add a teammate → agent + schema + route + tests + workspace page, test live, then next. See [FILE-GUIDE](docs/FILE-GUIDE.md).
