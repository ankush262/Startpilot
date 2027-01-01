# 05 — API Specification

## Branding & Identity

### Run the agent

`POST /api/v1/agents/branding-identity/run`

Example request:

```json
{
  "project_id": "proj_123",
  "startup_idea": "A collaborative workspace for early-stage founders",
  "target_customer": "First-time startup founders",
  "target_market": "Startup productivity software",
  "geography": "United States",
  "preferred_name_style": "short, modern, easy to pronounce",
  "brand_values": ["trust", "clarity"],
  "capabilities": ["company_names", "domain_availability", "trademark_search", "logo_ideas", "brand_identity", "tagline"]
}
```

The response contains generated name ideas, domain suggestions marked
`not_checked`, public-web search checks with citations, trademark-search status,
logo concepts, brand identity, taglines, unknowns, and agent run metadata.
Trademark status is `web_search_only` when public search ran; it is not legal
clearance. Ordinary web search cannot verify domain availability.

`GET /api/v1/agents/capabilities` also lists the six Branding & Identity
capabilities under `branding_identity`.

### Provider/API requirements

| Purpose | API required | MVP integration requirement |
|---|---|---|
| Name ideas, positioning, logo concepts, taglines | OpenRouter (configured by `DEFAULT_AI_PROVIDER`), OpenAI, Gemini, or Anthropic | Configure one server-side LLM API key. `OPENROUTER_MODEL` selects the OpenRouter model. The LLM only generates creative suggestions; it cannot establish name availability or trademark clearance. |
| Name/domain/trademark mention discovery | Existing research web-search provider (`Tavily`/`Serper` when configured, otherwise its free public-web fallback) | Reused by the agent now; result snippets and URLs are cited. No new search API key is required when the free fallback is used. Search results are not availability checks or legal clearance. |
| Verified domain availability | Registrar domain-check API (for example, Namecheap Domain Check) | Optional future integration; required only to report registrar-verified availability. |
| Official trademark search | Official trademark search service for each supported jurisdiction | Optional future integration; required for authoritative results. Search-engine mentions are discovery signals only; consult qualified counsel before adoption. |
| Rendered logo image generation | Image-generation provider (optional) | Not required for the initial agent, which returns text concepts only. Add only if users need downloadable logo assets. |

No separate API is required for internal access beyond the agent endpoint above.
Do not store provider credentials in project requests; configure them as
server-side environment secrets when integrations are selected.
