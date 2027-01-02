# planning_agent.py — Kabir · Planning & Product.
# Deterministic plan from profile + Meera/Aarav inputs; LLM may enrich
# vision/next actions when a key is configured. Estimates labelled.
from app.integrations.llm_provider import LLMProvider
from app.agents.quality import provenance
from app.schemas.planning import (
    BoardTask, Feature, Metric, PlanningReport, PlanningRequest, RoadmapPhase, Sprint,
)

CAPABILITIES = ["mvp_scope", "feature_prioritisation", "user_stories", "screens_flows",
                "tech_stack", "architecture", "database_entities", "api_list",
                "roadmap_30_60_90", "sprint_plan", "task_board", "metrics_kpis"]


class PlanningAgent:
    agent_name = "planning"

    def __init__(self, llm_provider: LLMProvider | None = None) -> None:
        self._llm = llm_provider

    async def run(self, req: PlanningRequest) -> PlanningReport:
        name = req.idea_name or "Your startup"
        cust = req.customer or "target customers"
        problem = req.problem or "the stated problem"
        solution = req.solution or req.pitch or "the proposed solution"
        decision = (req.validation_decision or "").lower()
        cautious = decision in ("pivot", "kill") or (req.validation_score or 100) < 60

        vision = (f"{name} helps {cust} solve {problem} through {solution}. "
                  f"First win: one narrow segment in {req.location} getting a repeatable, paid outcome.")
        if cautious:
            vision += " Meera's verdict says test before building — MVP stays concierge-thin until the gate passes."
        north_star = f"Weekly successful outcomes for {cust} (completed core job, not signups)"

        features = [
            Feature(name="Onboarding + profile", description="Capture customer, problem context and goal in under 2 minutes.", priority="must", impact=5, effort=2, acceptance="New user reaches first value without help."),
            Feature(name="Core workflow (happy path)", description=f"Single end-to-end flow delivering: {solution}.", priority="must", impact=5, effort=4, acceptance="10 pilot users complete it; failures logged."),
            Feature(name="Trust & verification basics", description="Identity/quality checks that make the outcome safe to pay for.", priority="must", impact=5, effort=3, acceptance="No unverified transaction in pilot."),
            Feature(name="Payments / commitment step", description="Deposit, pre-order or paid pilot — proof over praise.", priority="must", impact=5, effort=3, acceptance="At least 3 real payments in pilot."),
            Feature(name="Admin / concierge console", description="Founder manually fixes edge cases behind the scenes.", priority="must", impact=4, effort=2, acceptance="Every pilot case resolvable in <15 min."),
            Feature(name="Notifications", description="WhatsApp/email updates on status changes.", priority="should", impact=4, effort=2, acceptance="Users return without founder chasing."),
            Feature(name="Search & filters", description="Find the right option fast as supply grows.", priority="should", impact=3, effort=3, acceptance="Median time-to-match drops vs manual."),
            Feature(name="Reviews & ratings", description="Post-outcome ratings to build trust loop.", priority="could", impact=3, effort=2, acceptance="50% of completed jobs rated."),
            Feature(name="Referral / invite loop", description="Invite peers in the same segment/location.", priority="could", impact=3, effort=2, acceptance="Referral share measured, not assumed."),
            Feature(name="Native mobile apps", description="Deferred — responsive web/PWA first.", priority="wont", impact=2, effort=5, acceptance="Revisit after repeat usage proven."),
            Feature(name="AI automation of core ops", description="Deferred until manual process is understood.", priority="wont", impact=2, effort=5, acceptance="Manual playbook documented first."),
        ]
        scope = {k: [f.name for f in features if f.priority == k]
                 for k in ("must", "should", "could", "wont")}

        stories = [
            f"As {cust}, I can state my need in one minute so I get a relevant outcome fast.",
            "As a first-time user, I see price and trust signals before committing.",
            "As a paying user, I get status updates without chasing the founder.",
            "As the founder, I see every pilot case, payment and failure in one board.",
            "As a returning user, I repeat the core job in under half the first-time steps.",
        ]
        screens = ["Landing (one promise, price, pilot CTA)", "Sign up / demo entry",
                   "Onboarding profile", "Home dashboard (next action first)",
                   "Core workflow flow (3 steps max)", "Payment / commitment",
                   "Status & history", "Admin concierge console", "Settings & support"]

        stack = ["Frontend: React + Vite (responsive web/PWA first)",
                 "Backend: FastAPI (Python) — matches StartPilot stack",
                 "Database: PostgreSQL (SQLite only for local/demo)",
                 "Auth: email OTP or OAuth; no passwords stored by hand",
                 "Payments: Razorpay/UPI links for pilot (India-first)",
                 "Hosting: Vercel frontend + serverless/container backend, free tier first",
                 "Analytics: simple event log + weekly KPI sheet before heavy tooling"]
        architecture = [
            "Modular monolith first — one backend, clear modules (auth, core, payments, admin, notifications).",
            "API-first: frontend talks only to /api/v1; agents/jobs behind the same boundary.",
            "Approval gates for anything external (messages, payments, publishing).",
            "Audit log for every state change; demo data always labelled.",
            "Split services only when a module's load/team ownership demands it.",
        ]
        entities = ["users", "profiles", "listings/requests (core object)", "matches/orders",
                    "payments", "reviews", "notifications", "admin_tasks", "events (analytics)"]
        apis = ["POST /auth/otp, GET /me", "POST/GET /core (create, list, detail)",
                "POST /core/{id}/commit (payment/deposit)", "GET /admin/queue, PATCH /admin/{id}",
                "POST /reviews", "GET /metrics/weekly", "POST /notify (approval-gated)"]

        roadmap = [
            RoadmapPhase(horizon="30 days", title="Prove willingness to pay",
                         goal="Concierge MVP with 10 pilot users and first payments.",
                         milestones=["Week 1: landing + onboarding + core flow skeleton",
                                     "Week 2: concierge console + payment link",
                                     "Weeks 3-4: run pilot, fix top 5 failures daily"],
                         exit_gate=">=3 paid outcomes and >=5 repeat/intent signals, else pivot wedge."),
            RoadmapPhase(horizon="60 days", title="Make it repeatable",
                         goal="Self-serve happy path, notifications, trust loop.",
                         milestones=["Automate the 3 most manual steps", "Reviews + referral invite",
                                     "Second segment/location only if first repeats"],
                         exit_gate="Weekly successful outcomes growing 3 weeks straight."),
            RoadmapPhase(horizon="90 days", title="Decide scale or narrow",
                         goal="Unit economics + retention decide the next bet.",
                         milestones=["Pricing test v2", "CAC by channel measured",
                                     "Roadmap v2 from evidence, not opinions"],
                         exit_gate="Contribution per outcome positive or clear path; else narrow/pivot."),
        ]
        weeks = max(4, min(req.timeline_weeks, 12))
        themes = ["Landing + onboarding", "Core workflow v1", "Trust + payments",
                  "Concierge pilot launch", "Fix pilot failures", "Notifications + status",
                  "Search/filters", "Reviews + referral", "Pricing test v2",
                  "Analytics + KPI review", "Hardening + docs", "Scale/narrow decision"]
        sprints = [Sprint(week=f"Week {i+1}", theme=themes[i],
                          tasks=[f"Ship: {themes[i].lower()}", "Talk to 5 users", "Update KPI sheet"],
                          demo=f"Demo {themes[i].lower()} to 3 pilot users")
                   for i in range(weeks)]
        board = [
            BoardTask(title="Interview 10 target customers", column="doing", priority="P0"),
            BoardTask(title="Landing page with price + pilot CTA", column="todo", priority="P0"),
            BoardTask(title="Core workflow happy path", column="todo", priority="P0"),
            BoardTask(title="Payment/deposit link", column="todo", priority="P0"),
            BoardTask(title="Concierge admin board", column="todo", priority="P1"),
            BoardTask(title="Idea profile + research (Aarav/Meera)", column="done", priority="P0"),
        ]
        risks = [
            req.riskiest_assumption or "Willingness to pay is unproven — free alternatives may win.",
            "Scope creep: building should/could features before the paid pilot gate.",
            "Trust/safety failure in early transactions can kill word of mouth.",
            "Single-founder bandwidth: support load grows faster than automation.",
        ]
        if req.competitor_names:
            risks.append(f"Incumbents already serve this: {', '.join(req.competitor_names[:4])} — wedge must be narrow.")
        deps = ["Meera validation gate before heavy build", "Aarav competitor evidence refreshed monthly",
                "Payment provider KYC for live collections", "Ananya legal checklist before public launch"]
        metrics = [
            Metric(name="Weekly successful outcomes", target="Grow 3 weeks straight by day 60", why="North star: real value delivered"),
            Metric(name="Activation rate", target=">=40% signup -> first outcome (estimate)", why="Onboarding friction"),
            Metric(name="Paid conversion", target=">=3 payments in first pilot", why="Willingness to pay"),
            Metric(name="Repeat rate", target=">=30% second outcome in 30 days (estimate)", why="Retention before scale"),
            Metric(name="Founder minutes per outcome", target="Falling weekly", why="Automation readiness"),
        ]
        next_actions = [
            "Lock MVP must-list; move everything else to should/could in writing.",
            "Ship landing + onboarding this week; recruit 10 pilot users manually.",
            "Run Meera's experiment gate before building should-features.",
            "Review KPI sheet every Monday; kill/keep features by evidence.",
        ]
        unknowns = []
        if not req.validation_decision:
            unknowns.append("No Meera verdict yet — run Validation before committing build weeks.")
        if not req.research_findings:
            unknowns.append("No Aarav findings attached — competitor/customer evidence is thin.")
        if not req.revenue_model:
            unknowns.append("Revenue model unstated — pricing test must settle who pays.")
        confidence = 0.45 + (0.15 if req.validation_decision else 0) + (0.1 if req.research_findings else 0)

        source = "deterministic"
        if self._llm:
            try:
                res = await self._llm.generate_json(
                    system_prompt=("You are Kabir, planning cofounder. Never invent traction/revenue/citations. "
                                   "Return JSON: product_vision (string), extra_next_actions (list[str])."),
                    user_prompt=f"Idea: {name}. Pitch: {req.pitch}. Customer: {cust}. Problem: {problem}. "
                                f"Solution: {solution}. Stage: {req.stage}. Findings: {req.research_findings[:4]}")
                if res.status == "live" and res.content:
                    if isinstance(res.content.get("product_vision"), str) and res.content["product_vision"].strip():
                        vision = res.content["product_vision"].strip()
                    extra = [str(x) for x in res.content.get("extra_next_actions", []) if str(x).strip()]
                    next_actions = (next_actions + extra)[:7]
                    source = "llm+deterministic"
            except Exception:
                pass  # deterministic plan stands; never fake LLM output

        return PlanningReport(
            idea_name=name, focus=req.focus.value, source=source, provenance=provenance(source, req, sources_count=len(req.research_findings), confidence=round(min(confidence,0.85),2)),
            product_vision=vision, north_star=north_star, mvp_scope=scope,
            features=features, user_stories=stories, screens=screens,
            tech_stack=stack, architecture=architecture, database_entities=entities,
            api_list=apis, roadmap=roadmap, sprints=sprints, task_board=board,
            risks=risks, dependencies=deps, metrics=metrics,
            next_actions=next_actions, unknowns=unknowns,
            confidence=round(min(confidence, 0.85), 2))
