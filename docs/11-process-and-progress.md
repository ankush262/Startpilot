# 11 — Process and Progress (what's done till now)

Chronological record of how StartPilot was built, decisions made, and the teammate-by-teammate plan. Updated 2027-01-01.

## Timeline

### 1. Idea, brainstorm, reality check (2026-12-30)
- StartPilot defined: India-first multi-agent AI cofounder for student/first-time founders and MSMEs, one shared startup profile, specialised agents, cited evidence, approval gates.
- Market research, launch/finance plan, then a ground-reality check and global competitor check: the generic "AI cofounder" space is crowded and free general AI anchors price. Decision: keep StartPilot as the final-year project build, narrow and evidence-led; startup pivot (e.g. GST-notice pack for CA firms) remains an open decision, not yet chosen.
- Guardrails set: no fabricated analytics, market/score claims need sources + assumptions, legal output is information not advice, publishing needs human approval.

### 2. UI prototype (2026-12-31)
- End-to-end animated prototype (web + Figma): landing, auth, onboarding, dashboard, team, approvals, reports, settings.
- Iterated live with the founder: 10 agents → **7 named teammates** (Aarav, Meera, Kabir, Ananya, Rohan, Sana, Vikram); several colour schemes tried and reverted on his word; final **Warm Editorial** palette; short landing (not 7–8 pages); hidden scrollbar; no Design System section; Startup Pulse added; ChatGPT-style 1:1 Chat & Library (no group chat); auto-hide sidebar; liquid glass, gradient, shadows, blossom airflow, calm React-Bits-inspired motion.
- Deployed free on Vercel Hobby; main link chosen: **startpilotapp.vercel.app**.

### 3. Clean frontend + backend merge (2027-01-01)
- Founder's repo `ankush262/Startpilot` already had a FastAPI backend (`backend/`) and a React+Vite skeleton (`frontend/`). Decision: **do not take any other repo's frontend**; build our design as a clean React frontend on a separate branch, `startpilot-frontend`, `main` untouched.
- Frontend rebuilt **one page per file** so any human can modify it: `pages/`, `components/`, `layouts/`, `data/`, `services/`, `styles/`, hash router only in `App.jsx`.
- Wired to the real FastAPI APIs (capabilities/health, research, full validation, RAG assistant, RAG documents, agent runs) with clearly-labelled demo fallback. Backend has no auth endpoints, so auth is a local demo session.
- Build + backend tested live locally, branch pushed to GitHub.

### 4. Deploy frontend + backend free (2027-01-01)
- Backend deployed as **Python serverless functions on the same Vercel project/domain** (`api/index.py` + `vercel.json` rewrites): `/health`, `/api/v1/agents/...`, `/api/v1/rag/...` beside the static frontend. No separate server bill, no CORS issue.
- Limits accepted for demo/viva: ephemeral SQLite/RAG state in `/tmp`, cold starts, 60s function cap.
- API keys rule established after keys were pasted in chat: **keys only in Vercel Environment Variables, never chat/GitHub; pasted keys are rotated.**

### 5. Animation, idea entry, Full Idea Report
- Founder feedback: React frontend was less animated/clean than the prototype → motion system restored (glass nav, blur-text hero, rotating word, petals, spotlight cards, count-ups, page transitions, skeletons).
- **Idea entry once**: shared startup profile form; every teammate/report/topic uses it.
- **Full Idea Report**: 12 structured sections like a research report; then redesigned from stacked rectangles into an organised **bento grid** (33/67, 50/50, 33/33/33, 42/58 splits) on founder feedback.
- Chat replies became structured Markdown with profile context and prompt chips.

### 6. Demo login, skip, dashboard, responsive
- **Continue with demo account** + **Skip for now** guest entry on sign-in/sign-up.
- Dashboard rebuilt to match the prototype dashboard (score ring, tasks, trend, watch widgets), then cleaned using a Figma dashboard UI kit's principles (KPI cards, 75/25 chart split, consistent gaps, hierarchy).
- Whole site made **responsive**: breakpoints 1440/1024/768/480/375/320, mobile bottom nav + drawer, no horizontal overflow, 44px tap targets.
- Uiverse loader (Nawsome) and soft-shadow input (adamgiebl) added as reusable components with MIT credits, used across waiting states and all forms.

### 7. Sana — Marketing teammate ✅
- Backend marketing agent + workspace page: LinkedIn post generation (3 variants), rewrite, 7-day calendar, scheduling queue with **approval gate**, dummy publish mode, official LinkedIn API publishing when a token is added in Vercel env. No scraping, no password handling.
- **Auto topics**: marketing topics generated automatically from the idea profile + research findings; first topic auto-filled.
- **Seeded demo**: demo/guest login seeds CampusKart idea + labelled demo research so the whole system is testable immediately.
- Tests: marketing pytest suite passing; live generate/queue/publish-dummy verified.

### 8. Aarav — Research teammate ✅
- Docs checked first (PRD research capabilities; most doc files are stubs, PRD/agent/API docs carry detail).
- Aarav completed end-to-end: profile-aware input, focus modes (full/market/competitors/customer/trends), depth, executive summary, confidence (0 when nothing cited — no invented facts), citations/unknowns/next actions, status endpoint, dedicated Research workspace with bento results + Markdown download.
- Backend suite: **46 tests passing**. Live research endpoint verified.
- Known issue: live cited research needs a working Serper key in Vercel (403 from the exposed key); rotate it there.

## Decisions and why

| Decision | Why |
|---|---|
| 7 named teammates, not 10 agents | Founder direction; team feels human, roles clear |
| Warm Editorial, short landing, hidden scrollbar | Founder's exact palette/constraints; revert on his word |
| One page per file, clean structure | Any human can modify further easily |
| Separate branch, `main` untouched | Review before merge |
| Same-domain Vercel serverless backend | Free, simple, no CORS; limits fine for demo/viva |
| Demo fallback everywhere, labelled | System always testable; honesty about evidence |
| Approval gate before publishing | Safety; nothing posts/files/sends without the founder |
| Official LinkedIn API only | No ToS-violating automation, no passwords |
| Keys only in Vercel env | Pasted keys are exposed; rotate |
| One teammate at a time, tested | Quality per teammate, founder tests each |

## Workflows

**Branch workflow:** work on `startpilot-frontend` → commit locally → push branch to GitHub → founder reviews → merge to `main` later.

**Deploy workflow:** build frontend → deploy static + Python function to existing free Vercel project → verify `/`, `/health`, capabilities (+ changed endpoints) live → report. No purchases/domains/upgrades without explicit approval.

**Testing workflow:** backend `pytest`, frontend `npm run build`, live endpoint checks, demo-account walkthrough. A teammate is "done" only after tests + live verification.

**Teammate workflow:** read docs/PRD section → backend agent + schema + endpoints + tests → workspace page (own files) → wire profile/demo → deploy → founder tests → next teammate.

## Teammate plan and status

| Order | Teammate | Status | Notes |
|---|---|---|---|
| 1 | Aarav — Research & Intelligence | ✅ Done, tested | Workspace, focus modes, cited report |
| 2 | Sana — Marketing & Growth | ✅ Done, tested | LinkedIn agent, queue, auto topics (built before Aarav on founder request) |
| 3 | Meera — Validation & Strategy | ✅ Done | Workspace, 7-criteria score, build/pivot/kill, experiment/interview/pricing tests |
| 4 | Kabir — Planning & Product | ✅ Built & tested | MVP scope (must/should/could/won't), feature priorities, 30/60/90 roadmap, sprint board, architecture/entities/APIs, metrics; workspace at `#/app/planning` |
| 5 | Ananya — Legal & Trademark | ✅ Built & tested | Entity comparison, official-portal registration checklist, trademark search plan, compliance calendar, contracts, DPDP privacy; workspace at `#/app/legal`; information only, no filings |
| 6 | Rohan — Funding & Finance | ⏳ Planned | Schemes, funding, finance estimates |
| 7 | Vikram — Operations & Reporting | ⏳ Planned | Tasks, reports, monitoring |

## Open items

- Rotate Serper (and any pasted) keys in Vercel env; add LinkedIn token there when dummy account is ready.
- Backend auth + persistent database (replace demo session + ephemeral SQLite).
- Approvals/Startup Pulse backend endpoints.
- Scheduled-post cron for exact publish timing.
- Merge `startpilot-frontend` → `main` after review.
- Startup direction decision (academic build vs renamed paid test vs pivot) remains open.

- Kabir built next (one teammate at a time): backend planning agent + status/run endpoints, Planning workspace with demo CampusKart plan, backend suite green, deployed live. Next: Ananya — Legal & Trademark, only when founder says so.
- Ananya built next on founder approval: backend legal agent (sector-aware: FSSAI/RBI/health/marketplace/edtech notes, college IP NOC warning, DPDP checklist) + status/run endpoints, Legal workspace with demo CampusKart checklist, backend suite green, deployed live. Information only — no filings, no representation. Next: Rohan — Funding & Finance, only when founder says so.
