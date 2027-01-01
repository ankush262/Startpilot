# AI Cofounder --- Product Requirements Document (PRD)

**Document:** 01 \| **Version:** 1.0 \| **Status:** Working baseline

## 1. Product overview

AI Cofounder is a founder workspace that connects startup research, idea
validation, business planning, project execution, and software MVP
planning in one persistent project environment. Its product hypothesis
is that founders need evidence, decisions, plans, and tasks to remain
connected as their startup develops. This hypothesis requires user
validation.

**Vision:** Help founders make better startup decisions and turn ideas
into evidence-backed plans and practical next steps.

## 2. Problem

Early-stage founders use disconnected tools for research, competitor
analysis, business planning, finance, legal information, marketing, and
product development. This causes repeated work, lost context, plans
disconnected from evidence, unclear priorities, and fragmented
decisions.

## 3. Target users

Initial segment: individual founders and small early-stage startup
teams. - Idea-stage founders needing market context, competitor
research, and validation. - Early-stage founders needing business
models, roadmaps, priorities, and execution support. - Technical
founders/student builders needing requirements, stack options,
architecture, and MVP tasks. - Research-driven founders needing deep
research, traceable sources, and reusable project knowledge.

## 4. Four permanent founder outcomes

1.  Validate a startup idea through market research and competitor
    analysis.
2.  Turn an idea into a business plan and execution roadmap.
3.  Conduct deep, evidence-backed research on business questions.
4.  Plan and build a software startup from idea to MVP.

All four remain in the long-term vision. Initial software support covers
requirements, feature planning, architecture, and implementation
tasks---not autonomous production deployment.

## 5. Goals and non-goals

### Goals

-   Start founders with a clear idea-intake and validation journey.
-   Generate structured, evidence-backed assessments.
-   Connect project context, research, assumptions, decisions,
    artifacts, and tasks.
-   Turn insights into plans and roadmaps.
-   Support cited research and document retrieval.
-   Make uncertainty, missing evidence, and conflicting sources visible.
-   Keep consequential external actions under founder control.
-   Establish a foundation for future SaaS.

### Initial MVP non-goals

No guarantee of startup success; no replacement for
legal/accounting/financial professionals; no automatic company
registration, legal declarations, payments, ad spend, investor outreach,
arbitrary social publishing, or autonomous production software
deployment. Do not promise access to every platform or commercial
database. Do not begin with microservices without a measured need.

## 6. Main user journey

``` mermaid
flowchart TD
 A[Create project] --> B[Enter idea and context]
 B --> C[Clarify missing information]
 C --> D[Start idea validation]
 D --> E[Market and customer research]
 D --> F[Competitor analysis]
 E --> G[Evidence synthesis and verification]
 F --> G
 G --> H[Initial validation report]
 H --> I[Founder reviews facts and assumptions]
 I --> J[Business plan, deeper research, or MVP plan]
 J --> K[Roadmap and tasks]
```

Experience principles: explain system activity; show long-running
progress; expose citations and limitations; allow input/assumption
corrections; save outputs to project; founder decides which
recommendations to act on.

## 7. Functional requirements

Priority: P0 = MVP, P1 = next stage, P2 = later.

### 7.1 Workspace and dashboard

  ------------------------------------------------------------------------
  ID               Requirement                   Priority Acceptance
                                                          criteria
  ---------------- ---------------- --------------------- ----------------
  FR-001           Project                             P0 Create, view,
                   management                             edit, archive
                                                          project.

  FR-002           Persistent                          P0 Idea, customer,
                   project context                        geography,
                                                          stage,
                                                          constraints
                                                          saved and
                                                          reused.

  FR-003           Founder                             P0 Shows status,
                   dashboard                              activity, next
                                                          actions,
                                                          progress.

  FR-004           Activity                            P1 Workflow,
                   timeline                               document, task,
                                                          approval events
                                                          visible.

  FR-005           Team members and                    P1 Project access
                   roles                                  follows assigned
                                                          role.
  ------------------------------------------------------------------------

### 7.2 Idea validation

  --------------------------------------------------------------------------------
  ID               Requirement                           Priority Acceptance
                                                                  criteria
  ---------------- ------------------------ --------------------- ----------------
  FR-010           Idea intake                                 P0 Accept idea and
                                                                  optional
                                                                  customer,
                                                                  geography,
                                                                  stage,
                                                                  constraints.

  FR-011           Clarifying questions                        P0 Ask targeted
                                                                  questions for
                                                                  essential
                                                                  missing context.

  FR-012           Market/customer research                    P0 Findings link to
                                                                  relevant sources
                                                                  where available.

  FR-013           Competitor/alternative                      P0 Compare
                   analysis                                       alternatives and
                                                                  disclose
                                                                  evidence gaps.

  FR-014           Facts vs assumptions                        P0 Label sourced
                                                                  facts,
                                                                  assumptions,
                                                                  hypotheses,
                                                                  unknowns.

  FR-015           Validation report                           P0 Strengths,
                                                                  risks, unknowns,
                                                                  experiments
                                                                  included.

  FR-016           Explainable score                           P1 Criteria
                                                                  visible; score
                                                                  is not a
                                                                  guarantee.

  FR-017           Save and rerun                              P0 Persist report
                   assessment                                     and rerun after
                                                                  input changes.
  --------------------------------------------------------------------------------

### 7.3 Research and knowledge

  -------------------------------------------------------------------------------
  ID               Requirement                      Priority Acceptance criteria
  ---------------- ------------------- --------------------- --------------------
  FR-020           Business research                      P0 Project-related
                   Q&A                                       answers include
                                                             sources.

  FR-021           Document upload                        P0 Supported files
                                                             upload with
                                                             processing status.

  FR-022           Chat with documents                    P1 Retrieve relevant
                                                             sections and page
                                                             references where
                                                             possible.

  FR-023           Project knowledge                      P0 Approved
                   base                                      research/artifacts
                                                             reusable in later
                                                             workflows.

  FR-024           Source details and                     P0 Display available
                   citations                                 title, URL/file,
                                                             retrieval details.

  FR-025           News/paper                             P1 Distinguish source
                   summaries                                 content from
                                                             interpretation.

  FR-026           Conflicting/stale                      P1 Conflicts and dates
                   sources                                   visible.
  -------------------------------------------------------------------------------

### 7.4 Business planning

  ------------------------------------------------------------------------
  ID               Requirement                   Priority Acceptance
                                                          criteria
  ---------------- ---------------- --------------------- ----------------
  FR-030           Lean Canvas /                       P0 Editable
                   BMC                                    structured
                                                          sections.

  FR-031           Vision, mission,                    P1 Editable
                   goals                                  strategic
                                                          statements and
                                                          measurable
                                                          goals.

  FR-032           Roadmap                             P0 Phases,
                                                          milestones,
                                                          dependencies,
                                                          priorities.

  FR-033           Tasks                               P0 Create,
                                                          prioritize,
                                                          update tasks.

  FR-034           Risks and                           P0 Include risks,
                   assumptions                            assumptions,
                                                          validation
                                                          actions.

  FR-035           KPI tracking                        P1 Record metrics
                                                          and view
                                                          progress.

  FR-036           Weekly summary                      P2 Summarize
                                                          project activity
                                                          and missing
                                                          data.
  ------------------------------------------------------------------------

### 7.5 Software MVP planning

  -------------------------------------------------------------------------
  ID               Requirement                    Priority Acceptance
                                                           criteria
  ---------------- ----------------- --------------------- ----------------
  FR-040           Product                              P0 Define problem,
                   requirements                            users, use
                                                           cases,
                                                           requirements.

  FR-041           Feature                              P0 Editable
                   prioritization                          priorities with
                                                           rationale.

  FR-042           Technology                           P0 Trade-offs and
                   suggestions                             assumptions
                                                           included.

  FR-043           High-level                           P0 Major components
                   architecture                            and data flow
                                                           shown.

  FR-044           Implementation                       P0 Requirements
                   roadmap                                 convert into
                                                           ordered build
                                                           tasks.

  FR-045           Autonomous                           P2 Excluded from
                   code/deployment                         MVP; needs later
                                                           safety design.
  -------------------------------------------------------------------------

### 7.6 Business, finance, legal, funding, growth

  ---------------------------------------------------------------------------
  ID               Requirement                      Priority Acceptance
                                                             criteria
  ---------------- ------------------- --------------------- ----------------
  FR-050           Financial estimates                    P1 Visible,
                                                             editable
                                                             assumptions and
                                                             formulas.

  FR-051           Revenue/pricing                        P1 Options include
                   models                                    rationale and
                                                             risks.

  FR-052           Funding/scheme                         P1 Source, date,
                   discovery                                 eligibility,
                                                             limitations.

  FR-053           Pitch content                          P1 Uses project
                                                             evidence; marks
                                                             missing
                                                             traction.

  FR-054           India-first                            P1 Official sources
                   registration                              and
                   guidance                                  informational
                                                             disclaimer.

  FR-055           Legal                                  P2 Clearly marked
                   checklists/drafts                         for professional
                                                             review.

  FR-056           GTM/marketing plans                    P1 Audience,
                                                             positioning,
                                                             channels,
                                                             experiments,
                                                             metrics.

  FR-057           Social/blog drafts                     P1 Editable before
                                                             publishing.

  FR-058           Publish/schedule                       P2 Supported
                   content                                   authorized
                                                             integration and
                                                             approval policy
                                                             only.
  ---------------------------------------------------------------------------

### 7.7 Workflow and approvals

  ------------------------------------------------------------------------
  ID               Requirement                   Priority Acceptance
                                                          criteria
  ---------------- ---------------- --------------------- ----------------
  FR-060           Async workflows                     P0 Return workflow
                                                          ID without
                                                          blocking for
                                                          completion.

  FR-061           Progress display                    P0 State, completed
                                                          tasks, failures
                                                          visible.

  FR-062           Partial                             P0 Preserve useful
                   completion                             outputs after
                                                          later-step
                                                          failure.

  FR-063           Resume workflow                     P1 Resume from
                                                          checkpoint
                                                          without
                                                          duplicate
                                                          completed work.

  FR-064           Approval gates                      P0 Consequential
                                                          actions wait for
                                                          explicit
                                                          decision.

  FR-065           Approval audit                      P0 Record decision,
                                                          approver,
                                                          preview,
                                                          execution
                                                          result.

  FR-066           Notifications                       P1 Relevant,
                                                          configurable
                                                          reminders and
                                                          alerts.
  ------------------------------------------------------------------------

## 8. Full long-term feature catalogue

This catalogue is the long-term vision. Phase features; do not silently
remove them.

-   **Research & Market Intelligence (14):** competitor analysis
    (history/products/funding/customers/future plans); existing solution
    analysis; research paper discovery (IEEE/arXiv/Google Scholar);
    latest news aggregation; market trends; TAM/SAM/SOM; industry
    reports; SWOT; gap analysis; customer pain points; emerging
    technology tracking; opportunity detection; startup failure and shutdown
    postmortem research using cited public web-search results; news and
    blog/editorial article discovery with linked sources. When founders do
    not name competitors, discover potential company matches and label them
    as unverified, source-linked leads.
-   **Social Intelligence (9):** Product Hunt monitoring; LinkedIn
    company updates/posts; Reddit; Facebook communities; X trends;
    Hacker News; YouTube startup insights; community sentiment;
    competitor social tracking.
-   Similar Product Hunt launches should be shown alongside comparable
    companies and existing solutions, with descriptions, engagement signals,
    and links to both the launch and product website when available.
-   **Startup Validation (7):** AI idea validation; Lean Canvas;
    Business Model Canvas; customer personas; problem-solution fit;
    product-market-fit score; AI feedback/recommendations.
-   **Business Planning (10):** vision/mission; goals/OKRs; startup
    roadmap; milestones; task management; priority management; risk
    assessment; resource planning; team planning; KPI dashboard.
-   **Branding & Identity (6):** company names; domain availability;
    trademark search; logo ideas; brand identity; tagline.
-   **Legal & Compliance (8):** registration guide; trademark guidance;
    IP guidance; legal documents checklist; compliance roadmap; privacy
    policy; terms; NDA.
-   **Marketing & Growth (10):** GTM; marketing roadmap; LinkedIn
    strategy; automatic LinkedIn post generation; blog/article
    generation; SEO; email campaigns; social calendar; launch strategy;
    Product Hunt checklist.
-   **Funding & Finance (10):** angel recommendations; VC
    recommendations; government schemes; grants; pitch deck; financial
    projections; revenue models; pricing; valuation estimate; investor
    readiness score.
-   **Team Building (7):** cofounder matching; team recommendations;
    hiring suggestions; skill-gap analysis; role descriptions;
    freelancers; team structure.
-   **AI Research Assistant / RAG (7):** chat with research papers; chat
    with uploaded PDFs; news summaries; startup knowledge base;
    competitor knowledge base; AI reports; citations.
-   **Product Development (8):** MVP planning; feature prioritization;
    feature voting; tech stack; architecture suggestions; API
    recommendations; UI/UX inspiration; development timeline.
-   **Founder Dashboard (8):** founder health dashboard; progress
    tracker; daily tasks; weekly reports; AI recommendations; risk
    alerts; milestone tracking; explainable startup score 0--100.
-   **AI Automation (8):** daily briefing; competitor change detection;
    funding alerts; news alerts; automatic reports; meeting summaries;
    reminders; workflow automation.
-   **Analytics (6):** growth, user, marketing, financial, and product
    analytics; competitor benchmarking.
-   **Collaboration (6):** team workspace; shared docs; task
    collaboration; comments; role-based access; activity timeline.
-   **Integrations (10):** GitHub; Notion; Slack; Google Drive; Google
    Calendar; Jira; Trello; Figma; Zapier; email.
-   **Export & Reports (5):** PDF; PowerPoint pitch; Excel/CSV; investor
    report; market research report.
-   **Future AI Features (13):** AI Founder Mentor; Business Consultant;
    Pitch Coach; Negotiation Assistant; Financial Advisor mode; Legal
    Assistant mode; Product Manager mode; Marketing Manager mode; Sales
    Coach; Growth Advisor; Decision Support; Startup Success Prediction;
    Multi-agent AI collaboration.

Counts are catalogue groupings, not delivery estimates. Features depend
on API access, permissions, licensing, and jurisdiction.

## 9. AI capability model

Capability domains: Market Research; Competitor Analysis; Financial
Modeling; Pitch & Investor Readiness; Legal, Registration & Compliance;
Funding Discovery; Marketing & Social Media; Business Planning &
Execution; Software MVP Planning.

These are reusable capability modules/workflows, not necessarily
independent autonomous services. Common workflow: understand
goal/context → clarify gaps → plan work → parallelize independent
research → collect evidence → separate
facts/assumptions/conflicts/unknowns → verify claims/calculations →
create artifacts/actions → request approval where needed → save project
knowledge.

**Evidence loop:** Hypothesis → Evidence → Facts / Assumptions /
Conflicts / Unknowns → Validation Experiment → Decision / Action →
Updated Plan.

Benchmark single-agent-with-tools, deterministic workflows, and
specialist multi-agent workflows on success, completeness, factuality,
citations, unsupported claims, recovery, latency, cost, and approval
compliance.

## 10. Non-functional requirements

  -----------------------------------------------------------------------
  Area                                Requirement
  ----------------------------------- -----------------------------------
  Security                            Project data isolated; all access
                                      authorized.

  Privacy                             Minimize collection; define
                                      retention and deletion.

  Reliability                         Persist long workflows and recover
                                      after worker interruption.

  Performance                         Responsive workspace; long AI tasks
                                      asynchronous.

  Scalability                         Modular architecture supports later
                                      scaling.

  Maintainability                     Typed contracts, migrations, tests,
                                      adapters, documentation.

  Explainability                      Recommendations show evidence,
                                      assumptions, limitations.

  Accessibility                       Keyboard access, contrast, labels,
                                      responsive layout.

  Observability                       Track states, errors, latency,
                                      usage, cost.

  Portability                         Provider/storage adapters reduce
                                      lock-in.
  -----------------------------------------------------------------------

## 11. Trust, safety, autonomy

Never invent sources, market figures, customers, revenue, traction,
testimonials, partnerships, or investor interest. Mark estimates and
assumptions; show source dates and jurisdiction; surface conflicts and
missing evidence. Require explicit approval for legal filings, payments,
ad spend, investor outreach/negotiation, external commitments,
destructive actions, and publishing outside pre-approved policy.

Future marketing autopilot must use authorized accounts/scopes, approved
content categories, prohibited-topic rules, frequency limits, duplicate
prevention, previews, audit history, pause/revoke controls, and clear
drafted/scheduled/attempted/confirmed states. MVP starts with drafts and
approval-based publishing where supported.

Legal outputs are informational, prioritize official India-first
sources, and do not imply legal representation or guaranteed
eligibility. Financial projections use deterministic calculations and
explicit assumptions; do not present the product as a regulated
professional adviser.

## 12. UX principles

Use clear, practical language. Make the next action obvious. Prefer
structured reports and editable plans over chat-only output. Show why
recommendations were made. Let users correct assumptions. Keep
dashboards focused on decisions and progress. Use purposeful animation
without harming speed/accessibility. Design empty, loading, error,
partial, and approval states.

## 13. Success metrics

Baselines are established in pilot testing. - **Activation:** project
creation, idea submission, assessment review/completion. - **Value:**
assessment save/edit, business plan/roadmap creation, recommendations
converted to tasks, repeat research use. - **Quality/trust:** citation
correctness/coverage, unsupported-claim rate, usefulness rating,
correction rate, safe recovery. - **Efficiency:** time to first useful
assessment, cost per workflow, median duration, failure/retry rates.

Optimize for useful founder decisions and successful next steps---not
output volume or agent count.

## 14. MVP scope

**Must include:** project creation/context; idea intake and
clarification; market and competitor workflow; evidence-backed
validation report; facts/assumptions/unknowns; cited research Q&A; basic
document upload and retrieval; Lean Canvas or BMC;
roadmap/milestones/risks/tasks; software MVP requirements, feature
prioritization, architecture suggestions, implementation plan; workflow
progress/partial results/failure visibility; approval foundation; local
setup and project access controls.

**Defer:** full social listening; autonomous publishing/marketing
autopilot; legal registration/filings; payments/ad spend/investor
outreach; team matching marketplace; deep financial analytics/accounting
integrations; autonomous coding/deployment; all integrations at once;
complex debate/dynamic agent teams; hosted multi-tenant production
before security/operations readiness.

**Release acceptance:** founder can create project, submit idea, receive
traceable assessment with limitations, inspect assumptions, ask
contextual research questions, generate business model/roadmap, create
tasks, generate software MVP plan, observe/recover workflow failure, and
confirm project isolation and approval controls.

## 15. Risks and dependencies

  -----------------------------------------------------------------------
  Risk                                Mitigation
  ----------------------------------- -----------------------------------
  Incomplete/inaccessible data        Show coverage limits, diversify
                                      sources, allow uploads.

  API terms/rate limits               Adapters, quotas, graceful
                                      fallback, comply with terms.

  Hallucinated claims                 Evidence records, verification,
                                      uncertainty labels, evaluation.

  Agent complexity                    Start with workflows; benchmark
                                      complexity.

  Platform restrictions               Verify scopes and policies before
                                      committing.

  Changing legal/funding data         Official sources, retrieval dates,
                                      revalidation.

  Sensitive startup data              Isolation, access control,
                                      retention/deletion.

  Financial estimate misuse           Deterministic formulas and explicit
                                      assumptions.

  Scope expansion                     Preserve catalogue but enforce MVP
                                      boundary.
  -----------------------------------------------------------------------

## 16. Assumptions and open questions

Working assumptions: React, FastAPI, PostgreSQL, pgvector; custom shared
orchestrator subject to comparison; local-first MVP; individual founders
first; India-first legal/scheme guidance; freemium SaaS as unvalidated
business hypothesis; hybrid founder workspace; first action is idea
entry and validation.

Validate: strongest recurring founder segment; assessment outputs users
trust and act on; reliable/lawful source access; minimum useful report;
repeat-use features; retention/deletion expectations; feasible
integrations; sustainable pricing and usage limits.

## 17. Roadmap

  -----------------------------------------------------------------------
  Phase                               Focus
  ----------------------------------- -----------------------------------
  0                                   Foundation: local app, database,
                                      migrations, auth baseline.

  1                                   Workspace: projects, dashboard,
                                      context, documents.

  2                                   Research: search, ingestion,
                                      citations, hybrid retrieval.

  3                                   Validation: market/competitor
                                      workflows and evidence report.

  4                                   Planning: canvas, roadmap, tasks,
                                      risks.

  5                                   Software MVP: requirements,
                                      prioritization, architecture, build
                                      plan.

  6                                   Expansion: funding, finance, legal
                                      guidance, marketing drafts.

  7                                   Controlled automation: authorized
                                      integrations and approvals.

  8                                   SaaS readiness: hosting,
                                      collaboration, billing, operations.
  -----------------------------------------------------------------------

## 18. Glossary

-   Founder workspace: project environment containing context, research,
    plans, tasks, approvals.
-   Capability module: reusable domain functionality invoked by a
    workflow.
-   Workflow: persisted sequence/graph of tasks delivering an outcome.
-   Evidence source: traceable web page, report, paper, or uploaded
    document.
-   RAG: retrieval-augmented generation.
-   Hybrid retrieval: lexical plus semantic search.
-   Approval gate: pause for an authorized person's decision.
-   Bounded autonomy: automation constrained by explicit user policies
    and permissions.

## 19. Product direction

Build around the four founder outcomes. The strongest differentiation
hypothesis is connecting evidence-backed research to founder decisions,
plans, tasks, and persistent project knowledge while keeping uncertainty
visible and consequential actions under user control.

**Related:** Document 02 --- System Architecture & Technical Design.
