# Document 06 — UI/UX Design Specification

**Project:** AI Cofounder  
**Document:** 06  
**Version:** 1.0  
**Status:** Proposed design baseline  
**Related documents:** 01 — Product Requirements Document; 02 — System Architecture & Technical Design

---

## 1. Purpose

This document defines the user experience, information architecture, screen structure, interaction patterns, visual system, responsive behavior, accessibility requirements, and interface states for AI Cofounder.

AI Cofounder is a founder workspace, not a single chat screen. The interface must connect startup context, evidence, decisions, plans, tasks, research, and deliverables in one persistent project environment.

This is a design specification, not a claim that the screens have already been implemented or user-tested. Visual choices such as exact colors, fonts, and spacing are proposed defaults and should be validated with users.

## 2. Product experience goals

The experience should help a founder:

1. Understand the current state of a startup project.
2. Submit an idea and provide missing context without a lengthy setup process.
3. Follow an idea-validation workflow and understand what the AI is doing.
4. Inspect sources, facts, assumptions, unknowns, and conflicting evidence.
5. Turn useful findings into a business model, roadmap, milestones, and tasks.
6. Ask contextual research questions using project knowledge.
7. Plan a software MVP through requirements, features, architecture, and implementation tasks.
8. Review and approve consequential actions before they happen.

### 2.1 UX principles

- **Clear next action:** Every major screen should make the next useful step apparent.
- **Structured over chat-only:** Use reports, editable canvases, timelines, tables, and task views; use chat as a contextual interaction layer.
- **Persistent context:** Preserve the selected project and its relevant context when moving between sections.
- **Evidence transparency:** Make citations, dates, source type, and limitations accessible at the point of use.
- **Epistemic clarity:** Visually distinguish sourced facts, founder inputs, assumptions, hypotheses, estimates, recommendations, and unknowns.
- **Founder control:** AI recommendations do not silently become decisions or external actions.
- **Visible system activity:** Long-running workflows show progress, completed steps, blockers, and partial results.
- **Editable outputs:** Founders can correct inputs and assumptions, edit generated artifacts, and rerun affected workflows.
- **Calm information density:** Prioritize important decisions and progress; avoid filling every screen with cards and metrics.
- **Purposeful motion:** Motion should explain hierarchy, transitions, and system state—not decorate every element.

## 3. Primary user groups and UX needs

| User group | Main need | UX implication |
|---|---|---|
| Idea-stage founder | Understand whether the problem and opportunity deserve further validation | Guided idea intake, validation report, evidence and experiment suggestions |
| Early-stage founder | Convert findings into a workable business plan and execution roadmap | Editable canvas, milestones, tasks, risks and priorities |
| Technical founder/student builder | Translate a startup idea into an MVP scope | Requirements, feature prioritization, architecture and implementation plan |
| Research-driven founder | Ask detailed business questions and reuse research | Search, document library, source details, citations and project knowledge |

The initial product is designed primarily for individual founders and small early-stage teams. Team collaboration controls can be introduced progressively without changing the core information architecture.

## 4. Information architecture

### 4.1 Global navigation

Proposed desktop navigation:

- **Workspace switcher** — choose a workspace.
- **Project switcher** — select or create a startup project.
- **Overview** — project dashboard and next actions.
- **Validate idea** — idea intake, validation runs and reports.
- **Research** — research questions, saved research and source library.
- **Business plan** — Lean Canvas/BMC and strategic context.
- **Roadmap** — phases, milestones, dependencies and risks.
- **Tasks** — actionable work and priorities.
- **MVP planner** — requirements, features, architecture and implementation plan.
- **Documents** — uploaded files and generated artifacts.
- **Activity** — workflow events, changes and approvals.
- **Settings** — project context, members, integrations, privacy and preferences.

The contextual AI assistant should be reachable from the main workspace and from relevant pages. It should inherit the active project and current page context, while clearly showing which context is being used.

### 4.2 Navigation model

```mermaid
flowchart TD
    A[Workspace] --> B[Project selector]
    B --> C[Project overview]
    C --> D[Validate idea]
    C --> E[Research]
    C --> F[Business plan]
    C --> G[Roadmap]
    C --> H[Tasks]
    C --> I[MVP planner]
    C --> J[Documents]
    C --> K[Activity and approvals]
    C --> L[Project settings]
    D --> M[Validation report]
    E --> N[Research answer and sources]
    F --> O[Editable canvas]
    I --> P[Requirements and architecture artifacts]
```

### 4.3 Persistent application shell

**Desktop**
- Left navigation rail/sidebar with workspace and project context.
- Main content area for the active page.
- Optional contextual assistant panel on the right.
- Top bar for breadcrumbs, project switcher, search, notifications, and profile.
- Assistant panel can collapse to preserve content width.

**Tablet**
- Collapsible navigation drawer.
- Main content remains primary.
- Assistant opens as a side sheet or overlay.

**Mobile**
- Compact top bar with project selector.
- Bottom navigation for the most-used destinations: Overview, Research, Tasks, Assistant.
- Secondary destinations available from a “More” menu.
- Assistant opens full-screen or as a bottom sheet.
- Wide tables become stacked cards or horizontally scrollable data regions with clear labels.

## 5. Core user journeys

### 5.1 First-time onboarding and project creation

**Goal:** Get the founder to the first meaningful project action quickly.

1. User lands on the welcome screen.
2. User signs up or logs in.
3. User creates a workspace if one does not exist.
4. User creates a startup project.
5. User enters a startup idea in plain language.
6. The system asks only essential clarifying questions.
7. The user confirms the project context.
8. The project overview opens with an idea-validation call to action.

**Design requirements**
- Avoid a long multi-page onboarding form.
- Allow optional information to be skipped.
- Explain why a clarification is needed.
- Preserve entered information if the user leaves the flow.
- Show a clear distinction between saved project information and unconfirmed AI suggestions.

### 5.2 Idea validation

**Goal:** Produce a traceable initial assessment and help the founder choose a next step.

1. Founder submits idea and context.
2. System validates input and asks targeted clarification questions if required.
3. Validation workflow starts.
4. Market/customer research and competitor/alternative analysis proceed.
5. The workflow displays progress and completed steps.
6. Evidence is synthesized and independently checked.
7. The report is saved to the project.
8. Founder reviews findings, assumptions, gaps, risks and suggested experiments.
9. Founder may edit context and rerun, ask follow-up questions, or convert recommendations into tasks.

**Validation report structure**
- Executive summary.
- Problem and target customer.
- Market/customer evidence.
- Competitor and alternative landscape.
- Strengths and supporting evidence.
- Risks and contradictory evidence.
- Assumptions and unknowns.
- Suggested validation experiments.
- Limitations and research coverage.
- Sources and citations.
- Recommended next actions.

Any score is a later-stage feature and must expose its criteria. It must not imply guaranteed startup success.

### 5.3 Research question

1. User opens Research or invokes the contextual assistant.
2. User asks a question.
3. The interface shows the active project and available knowledge scope.
4. Retrieval and research run.
5. Answer appears with citations and source details.
6. User can open sources, save the answer as an artifact, ask a follow-up, or turn a recommendation into a task.

### 5.4 Business planning

1. User opens Business Plan.
2. User selects Lean Canvas or Business Model Canvas.
3. AI suggests draft content using project context and linked evidence.
4. Each section is editable.
5. Unsupported statements are labeled as assumptions or questions.
6. User saves a version.
7. Selected sections can be converted into goals, milestones, risks, or tasks.

### 5.5 Roadmap and task execution

1. User opens Roadmap.
2. Roadmap displays phases, milestones, dependencies and due dates.
3. User edits or accepts proposed milestones.
4. Tasks can be created from milestones or recommendations.
5. Tasks can be prioritized, assigned where team functionality exists, and updated.
6. Progress is reflected in the project overview.

### 5.6 Software MVP planning

The initial software planning experience covers:
- Problem and users.
- Use cases and requirements.
- Feature list and prioritization.
- Technical constraints and stack options.
- Architecture proposal.
- Implementation tasks and dependencies.
- Development milestones.

Do not present autonomous production code deployment as an MVP capability.

### 5.7 Approval-required action

1. AI prepares a proposed external action.
2. User sees a review screen with the exact content/payload, destination, account, and consequences.
3. User approves, rejects, or edits where supported.
4. If edited materially, the updated payload requires a fresh approval.
5. Execution status is shown as prepared, attempted, confirmed, failed, or unknown.
6. The activity log records the decision and result.

A click on “Approve” must not be represented as proof that the external provider completed the action.

## 6. Screen specifications

### 6.1 Welcome and authentication

**Purpose:** Establish product value and let the user enter the workspace.

Elements:
- Product name and concise value proposition.
- Sign up and sign in.
- Minimal supporting explanation of the founder workspace.
- Privacy and terms links when available.
- Clear validation and authentication errors.

Avoid exaggerated claims such as guaranteed startup success or fully autonomous company building.

### 6.2 Project creation

Elements:
- Project/startup name (optional if idea is still unnamed).
- Idea description (primary field).
- Target customer (optional).
- Geography (optional).
- Current stage (optional).
- Constraints such as budget, time, team or technology (optional).
- “Continue” action.
- Save draft behavior.

Use progressive disclosure. Ask for the minimum context required to start; gather additional information when a workflow needs it.

### 6.3 Project overview dashboard

**Purpose:** Show project status, activity, progress and next actions.

Recommended layout:
- Header with project name, stage and project switcher.
- Primary “Continue validation” or “Ask about this project” action based on project state.
- Current project summary.
- Active workflow status and recent results.
- Next recommended actions.
- Roadmap/milestone progress.
- Recent tasks.
- Recent research and artifacts.
- Risks or unresolved questions when important.

Dashboard design rules:
- Avoid arbitrary startup scores or decorative KPI tiles with no data.
- Show “No data yet” rather than inventing progress.
- Separate system-generated recommendations from founder-approved decisions.
- Keep urgent blockers visible without making every item look urgent.

### 6.4 Idea intake and validation workspace

**Idea intake view**
- Large plain-language idea input.
- Optional context fields.
- Clarification questions in a focused step.
- Review of the information that will be used.
- Start validation action.

**Validation progress view**
- Workflow status.
- Step list: input review, market research, competitor research, evidence synthesis, verification, report generation.
- Completed, running, waiting-for-input, failed and skipped states.
- Partial findings available when safe and useful.
- Cancel or retry controls where appropriate.

**Validation report view**
- Report navigation/contents.
- Summary and key findings.
- Organize returned findings into Overview, Customer Needs, Industry & Market, Companies & Products, Papers & Technology, Failure Evidence, News & Articles, Sources, Evidence, Gaps, Social Signals, and Validation sections.
- Show available web research, public social intelligence, and startup validation stages with returned timing metadata; clearly label missing reports.
- Summarize returned citations, classified evidence, company/alternative findings, public signals, and open gaps without implying completeness.
- Discover potential company matches when the founder has not named competitors. Keep these separate from profiled competitors, label them unverified, and link each lead to its source.
- Show Product Hunt launches beside similar companies and existing solutions, including the launch description, available engagement/review metrics, launch link, and product website.
- Evidence panels with source links.
- Search and paginate source results; show title, publisher, source type, retrieval date, confidence indicator, excerpt, and original link when available.
- Present startup shutdown/postmortem search results as evidence leads, with the search query and source links; do not treat snippets as verified causes of failure.
- Present NewsAPI/RSS items separately from web-searched blog/editorial article leads, with publisher, date, linked source, provider status, and a clear no-results state.
- Fact/assumption/unknown labels.
- Risks and experiments.
- Edit context and rerun controls.
- Save/export actions when supported.
- Use only fields present in the report; label missing evidence and provider coverage instead of generating placeholder findings.

### 6.5 Research workspace

Elements:
- Research question input.
- Search scope controls only when useful (project documents, saved research, web research).
- Recent questions and saved reports.
- Answer panel with inline citations.
- Source drawer/panel with title, publisher, date, URL or file reference, and relevant excerpt.
- Save as artifact and create task actions.

Citations should be accessible at the point of use, not hidden only in a bibliography. Source excerpts should be concise and should not imply that a search snippet is equivalent to full-source verification.

### 6.6 Business plan workspace

Elements:
- Canvas selector: Lean Canvas or Business Model Canvas.
- Structured editable sections.
- AI suggestion affordance at section level.
- Evidence/assumption status.
- Version history.
- Save draft and compare versions.
- Convert relevant items into goals or tasks.

Generated content must remain editable and must not overwrite founder changes silently.

### 6.7 Roadmap workspace

Views:
- Timeline/phase view.
- Milestone list.
- Dependency view.
- Risk/assumption panel.
- Filters by status, phase and priority.

Actions:
- Add/edit milestone.
- Add dependency.
- Change due date.
- Convert recommendation into milestone/task.
- Mark blocked or complete.

Do not imply a task is complete merely because an AI generated it.

### 6.8 Tasks workspace

Elements:
- List/board view.
- Status, priority, due date, milestone and assignee fields where available.
- Search and filters.
- Task detail panel.
- Origin indicator: founder-created, AI workflow, or integration.
- Activity/history for changes.

### 6.9 Software MVP planner

Suggested sections:
1. Product brief.
2. User types and use cases.
3. Functional and non-functional requirements.
4. Feature backlog and priority rationale.
5. Stack options and constraints.
6. Architecture diagram and explanation.
7. Implementation plan.
8. Risks and open technical decisions.

Keep generated recommendations distinct from approved technical decisions.

### 6.10 Documents and artifacts

Elements:
- Uploaded documents.
- Generated reports and plans.
- File type, size and processing status.
- Upload date and uploader where relevant.
- Search/filter.
- Preview or open action.
- Version history for artifacts.
- Processing failures and retry options.

Document processing status should be visible: queued, processing, ready, failed, unsupported.

### 6.11 Activity and approvals

Activity timeline can show:
- Project updates.
- Research and workflow events.
- Artifact versions.
- Task changes.
- Approval requests and decisions.
- External action outcomes.

Approval detail must show:
- Action type and destination.
- Exact proposed content or payload preview.
- Connected account.
- Requested permissions/scopes where relevant.
- Consequences and reversibility if known.
- Approve, reject, or edit controls.
- Expiration or cancellation state.

### 6.12 Settings

Sections:
- Project profile/context.
- Workspace members and roles (when collaboration is enabled).
- Integrations and connected accounts.
- Privacy and data controls.
- Notification preferences.
- AI/provider preferences if exposed.
- Autonomy and approval policies.

Credential values must never be displayed in plaintext after connection.

## 7. Contextual AI assistant

The assistant is a shared interaction surface, not the only way to use the product.

### 7.1 Assistant behavior

- Always identify the active project.
- Show when the assistant is using project documents or prior research.
- Accept follow-up questions grounded in the current page.
- Link to relevant artifacts, tasks, and sources.
- Offer structured actions such as “Save as report” or “Create task”.
- Ask for missing information when it materially affects the answer.
- Present limitations and uncertainty.
- Never silently execute consequential external actions.

### 7.2 Assistant layout

Desktop:
- Collapsible right-side panel.
- Message history and composer.
- Context indicator near the composer.
- Source citations and linked artifacts in responses.
- Structured action buttons beneath relevant outputs.

Mobile:
- Full-screen assistant view.
- Active project indicator.
- Composer anchored above the keyboard.
- Sources and action details expandable.

### 7.3 Message types

- User message.
- Assistant explanation.
- Research result with citations.
- Workflow progress update.
- Clarification request.
- Structured report preview.
- Approval request.
- Error or partial-result notice.

Do not style every message as a generic chat bubble. Reports, progress, approvals and evidence should use purpose-built components.

## 8. Visual design system

The exact brand palette and typography require design review. The following is a proposed starting point for a calm, professional founder tool.

### 8.1 Visual direction

- Modern, editorial SaaS workspace.
- Strong typographic hierarchy.
- Neutral surfaces with one restrained accent color.
- High-contrast text and clear borders.
- Consistent spacing and alignment.
- Restrained use of gradients and glass effects.
- Avoid generic “AI” visual tropes such as excessive neon gradients, glowing brains, robot mascots, and decorative data visualizations.

### 8.2 Proposed design tokens

These are initial tokens to be tuned in the design tool and verified for contrast.

| Token | Proposed value | Usage |
|---|---|---|
| `color.canvas` | `#F7F8FA` | Main app background |
| `color.surface` | `#FFFFFF` | Cards and panels |
| `color.surface-muted` | `#F1F3F5` | Secondary surfaces |
| `color.text-primary` | `#17202A` | Main text |
| `color.text-secondary` | `#647184` | Supporting text |
| `color.border` | `#E3E7ED` | Dividers and outlines |
| `color.accent` | `#365FCE` | Primary actions and links |
| `color.success` | `#23845B` | Confirmed success |
| `color.warning` | `#A86A12` | Caution and needs attention |
| `color.danger` | `#B54747` | Errors and destructive actions |
| `radius.control` | `8px` | Inputs and buttons |
| `radius.panel` | `12px` | Cards and panels |
| `radius.dialog` | `16px` | Dialogs and sheets |

Dark mode may be added after the light theme is implemented and tested. Do not simply invert colors; define a separate semantic token set.

### 8.3 Typography

Proposed:
- Primary font: Inter or a comparable highly legible sans-serif.
- Page title: 28–32 px desktop.
- Section heading: 18–22 px.
- Body: 14–16 px.
- Supporting labels: 12–13 px.
- Long-form reports: comfortable line length and line height.

Use semantic text styles rather than one-off sizes.

### 8.4 Spacing and layout

Use a consistent 4 px base spacing scale. Suggested content widths:
- Main dashboard: 1200–1440 px maximum.
- Reading/report column: 720–900 px.
- Assistant panel: 340–420 px.
- Sidebar: 240–280 px expanded.

Keep the main content readable when the assistant panel is open. Avoid horizontal overflow except in intentional data tables.

### 8.5 Component inventory

**Navigation**
- Workspace switcher.
- Project switcher.
- Sidebar navigation item.
- Breadcrumbs.
- Tabs.
- Mobile bottom navigation.

**Inputs**
- Text input.
- Multiline idea input.
- Select/dropdown.
- Date picker.
- Search input.
- File uploader.
- Filter chips.

**Data display**
- Status badge.
- Evidence label.
- Source citation.
- Progress indicator.
- Task row/card.
- Milestone item.
- Artifact card.
- Activity item.
- Empty state.

**AI and workflow**
- Assistant message.
- Clarification card.
- Workflow step list.
- Partial result panel.
- Citation drawer.
- Assumption/fact/unknown label.
- Approval review panel.
- Retry/cancel controls.

**Overlays**
- Modal/dialog.
- Confirmation dialog.
- Side panel/drawer.
- Toast notification.
- Tooltip.

## 9. Status, evidence and trust language

Use consistent labels throughout the application.

### 9.1 Workflow statuses

| Status | Suggested label | Meaning |
|---|---|---|
| `queued` | Queued | Accepted, not started |
| `running` | In progress | Work is executing |
| `waiting_for_input` | Needs your input | Founder information is required |
| `waiting_for_approval` | Awaiting approval | Founder decision is required |
| `partially_completed` | Partially complete | Some useful outputs exist; workflow is incomplete |
| `completed` | Completed | Required checks passed |
| `failed` | Failed | Workflow cannot continue without intervention |
| `cancelled` | Cancelled | User or system stopped the workflow |

### 9.2 Evidence labels

| Type | UI label | Explanation |
|---|---|---|
| Sourced fact | Supported by source | A source is linked; source quality and date remain visible |
| Founder input | You provided | Entered or confirmed by the founder |
| Assumption | Assumption | Used provisionally; needs validation |
| Hypothesis | Hypothesis | A proposition to test |
| Estimate | Estimate | Approximation with method/inputs shown where available |
| Recommendation | Recommendation | AI-generated suggested action, not a decision |
| Unknown | Unknown | Evidence is currently insufficient |
| Conflicting | Conflicting evidence | Sources disagree or cannot be reconciled |
| Outdated | May be outdated | Evidence may no longer be current |

Avoid communicating model-generated confidence as certainty. If a confidence indicator is introduced, its meaning and calibration method must be documented.

### 9.3 External action statuses

- Draft.
- Awaiting approval.
- Approved.
- Attempted.
- Confirmed.
- Failed.
- Unknown outcome.
- Cancelled.

“Approved” means the user authorized the exact proposed action. It does not mean the action has been completed.

## 10. Motion and interaction design

Motion should clarify state and spatial relationships. Use Framer Motion in the React frontend where appropriate.

### 10.1 Recommended motion patterns

| Interaction | Motion guidance |
|---|---|
| Page transition | Subtle opacity and small vertical movement |
| Sidebar collapse | Width transition with content reflow |
| Assistant open/close | Side-panel slide and backdrop fade where needed |
| Dropdown/dialog | Short fade/scale transition |
| Workflow progress | Step state transition and progress animation |
| New task added | Brief insertion highlight |
| Tabs | Underline/indicator transition |
| Loading | Skeletons or restrained progress indication |

### 10.2 Motion constraints

- Prefer short transitions around 150–250 ms for common UI interactions.
- Avoid long entrance animations that delay access to content.
- Do not animate large groups of cards on every page load.
- Avoid parallax or continuous motion in productivity screens.
- Respect `prefers-reduced-motion`.
- Ensure motion never communicates status by color or movement alone.
- Keep interactions responsive under reduced-motion settings.

## 11. Responsive behavior

### Desktop (approximately 1200 px and above)
- Persistent sidebar.
- Main content plus optional assistant panel.
- Multi-column dashboard where content remains readable.
- Full roadmap and table views.

### Tablet (approximately 768–1199 px)
- Collapsible sidebar.
- Assistant as a drawer.
- Reduce dashboard columns.
- Keep report content single-column where appropriate.

### Mobile (below approximately 768 px)
- Compact navigation.
- Single-column content.
- Sticky primary action only when it does not obscure content.
- Tables transform into labeled cards or controlled horizontal scrolling.
- Dialogs become full-screen sheets where needed.
- File upload and report reading must remain usable.
- Do not require hover to reveal essential actions.

Breakpoints are implementation starting points and should be tuned through responsive testing.

## 12. Accessibility requirements

Target WCAG 2.2 AA as the design and implementation goal.

- Full keyboard navigation and visible focus.
- Semantic headings, landmarks, buttons, and form labels.
- Accessible names for icon-only controls.
- Sufficient text and non-text contrast.
- Error messages linked to the relevant fields.
- Status changes announced to assistive technologies where appropriate.
- No status conveyed by color alone.
- Dialog focus management and escape behavior.
- Reduced-motion support.
- Logical reading order on responsive layouts.
- Charts and diagrams accompanied by text summaries or data alternatives.
- Click targets large enough for touch use.
- Captions/transcripts for any future audio/video content.

## 13. Interface states and error handling

Every major page and component must define its states.

| State | Expected behavior |
|---|---|
| Empty | Explain what belongs here and provide one useful next action |
| Loading | Show skeleton or step-level progress; avoid blank screens |
| Success | Confirm the completed action and show the resulting artifact/state |
| Partial | Show completed outputs and identify what remains unavailable |
| Error | Explain what failed, whether data was saved, and what can be retried |
| Offline/network issue | Preserve user input where possible and offer retry |
| Permission denied | Explain access limitation without exposing private data |
| Waiting for input | Ask one clear question or show required fields |
| Waiting for approval | Show exact proposed action and decision controls |
| Stale data | Show last-updated date and offer refresh where supported |
| Unsupported file | Explain supported formats and keep the original upload state clear |

Never erase a user's draft because a request failed. Avoid automatic retries for non-idempotent external actions.

## 14. Notifications and feedback

Use notifications for meaningful events:
- Workflow completed or partially completed.
- Founder input required.
- Approval requested.
- Task due or milestone blocked.
- Document processing failed.
- Integration requires reauthorization.

Notification controls should allow users to mark items read and configure non-critical notifications. Do not generate excessive notifications for every internal agent step.

Use inline feedback for local actions such as saving a section or updating a task. Use confirmation dialogs for destructive actions and consequential approvals.

## 15. Content and microcopy guidelines

- Use plain, direct language.
- Prefer “Review findings” over vague labels such as “Explore insights”.
- Prefer “Needs your input” over technical status codes.
- Explain why a question is being asked.
- State what the system has and has not done.
- Do not claim “verified” unless a defined verification process was completed.
- Do not claim “published”, “sent”, or “submitted” until the external result is confirmed.
- Distinguish AI suggestions from founder-approved decisions.
- Avoid exaggerated claims about business outcomes or AI autonomy.

Examples:

| Avoid | Prefer |
|---|---|
| “Your startup is guaranteed to succeed” | “The evidence suggests these opportunities and risks; further validation is needed.” |
| “AI has completed everything” | “The research and report steps are complete. Two questions remain unresolved.” |
| “Market validated” | “Initial evidence supports parts of the problem hypothesis; customer validation is still needed.” |
| “Published successfully” after request dispatch | “Publishing was attempted; confirmation from the platform is pending.” |

## 16. UX analytics and success measures

Measure whether the experience helps founders make decisions and take useful next steps.

Suggested events:
- `workspace_created`
- `project_created`
- `idea_submitted`
- `clarification_answered`
- `validation_started`
- `validation_completed`
- `validation_partially_completed`
- `validation_report_opened`
- `assumption_edited`
- `research_question_submitted`
- `source_opened`
- `artifact_saved`
- `roadmap_created`
- `task_created_from_recommendation`
- `mvp_plan_created`
- `approval_reviewed`
- `workflow_retried`

Primary experience metrics:
- Time from project creation to first useful assessment.
- Percentage of founders who review and save an assessment.
- Percentage of recommendations converted into founder-approved tasks.
- Repeat use of project research and knowledge.
- Citation correctness and usefulness feedback.
- Assumption correction rate.
- Workflow completion and recovery rate.
- Accessibility and responsive usability defects.

Do not optimize for message count, number of AI steps, or number of generated cards.

## 17. MVP screen implementation priority

| Priority | Screen/component | MVP requirement |
|---|---|---|
| P0 | Authentication and project creation | User can enter and create a project |
| P0 | Project overview | Status, next action, recent activity and progress |
| P0 | Idea intake | Idea and optional context submission |
| P0 | Clarification flow | Ask for essential missing information |
| P0 | Validation progress | Display workflow progress and partial/failure states |
| P0 | Validation report | Show evidence, facts, assumptions, unknowns, risks and experiments |
| P0 | Research Q&A | Contextual questions with citations |
| P0 | Documents | Basic upload and processing status |
| P0 | Business canvas | Editable Lean Canvas or BMC |
| P0 | Roadmap and tasks | Milestones, priorities and task management |
| P0 | MVP planner | Requirements, feature priorities, architecture and implementation plan |
| P0 | Assistant panel | Project-aware assistant with structured outputs |
| P0 | Approval foundation | Show approval-required actions and decision history |
| P1 | Activity timeline | Workflow, document, task and approval events |
| P1 | Document chat | Ask questions over uploaded documents |
| P1 | Team roles | Collaboration access and permissions |
| P1 | KPI dashboard | Founder-entered/connected metrics with clear provenance |
| P2 | Advanced integrations and monitoring | Add only after permissions and provider access are validated |

## 18. Design handoff and implementation guidance

### 18.1 Design files

Recommended Figma pages:
1. Foundations — color, typography, spacing, icons, grid.
2. Components — buttons, inputs, badges, cards, tables, dialogs, navigation.
3. App shell — desktop, tablet and mobile navigation.
4. Core flows — onboarding, project creation, idea validation.
5. Founder workspace — dashboard, assistant and activity.
6. Research and evidence — research answer, sources and document library.
7. Planning — canvas, roadmap and tasks.
8. MVP planner — requirements, features and architecture.
9. Approvals and settings — approval review, integrations and privacy.
10. Prototype — linked end-to-end MVP journey.

### 18.2 Component implementation rules

- Build reusable components from semantic design tokens.
- Keep page-specific business logic out of generic UI components.
- Use shared status and evidence label components so meanings remain consistent.
- Use typed API response models for workflow and artifact states.
- Do not hardcode fake progress or sample metrics in production views.
- Include loading, empty, error, partial and permission states in component acceptance criteria.
- Keep the assistant context explicit and project-scoped.
- Keep external action approval controls separate from ordinary AI suggestions.

### 18.3 Suggested frontend structure

```text
frontend/src/
  app/
    router/
    providers/
  components/
    ui/
    navigation/
    workflow/
    evidence/
    artifacts/
    tasks/
  features/
    auth/
    workspaces/
    projects/
    dashboard/
    idea-validation/
    research/
    business-plan/
    roadmap/
    tasks/
    mvp-planner/
    documents/
    approvals/
    activity/
    settings/
    assistant/
  hooks/
  lib/
    api/
    formatting/
    permissions/
  stores/
  styles/
  types/
```

The architecture document remains authoritative for the overall frontend/backend boundary and API architecture. This folder layout is a UI feature organization proposal.

## 19. Design acceptance criteria

The UI/UX design is ready for implementation when:

- A new founder can create a project and submit an idea without unnecessary setup.
- The dashboard shows project status, activity, progress and a clear next action.
- The founder can follow validation progress and understand waiting, partial, failed and completed states.
- The validation report distinguishes facts, assumptions, unknowns, risks and recommendations.
- Citations and source details are available at the point of use.
- The founder can edit assumptions and rerun relevant work.
- Research Q&A is contextual to the active project.
- Business canvas, roadmap, tasks and MVP plan are structured and editable.
- The assistant is available as a contextual layer without replacing the workspace.
- Approval-required actions show the exact proposed action and resulting execution status.
- Responsive layouts work on desktop, tablet and mobile.
- Keyboard navigation, focus, contrast and reduced-motion behavior are covered.
- Empty, loading, error, partial, stale, and permission states are designed.
- The interface does not invent project progress, evidence, metrics, or completed actions.

---

**End of Document 06 — UI/UX Design Specification**
