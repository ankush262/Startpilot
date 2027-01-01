# StartPilot Frontend

React 18 + Vite. Warm Editorial design, one page per file — easy for any human to modify.

## Run
```bash
cd frontend
npm install
npm run dev        # http://localhost:5173  (proxies /api to localhost:8000)
npm run build      # production build into dist/
```
Backend (separate terminal):
```bash
cd backend && pip install -r requirements.txt && uvicorn app.main:app --reload --port 8000
```
Env: copy `.env.example` to `.env` if the API is not on the same origin.
`VITE_API_BASE_URL=https://your-api.example.com` (no trailing slash). Empty = same origin / dev proxy.

## File structure — where to edit what
```
src/
  main.jsx            entry + style imports (order matters)
  App.jsx             hash router ONLY — add a page = 1 import + 1 line
  styles/             tokens.css (colours/fonts) · base.css · components.css · pages.css
  data/               team.js (7 cofounders) · demo.js (labelled demo data)
  services/           api.js (ALL backend calls) · auth.js (demo session) · storage.js (localStorage keys)
  components/         Sidebar · TopBar · TeamCard · GlassCard · StatusPill · Modal · Toast · EmptyState · Petals
  layouts/            PublicLayout (landing) · WorkspaceLayout (auto-hide sidebar)
  pages/              Landing · SignIn · SignUp · Onboarding · Dashboard · Team · Chat ·
                      Library · StartupPulse · Approvals · Reports · Settings · NotFound
```
Routes are hash-based (`#/app/chat`) so no server rewrites are needed.

## Backend mapping (FastAPI, prefix `/api/v1`)
| Page | Endpoint |
|---|---|
| TopBar / Dashboard | `GET /health`, `GET /api/v1/agents/capabilities` |
| Chat → Aarav | `POST /api/v1/agents/research-intelligence/run` |
| Chat → Meera | `POST /api/v1/agents/full-validation-workflow/run` |
| Chat → others | `POST /api/v1/agents/rag-assistant/run` |
| Library | `GET/POST/PATCH/DELETE /api/v1/rag/projects/{id}/documents|folders`, `POST /api/v1/rag/documents/upload` |
| Reports | `GET /api/v1/agents/projects/{id}/runs` |

Every page falls back to clearly-labelled demo data when the backend is unreachable.

## Known gaps
- **No backend auth yet** — Sign in/up is a local demo session (`services/auth.js`, marked TODO).
- Approvals & Startup Pulse are UI + demo data; no backend endpoints exist for them yet.
- Project ID defaults to `demo-project` (change in Settings/Library).
