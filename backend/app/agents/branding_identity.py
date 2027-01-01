import asyncio
import json
from typing import Any

from app.agents.base import BaseSpecialistAgent, RunContext
from app.integrations.llm_provider import LLMProvider
from app.schemas.branding_identity import (
    BrandSearchResult,
    BrandWebSearchCheck,
    BrandingCapability,
    BrandingIdentityReport,
    BrandingIdentityRequest,
    BrandIdentity,
    CompanyNameIdea,
    DomainSuggestion,
    LogoConcept,
    TrademarkSearchSummary,
)
from app.schemas.evidence import SourceType
from app.tools.research_tools import ResearchDataProvider


class BrandingIdentityAgent(
    BaseSpecialistAgent[BrandingIdentityRequest, BrandingIdentityReport]
):
    """Generate evidence-conscious naming and identity recommendations."""

    agent_name = "branding_identity"
    max_search_candidates = 3

    def __init__(
        self,
        llm_provider: LLMProvider,
        research_provider: ResearchDataProvider,
    ) -> None:
        self._llm = llm_provider
        self._research = research_provider

    async def run(
        self, request: BrandingIdentityRequest
    ) -> BrandingIdentityReport:
        ctx = RunContext(self.agent_name, jurisdiction=request.geography)
        requested = set(request.capabilities)
        if BrandingCapability.DOMAIN_AVAILABILITY in requested:
            ctx.add_unknown(
                topic="domain_availability",
                question="Suggested domains have not been checked with a registrar.",
                impact="high",
                suggested_experiment="Check each candidate through a domain registrar API before selecting a name.",
            )
        if BrandingCapability.TRADEMARK_SEARCH in requested:
            ctx.add_unknown(
                topic="trademark_clearance",
                question=f"No official trademark search was performed for {request.geography}.",
                impact="high",
                suggested_experiment="Search the relevant official trademark database and consult qualified counsel before adoption.",
            )
        generated = await self._generate(request, ctx)

        if generated is None:
            generated = {}

        search_checks = await self._search_candidates(request, generated, ctx)
        trademark_checks = [
            check
            for check in search_checks
            if check.category == BrandingCapability.TRADEMARK_SEARCH.value
        ]
        return BrandingIdentityReport(
            project_id=request.project_id,
            company_name_ideas=(
                [
                    CompanyNameIdea.model_validate(item)
                    for item in generated.get("company_name_ideas", [])
                ]
                if BrandingCapability.COMPANY_NAMES in requested
                else []
            ),
            domain_suggestions=(
                [
                    DomainSuggestion(domain=item["domain"])
                    for item in generated.get("domain_suggestions", [])
                ]
                if BrandingCapability.DOMAIN_AVAILABILITY in requested
                else []
            ),
            trademark_search=(
                TrademarkSearchSummary(
                    status=(
                        "web_search_only"
                        if any(check.status == "live" for check in trademark_checks)
                        else "not_checked"
                    ),
                    jurisdiction=request.geography,
                    note=(
                        "Public web search provides discovery signals only; it is not "
                        "an official trademark search or legal clearance."
                    ),
                    web_search_check_ids=[check.check_id for check in trademark_checks],
                )
                if BrandingCapability.TRADEMARK_SEARCH in requested
                else None
            ),
            logo_ideas=(
                [
                    LogoConcept.model_validate(item)
                    for item in generated.get("logo_ideas", [])
                ]
                if BrandingCapability.LOGO_IDEAS in requested
                else []
            ),
            brand_identity=(
                BrandIdentity.model_validate(generated["brand_identity"])
                if BrandingCapability.BRAND_IDENTITY in requested
                and "brand_identity" in generated
                else None
            ),
            taglines=(
                generated.get("taglines", [])
                if BrandingCapability.TAGLINE in requested
                else []
            ),
            web_search_checks=search_checks,
            citations=ctx.citations.all(),
            unknowns=ctx.unknowns,
            metadata=ctx.build_metadata(
                [capability.value for capability in request.capabilities]
            ),
        )

    async def _search_candidates(
        self,
        request: BrandingIdentityRequest,
        generated: dict[str, Any],
        ctx: RunContext,
    ) -> list[BrandWebSearchCheck]:
        requested = set(request.capabilities)
        candidates: list[tuple[str, str, str]] = []

        if BrandingCapability.COMPANY_NAMES in requested:
            for item in generated.get("company_name_ideas", [])[
                : self.max_search_candidates
            ]:
                name = item["name"]
                candidates.append(
                    (
                        BrandingCapability.COMPANY_NAMES.value,
                        name,
                        f'"{name}" company startup {request.geography}',
                    )
                )
        if BrandingCapability.DOMAIN_AVAILABILITY in requested:
            for item in generated.get("domain_suggestions", [])[
                : self.max_search_candidates
            ]:
                domain = item["domain"]
                candidates.append(
                    (
                        BrandingCapability.DOMAIN_AVAILABILITY.value,
                        domain,
                        f'"{domain}" domain',
                    )
                )
        if BrandingCapability.TRADEMARK_SEARCH in requested:
            for item in generated.get("company_name_ideas", [])[
                : self.max_search_candidates
            ]:
                name = item["name"]
                candidates.append(
                    (
                        BrandingCapability.TRADEMARK_SEARCH.value,
                        name,
                        f'"{name}" trademark {request.geography}',
                    )
                )

        semaphore = asyncio.Semaphore(3)

        async def run_search(
            check_number: int, category: str, candidate: str, query: str
        ) -> BrandWebSearchCheck:
            async with semaphore:
                result = await self._research.search_web(query, max_results=3)
            ctx.record_provider(result)
            check_id = f"brand_search_{check_number:03d}"
            search_results: list[BrandSearchResult] = []
            for item in result.items[:3]:
                title = str(item.get("title") or "Untitled search result")
                citation_id = ctx.citations.register(
                    title=title,
                    url=item.get("url"),
                    source_type=SourceType.WEB_SEARCH,
                    publisher=item.get("publisher"),
                    jurisdiction=request.geography,
                    snippet=item.get("snippet"),
                    confidence=0.4,
                )
                search_results.append(
                    BrandSearchResult(
                        title=title,
                        url=item.get("url"),
                        snippet=item.get("snippet"),
                        publisher=item.get("publisher"),
                        citation_id=citation_id,
                    )
                )
            return BrandWebSearchCheck(
                check_id=check_id,
                category=category,
                candidate=candidate,
                query=query,
                provider=result.provider_name,
                status=result.status,
                results=search_results,
            )

        checks: list[BrandWebSearchCheck] = []
        tasks = [
            run_search(index, *candidate)
            for index, candidate in enumerate(candidates, start=1)
        ]
        if tasks:
            checks.extend(await asyncio.gather(*tasks))
        return checks

    async def _generate(
        self, request: BrandingIdentityRequest, ctx: RunContext
    ) -> dict[str, Any] | None:
        system_prompt = (
            "You are a startup brand strategist. Generate candidate, clearly "
            "hypothetical brand recommendations from the supplied founder context. "
            "Do not claim names or domains are available, do not claim trademark "
            "clearance, and do not provide legal conclusions. Return valid JSON with "
            "optional keys company_name_ideas (array of {name, rationale}), "
            "domain_suggestions (array of {domain}), logo_ideas (array of "
            "{concept_name, visual_direction, rationale}), brand_identity "
            "({positioning_statement, brand_personality: string[], audience, "
            "key_messages: string[], visual_direction}), and taglines (string[])."
        )
        user_prompt = json.dumps(
            {
                "startup_idea": request.startup_idea,
                "target_customer": request.target_customer,
                "target_market": request.target_market,
                "geography": request.geography,
                "preferred_name_style": request.preferred_name_style,
                "brand_values": request.brand_values,
                "requested_capabilities": [
                    capability.value for capability in request.capabilities
                ],
            }
        )
        result = await self._llm.generate_json(
            system_prompt=system_prompt, user_prompt=user_prompt
        )
        ctx.provider_status[result.provider] = result.status
        if result.warning:
            ctx.warnings.append(result.warning)
        if result.status != "live" or result.content is None:
            ctx.add_unknown(
                topic="brand_generation",
                question="Brand recommendations could not be generated because no live LLM result was available.",
                impact="high",
                suggested_experiment="Configure a supported LLM provider and rerun the Branding & Identity agent.",
            )
            return None

        return result.content
