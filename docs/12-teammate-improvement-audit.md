# 12 — Teammate improvement audit (Aarav, Meera, Kabir, Ananya, Sana)

Date: 2027-01-02. Scope: improve built teammates before Rohan/Vikram.

## Online best practices applied
- Evidence-linked claims with openable sources; abstentions/unknowns as first-class output (not filler).
- Provenance on every run: provider/model or deterministic, generated time, profile hash/version, source count.
- Confidence labelled as a model estimate with its basis — never a measured probability.
- Human approval gates before irreversible/external actions (LinkedIn publish, legal filings).
- Golden dataset evaluation rerun on every change; deterministic checks in CI-style pytest.
- Feedback capture on results to learn what founders actually find helpful.
Sources consulted (general guidance): NIST AI Risk Management Framework (govern/map/measure/manage), OWASP LLM Top 10 (excessive agency, prompt/output handling), Google People + AI Guidebook (feedback, calibrated trust), Anthropic/OpenAI agent guidance on tool use, evals and human oversight. Applied as principles; no external code copied.

## Gap table
| Teammate | Gap found | Improved now | Still remaining |
|---|---|---|---|
| Aarav Research | Citations without quality signal; research not saved to Library; chat already routed | Source-quality labels (high/medium/low), openable links, Save research to Library, provenance/confidence basis | Claim-level citation linking in UI (search no longer depends on one key — see below) |
| Meera Validation | Traction not editable, score could not move with evidence | Editable interviews/pilots/paying/waitlist/revenue inputs persisted, sent to backend, verdict/score respond; feedback + provenance | Traction is founder-reported, unverified; no interview transcript analysis yet |
| Kabir Planning | Sprint board read-only seed | Board tasks movable todo/doing/done, persisted on device; chat now calls planning agent; provenance | Board not server-persisted/multi-user; effort estimates uncalibrated |
| Ananya Legal | Checklist ticks session-only; chat used generic RAG | Ticks persisted by step, chat calls legal agent, unknowns always explicit (trademark clearance, unverified facts), provenance | No filing/representation by design; fees must be verified on portals |
| Sana Marketing | No performance learning; chat used generic RAG | Manual post performance (likes/comments/leads), best-topic ranking, chat generates real post variants via marketing agent, approval gate golden-tested, provenance + unknowns | Performance manual until LinkedIn analytics API connected; scheduling publishes on queue check |
| Shared | Inconsistent provenance/confidence; no feedback loop; no golden eval | `agents/quality.py` provenance, metadata fields, feedback API + UI on every teammate + Reports list, golden cases (CampusKart/thin/food/fintech) | Feedback storage ephemeral on Vercel; profile hash is change-detection, not identity/auth |

## Golden evaluation
`backend/tests/golden_cases.json` + `test_golden_agents.py`: representative cases assert legal disclaimer + sector licences (FSSAI/RBI), planning MVP/roadmap/provenance, marketing topics + approval gate, validation unknowns. Rerun full suite on every teammate change.

## Approval & safety rules (unchanged)
Nothing external posts/files without founder approval. Legal output is information only. Keys only in Vercel env, never chat/GitHub.

## Social Intelligence layer (added same pass)
`GET /api/v1/agents/social/status`, `POST /api/v1/agents/social/run`: news/blogs/social/discussions/web via the search provider layer; classify by domain, keyword sentiment, themes/pain points/trending, competitor mentions, source links/dates/types/provider labels, unknowns + honest empty state. UI: Startup Pulse live feed first (demo labelled fallback), SocialFeed panel in Aarav Research + Sana Marketing, trending topics feed Sana auto-topics, save to Library, discuss with teammate. No login-walled scraping, no fabricated posts.

## Search provider layer (Google/other, no Serper needed)
`backend/app/tools/search_providers.py`, wired into Social Intelligence and Aarav research citations. Order: keyed Serper/Tavily/Brave (`BRAVE_SEARCH_API_KEY`)/Google Programmable Search (`GOOGLE_SEARCH_API_KEY`+`GOOGLE_SEARCH_CX`) when configured, always augmented by free Google News RSS (en-IN), Bing RSS + Bing News RSS, DuckDuckGo HTML/Lite (uddg decoded), Reddit public JSON, Hacker News Algolia, Wikipedia/GitHub. Dedupe by URL/title, source-type classification, dates, provider labels, per-provider timeouts, 5-minute cache, relevance gate for noisy RSS, query-broadening retries (unknown brand names return zero news), warnings/unknowns list providers tried/failed. Status endpoints (`/agents/social/status`, `/agents/research/status`) list available providers.
