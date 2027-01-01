# 04 — Agent Design

## Branding & Identity Agent

**Feature name:** Branding & Identity Agent  
**Agent key:** `branding_identity`  
**Purpose:** Turn founder and project context into initial naming and brand
direction recommendations. Recommendations are drafts for founder review, not
availability checks or legal advice.

The agent implements the six long-term PRD capabilities:

1. `company_names` — name options with a short rationale.
2. `domain_availability` — suggests domains and searches the public web for
   mentions; registrar availability remains `not_checked`.
3. `trademark_search` — searches the public web for name/trademark mentions and
   returns `web_search_only`; this is not official clearance.
4. `logo_ideas` — textual visual concepts (not generated image assets).
5. `brand_identity` — positioning, audience, personality, key messages, and
   visual direction.
6. `tagline` — suggested taglines.

The current implementation uses the configured LLM provider (OpenAI, Gemini,
or Anthropic) for creative synthesis and the existing research web-search
provider for bounded, cited searches. It records unavailable generation as a
warning and evidence gap rather than presenting fabricated output. General web
search is discovery only: it cannot establish domain availability or trademark
clearance.

**API contract:** `POST /api/v1/agents/branding-identity/run`. Inputs include
the startup idea and optional target customer, market, geography, preferred
name style, brand values, and capability subset. The response includes the
requested recommendation groups, explicit verification status, unknowns, and
run metadata.
