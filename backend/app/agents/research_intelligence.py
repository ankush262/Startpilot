import asyncio
from datetime import datetime, timedelta, timezone
from typing import Any

from app.agents.base import BaseSpecialistAgent, RunContext
from app.schemas.evidence import (
    ClaimCategory,
    EvidenceGap,
    SourceCitation,
    SourceType,
)
from app.schemas.research_intelligence import (
    BlogArticle,
    CompetitorCandidate,
    CompetitorProfile,
    CustomerPainPoint,
    EmergingTechSignal,
    ExistingSolutionItem,
    GapAnalysisItem,
    IndustryReportSummary,
    MarketSizingEstimate,
    MarketTierEstimate,
    MarketTrend,
    NewsArticle,
    OpportunitySignal,
    ResearchCapability,
    ResearchIntelligenceReport,
    ResearchIntelligenceRequest,
    ResearchPaper,
    StartupFailureEvidence,
    SWOTAnalysis,
    SWOTEntry,
)
from app.tools.base import ProviderFetchResult, parse_iso_datetime
from app.tools.research_tools import ResearchDataProvider


class ResearchIntelligenceAgent(
    BaseSpecialistAgent[ResearchIntelligenceRequest, ResearchIntelligenceReport]
):
    """Specialist agent delivering 14 evidence-backed market & research capabilities."""

    agent_name = "research_market_intelligence"

    def __init__(self, provider: ResearchDataProvider) -> None:
        self._provider = provider

    async def run(
        self, request: ResearchIntelligenceRequest
    ) -> ResearchIntelligenceReport:
        """Execute selected Research & Market Intelligence capabilities."""
        ctx = RunContext(self.agent_name, jurisdiction=request.geography)
        effective_capabilities = request.effective_capabilities()
        requested = set(effective_capabilities)
        max_results = request.effective_max_results_per_source
        research_context = self._build_search_context(request)

        # Phase 1: Fan out independent external research calls concurrently.
        tasks: dict[str, Any] = {}
        startup_failure_query: str | None = None
        blog_search_query: str | None = None
        competitor_discovery_query: str | None = None
        if ResearchCapability.COMPETITOR_ANALYSIS in requested:
            if request.competitors:
                for comp in request.competitors:
                    tasks[f"comp:{comp}"] = self._provider.search_web(
                        f"{comp} company products pricing funding customers roadmap {research_context}",
                        max_results=max_results,
                    )
            else:
                competitor_discovery_query = (
                    f"{research_context} direct competitors comparable companies "
                    "competing products alternatives"
                )
                tasks["competitor_discovery"] = self._provider.search_web(
                    competitor_discovery_query,
                    max_results=max_results,
                )
        if ResearchCapability.EXISTING_SOLUTION_ANALYSIS in requested:
            tasks["existing_solutions"] = self._provider.search_web(
                f"{research_context} existing tools alternatives current workflows status quo",
                max_results=max_results,
            )
        if ResearchCapability.RESEARCH_PAPER_DISCOVERY in requested:
            paper_query = f"{research_context} research studies technical papers"
            tasks["arxiv"] = self._provider.search_arxiv(
                paper_query, max_results=max_results
            )
            tasks["ieee"] = self._provider.search_ieee(
                paper_query, max_results=max_results
            )
            tasks["scholar"] = self._provider.search_google_scholar(
                paper_query, max_results=max_results
            )
        if ResearchCapability.LATEST_NEWS_AGGREGATION in requested:
            tasks["news"] = self._provider.search_news(
                f"{research_context} latest news market developments",
                max_results=max_results,
            )
        if ResearchCapability.MARKET_TRENDS in requested:
            tasks["trends"] = self._provider.search_web(
                f"{research_context} market trends growth adoption buyer behavior",
                max_results=max_results,
            )
        if ResearchCapability.INDUSTRY_REPORTS in requested:
            tasks["reports"] = self._provider.search_web(
                f"{research_context} industry reports market size market share",
                max_results=max_results,
            )
        if ResearchCapability.CUSTOMER_PAIN_POINTS in requested:
            customer = request.target_customer or request.target_market
            tasks["pain_points"] = self._provider.search_web(
                f"{research_context} {customer} customer pain points challenges frustrations reviews",
                max_results=max_results,
            )
        if ResearchCapability.EMERGING_TECHNOLOGY_TRACKING in requested:
            tasks["emerging_tech"] = self._provider.search_web(
                f"{research_context} emerging technologies adoption",
                max_results=max_results,
            )
        if ResearchCapability.STARTUP_FAILURE_RESEARCH in requested:
            startup_failure_query = " ".join(
                [
                    '"startup graveyard" failed startup shutdown postmortem case study',
                    research_context,
                ]
            ).strip()
            tasks["startup_failure_evidence"] = self._provider.search_web(
                startup_failure_query,
                max_results=max_results,
            )
        if ResearchCapability.BLOG_ARTICLE_DISCOVERY in requested:
            blog_search_query = " ".join(
                [
                    f"{research_context} blog articles industry analysis",
                ]
            ).strip()
            tasks["blog_articles"] = self._provider.search_web(
                blog_search_query,
                max_results=max_results,
            )

        results: dict[str, ProviderFetchResult] = {}
        if tasks:
            keys = list(tasks.keys())
            fetched = await asyncio.gather(*tasks.values())
            for key, res in zip(keys, fetched):
                ctx.record_provider(res)
                results[key] = res

        # Phase 2: Build structured capability outputs from verified tool payloads.
        competitor_candidates = (
            self._build_competitor_candidates(
                request,
                results.get("competitor_discovery"),
                ctx,
            )
            if competitor_discovery_query
            else []
        )
        competitors = (
            self._build_competitors(request, results, ctx, competitor_candidates)
            if ResearchCapability.COMPETITOR_ANALYSIS in requested
            else []
        )
        existing_solutions = (
            self._build_existing_solutions(request, results.get("existing_solutions"), ctx)
            if ResearchCapability.EXISTING_SOLUTION_ANALYSIS in requested
            else []
        )
        papers = (
            self._build_research_papers(request, results, ctx)
            if ResearchCapability.RESEARCH_PAPER_DISCOVERY in requested
            else []
        )
        news = (
            self._build_latest_news(request, results.get("news"), ctx)
            if ResearchCapability.LATEST_NEWS_AGGREGATION in requested
            else []
        )
        trends = (
            self._build_market_trends(request, results.get("trends"), ctx)
            if ResearchCapability.MARKET_TRENDS in requested
            else []
        )
        industry_reports = (
            self._build_industry_reports(request, results.get("reports"), ctx)
            if ResearchCapability.INDUSTRY_REPORTS in requested
            else []
        )
        tam_sam_som = (
            self._estimate_tam_sam_som(request, industry_reports, ctx)
            if ResearchCapability.TAM_SAM_SOM in requested
            else None
        )
        pain_points = (
            self._build_pain_points(request, results.get("pain_points"), ctx)
            if ResearchCapability.CUSTOMER_PAIN_POINTS in requested
            else []
        )
        emerging_tech = (
            self._build_emerging_tech(request, results.get("emerging_tech"), papers, ctx)
            if ResearchCapability.EMERGING_TECHNOLOGY_TRACKING in requested
            else []
        )
        startup_failure_evidence = (
            self._build_startup_failure_evidence(
                request,
                results.get("startup_failure_evidence"),
                ctx,
            )
            if ResearchCapability.STARTUP_FAILURE_RESEARCH in requested
            else []
        )
        blog_articles = (
            self._build_blog_articles(
                request,
                results.get("blog_articles"),
                ctx,
            )
            if ResearchCapability.BLOG_ARTICLE_DISCOVERY in requested
            else []
        )
        gap_analysis = (
            self._build_gap_analysis(competitors, existing_solutions, pain_points, ctx)
            if ResearchCapability.GAP_ANALYSIS in requested
            else []
        )
        swot = (
            self._build_swot(request, competitors, trends, pain_points, gap_analysis, ctx)
            if ResearchCapability.SWOT in requested
            else None
        )
        opportunities = (
            self._build_opportunities(request, trends, gap_analysis, pain_points, emerging_tech, ctx)
            if ResearchCapability.OPPORTUNITY_DETECTION in requested
            else []
        )

        self._detect_stale_citations(ctx)

        citations = ctx.citations.all()
        confidence = self._confidence(citations, ctx.unknowns)
        executive_summary = self._executive_summary(
            request=request,
            capability_count=len(effective_capabilities),
            citation_count=len(citations),
            unknown_count=len(ctx.unknowns),
            confidence=confidence,
            competitor_candidates=competitor_candidates,
            competitors=competitors,
            trends=trends,
            pain_points=pain_points,
            opportunities=opportunities,
            tam_sam_som=tam_sam_som,
        )
        next_research_actions = self._next_research_actions(
            ctx=ctx,
            citation_count=len(citations),
            opportunities=opportunities,
        )

        return ResearchIntelligenceReport(
            project_id=request.project_id,
            startup_idea=request.startup_idea,
            target_market=request.target_market,
            geography=request.geography,
            focus=request.focus,
            depth=request.depth,
            executive_summary=executive_summary,
            confidence=confidence,
            next_research_actions=next_research_actions,
            competitor_candidates=competitor_candidates,
            competitor_discovery_query=competitor_discovery_query,
            competitor_analysis=competitors,
            existing_solutions=existing_solutions,
            research_papers=papers,
            latest_news=news,
            blog_articles=blog_articles,
            blog_search_query=blog_search_query,
            startup_failure_evidence=startup_failure_evidence,
            startup_failure_query=startup_failure_query,
            market_trends=trends,
            tam_sam_som=tam_sam_som,
            industry_reports=industry_reports,
            swot=swot,
            gap_analysis=gap_analysis,
            customer_pain_points=pain_points,
            emerging_technologies=emerging_tech,
            opportunities=opportunities,
            citations=citations,
            evidence_items=ctx.evidence,
            conflicts=ctx.conflicts,
            unknowns=ctx.unknowns,
            metadata=ctx.build_metadata([c.value for c in effective_capabilities]),
        )

    @staticmethod
    def _build_search_context(request: ResearchIntelligenceRequest) -> str:
        parts = [
            request.startup_idea[:500],
            (request.problem or "")[:300],
            (request.solution or "")[:300],
            (request.sector or "")[:120],
            request.target_market[:200],
            (request.target_customer or "")[:160],
            request.geography,
            (request.stage or "")[:80],
            (request.revenue_model or "")[:120],
            *request.keywords[:4],
        ]
        return " ".join(dict.fromkeys(part.strip() for part in parts if part.strip()))

    @staticmethod
    def _confidence(
        citations: list[SourceCitation], unknowns: list[EvidenceGap]
    ) -> float:
        """Confidence from evidence coverage only: citations vs. unknowns.

        ``citations / (citations + 2)`` rewards breadth of retrieved sources
        with diminishing returns; each unknown then discounts it by impact
        (high=1.0, medium=0.6, low=0.3). No citations means no verified
        evidence, so confidence is 0.0 however the run was configured.
        """
        if not citations:
            return 0.0
        weights = {"high": 1.0, "medium": 0.6, "low": 0.3}
        weighted_unknowns = sum(
            weights.get((gap.impact or "medium").lower(), 0.6) for gap in unknowns
        )
        citation_score = len(citations) / (len(citations) + 2)
        unknown_penalty = 1.0 / (1.0 + 0.25 * weighted_unknowns)
        return round(max(0.0, min(1.0, citation_score * unknown_penalty)), 3)

    @staticmethod
    def _executive_summary(
        *,
        request: ResearchIntelligenceRequest,
        capability_count: int,
        citation_count: int,
        unknown_count: int,
        confidence: float,
        competitor_candidates: list[CompetitorCandidate],
        competitors: list[CompetitorProfile],
        trends: list[MarketTrend],
        pain_points: list[CustomerPainPoint],
        opportunities: list[OpportunitySignal],
        tam_sam_som: MarketSizingEstimate | None,
    ) -> str:
        """Deterministic digest of the structured findings; adds no new facts."""
        parts = [
            f"Aarav ran {request.focus.value}-focus, {request.depth.value}-depth "
            f"research for '{request.startup_idea[:120]}' in "
            f"{request.target_market} ({request.geography}): "
            f"{capability_count} capabilit"
            f"{'y' if capability_count == 1 else 'ies'}, "
            f"{citation_count} citation(s), {unknown_count} unknown(s), "
            f"confidence {confidence:.2f}."
        ]
        findings = []
        if competitors:
            findings.append(f"{len(competitors)} competitor profile(s)")
        if competitor_candidates:
            findings.append(
                f"{len(competitor_candidates)} unverified competitor candidate(s)"
            )
        if trends:
            findings.append(f"{len(trends)} market trend(s)")
        if pain_points:
            findings.append(f"{len(pain_points)} customer pain point(s)")
        if opportunities:
            findings.append(f"{len(opportunities)} opportunity signal(s)")
        if findings:
            parts.append("Found " + ", ".join(findings) + ".")
        if opportunities:
            parts.append(f"Top opportunity: {opportunities[0].title[:160]}.")
        if trends:
            parts.append(f"Top trend: {trends[0].trend[:160]}.")
        if pain_points:
            parts.append(
                f"Top pain point ({pain_points[0].segment}): "
                f"{pain_points[0].pain_point[:160]}"
            )
        if tam_sam_som is not None:
            if tam_sam_som.tam.value_usd is not None:
                parts.append(
                    "Market size is an estimate from supplied assumptions "
                    f"(TAM ${tam_sam_som.tam.value_usd:,.0f}), not a verified figure."
                )
            else:
                parts.append(
                    "Market size is unknown: TAM/SAM/SOM was not calculated "
                    "because customer-count/ACV inputs are missing."
                )
        if citation_count == 0:
            parts.append(
                "No sources were retrieved, so nothing here is verified yet; "
                "treat every gap below as an unknown, not a finding."
            )
        elif unknown_count:
            parts.append(
                f"{unknown_count} unknown(s) remain open and are listed with "
                "suggested experiments rather than filled in."
            )
        return " ".join(parts)

    @staticmethod
    def _next_research_actions(
        *,
        ctx: RunContext,
        citation_count: int,
        opportunities: list[OpportunitySignal],
    ) -> list[str]:
        """Next steps from the run's own unknowns and top opportunity."""
        actions: list[str] = []

        def add(action: str | None) -> None:
            if action and action not in actions and len(actions) < 5:
                actions.append(action)

        if citation_count == 0:
            add(
                "Enable a search provider (or rely on the free fallbacks) and "
                "re-run, or upload source documents, so findings can be cited."
            )
        impact_order = {"high": 0, "medium": 1, "low": 2}
        for gap in sorted(
            ctx.unknowns,
            key=lambda g: impact_order.get((g.impact or "medium").lower(), 1),
        ):
            add(
                gap.suggested_experiment
                or f"Resolve unknown ({gap.topic}): {gap.question[:200]}"
            )
        if opportunities:
            add(
                f"Validate the top opportunity ({opportunities[0].title[:120]}): "
                f"{opportunities[0].recommended_experiment}"
            )
        if not actions:
            add(
                "Review the citations, then validate the strongest finding "
                "with target customers before acting on it."
            )
        return actions

    def _build_startup_failure_evidence(
        self,
        request: ResearchIntelligenceRequest,
        res: ProviderFetchResult | None,
        ctx: RunContext,
    ) -> list[StartupFailureEvidence]:
        findings: list[StartupFailureEvidence] = []
        items = res.items if res else []
        for item in items:
            title = (item.get("title") or "").strip()
            summary = (item.get("snippet") or "").strip()
            url = item.get("url")
            if not title and not summary and not url:
                continue

            citation_id = ctx.citations.register(
                title=title or "Startup failure search result",
                url=url,
                source_type=SourceType.WEB_SEARCH,
                publisher=item.get("publisher"),
                published_at=parse_iso_datetime(item.get("published_at")),
                snippet=summary,
                confidence=0.55,
            )
            findings.append(
                StartupFailureEvidence(
                    title=title or "Untitled search result",
                    publisher=item.get("publisher"),
                    published_at=parse_iso_datetime(item.get("published_at")),
                    summary=summary or "Search result excerpt unavailable.",
                    url=url,
                    citation_id=citation_id,
                )
            )

        if not findings:
            ctx.add_unknown(
                topic="startup_failure_research",
                question=f"No startup failure or postmortem search results were returned for {request.target_market}.",
                impact="medium",
                suggested_experiment="Check web-search provider coverage or search for shutdown postmortems in the target market.",
            )
            return findings

        ctx.add_evidence(
            statement=f"Web search returned {len(findings)} potential startup failure or postmortem source(s) for {request.target_market}.",
            category=ClaimCategory.HYPOTHESIS,
            confidence=0.55,
            citation_ids=[finding.citation_id for finding in findings],
            notes="Search-result excerpts are discovery leads; verify each original page and failure context before drawing conclusions.",
        )
        return findings

    def _build_blog_articles(
        self,
        request: ResearchIntelligenceRequest,
        res: ProviderFetchResult | None,
        ctx: RunContext,
    ) -> list[BlogArticle]:
        findings: list[BlogArticle] = []
        items = res.items if res else []
        for item in items:
            title = (item.get("title") or "").strip()
            summary = (item.get("snippet") or "").strip()
            url = item.get("url")
            if not title and not summary and not url:
                continue

            citation_id = ctx.citations.register(
                title=title or "Blog article search result",
                url=url,
                source_type=SourceType.WEB_SEARCH,
                publisher=item.get("publisher"),
                published_at=parse_iso_datetime(item.get("published_at")),
                snippet=summary,
                confidence=0.6,
            )
            findings.append(
                BlogArticle(
                    title=title or "Untitled article",
                    publisher=item.get("publisher"),
                    published_at=parse_iso_datetime(item.get("published_at")),
                    summary=summary or "Search result excerpt unavailable.",
                    url=url,
                    citation_id=citation_id,
                )
            )

        if not findings:
            ctx.add_unknown(
                topic="blog_article_discovery",
                question=f"No blog or editorial article results were returned for {request.target_market}.",
                impact="medium",
                suggested_experiment="Check web-search provider coverage or broaden the target-market keywords.",
            )
            return findings

        ctx.add_evidence(
            statement=f"Web search returned {len(findings)} blog or editorial article lead(s) for {request.target_market}.",
            category=ClaimCategory.HYPOTHESIS,
            confidence=0.6,
            citation_ids=[finding.citation_id for finding in findings],
            notes="Search-result excerpts are discovery leads; review the original pages before relying on their claims.",
        )
        return findings

    def _build_competitors(
        self,
        request: ResearchIntelligenceRequest,
        results: dict[str, ProviderFetchResult],
        ctx: RunContext,
        candidates: list[CompetitorCandidate],
    ) -> list[CompetitorProfile]:
        if not request.competitors:
            ctx.add_unknown(
                topic="competitor_analysis",
                question=(
                    "Potential company matches were discovered but are not confirmed as direct or "
                    "indirect competitors."
                    if candidates
                    else "Which named direct or indirect competitors should be benchmarked?"
                ),
                impact="medium" if candidates else "high",
                suggested_experiment=(
                    "Confirm which search leads serve the same customer and problem, then benchmark their products."
                    if candidates
                    else "Review the competitor-discovery results and confirm 3-5 alternatives buyers currently use."
                ),
            )
            return []

        profiles: list[CompetitorProfile] = []
        for comp in request.competitors:
            res = results.get(f"comp:{comp}")
            items = res.items if res else []
            if not items:
                ctx.add_unknown(
                    topic=f"competitor:{comp}",
                    question=f"No live web sources retrieved for {comp} (status={res.status if res else 'missing'}).",
                    impact="high",
                    suggested_experiment=f"Configure web search provider or upload {comp} product docs to project KB.",
                )
                profiles.append(
                    CompetitorProfile(
                        name=comp,
                        evidence_gaps=[
                            "History, products, funding, customers, and future plans unverified without live search results."
                        ],
                    )
                )
                continue

            cids: list[str] = []
            snippets: list[str] = []
            website: str | None = None
            for item in items:
                url = item.get("url")
                if not website and url:
                    website = url
                cid = ctx.citations.register(
                    title=item.get("title") or comp,
                    url=url,
                    source_type=SourceType.COMPETITOR_SITE,
                    publisher=item.get("publisher"),
                    published_at=parse_iso_datetime(item.get("published_at")),
                    snippet=item.get("snippet"),
                    confidence=0.75,
                )
                cids.append(cid)
                if item.get("snippet"):
                    snippets.append(item["snippet"])

            combined = " ".join(snippets)
            history = self._extract_facet(snippets, ("founded", "history", "started", "launched"))
            funding = self._extract_facet(snippets, ("funding", "raised", "series", "valuation", "investor"))
            customers = self._extract_facet(snippets, ("customer", "enterprise", "smb", "team", "user"))
            future = self._extract_facet(snippets, ("roadmap", "upcoming", "plan", "expanding", "future"))
            products = self._extract_products(items)

            gaps: list[str] = []
            for label, val in (
                ("history", history),
                ("funding", funding),
                ("customers", customers),
                ("future_plans", future),
            ):
                if not val:
                    gaps.append(f"{label} not verified in retrieved sources")

            ctx.add_evidence(
                statement=f"Retrieved {len(items)} source(s) for competitor {comp}.",
                category=ClaimCategory.FACT,
                confidence=0.75,
                citation_ids=cids,
            )
            if gaps:
                ctx.add_unknown(
                    topic=f"competitor:{comp}",
                    question=f"Missing verified details for {comp}: {', '.join(gaps)}.",
                    impact="medium",
                )

            profiles.append(
                CompetitorProfile(
                    name=comp,
                    website=website,
                    history=history or (combined[:220] if combined else None),
                    products=products,
                    funding_summary=funding,
                    target_customers=customers,
                    future_plans=future,
                    strengths=[f"Observed web presence across {len(items)} retrieved source(s)."],
                    weaknesses=gaps,
                    citation_ids=cids,
                    evidence_gaps=gaps,
                )
            )
        return profiles

    def _build_existing_solutions(
        self,
        request: ResearchIntelligenceRequest,
        res: ProviderFetchResult | None,
        ctx: RunContext,
    ) -> list[ExistingSolutionItem]:
        items = res.items if res else []
        if not items:
            ctx.add_unknown(
                topic="existing_solution_analysis",
                question=f"How do {request.target_customer or request.target_market} customers solve this problem today?",
                impact="high",
                suggested_experiment="Conduct 5 discovery interviews focused on current spreadsheets, agencies, or point tools.",
            )
            return []

        solutions: list[ExistingSolutionItem] = []
        for item in items:
            cid = ctx.citations.register(
                title=item.get("title") or "Existing solution",
                url=item.get("url"),
                source_type=SourceType.COMPETITOR_SITE,
                publisher=item.get("publisher"),
                snippet=item.get("snippet"),
            )
            solutions.append(
                ExistingSolutionItem(
                    name=item.get("title") or "Alternative",
                    category=request.target_market,
                    how_users_solve_today=item.get("snippet") or "Observed alternative offering.",
                    limitations=["Requires validation of workflow fit and total cost of ownership."],
                    switching_cost="medium",
                    citation_ids=[cid],
                )
            )
        return solutions

    def _build_research_papers(
        self,
        request: ResearchIntelligenceRequest,
        results: dict[str, ProviderFetchResult],
        ctx: RunContext,
    ) -> list[ResearchPaper]:
        papers: list[ResearchPaper] = []
        for key in ("arxiv", "ieee", "scholar"):
            res = results.get(key)
            if not res:
                continue
            for item in res.items:
                abstract = item.get("abstract") or ""
                title = item.get("title") or "Untitled paper"
                cid = ctx.citations.register(
                    title=title,
                    url=item.get("url"),
                    source_type=SourceType.RESEARCH_PAPER,
                    publisher=item.get("source"),
                    author=", ".join(item.get("authors", [])[:3]) or None,
                    published_at=parse_iso_datetime(
                        str(item.get("published_at")) if item.get("published_at") else None
                    ),
                    snippet=abstract,
                    confidence=0.85,
                )
                papers.append(
                    ResearchPaper(
                        title=title,
                        authors=item.get("authors", []),
                        source=item.get("source") or key,
                        published_at=parse_iso_datetime(
                            str(item.get("published_at")) if item.get("published_at") else None
                        ),
                        abstract_summary=abstract[:400] or "Abstract unavailable.",
                        relevance_to_idea=(
                            f"Matches domain keywords for '{request.startup_idea[:80]}'."
                        ),
                        url=item.get("url"),
                        citation_id=cid,
                    )
                )
        if not papers:
            ctx.add_unknown(
                topic="research_paper_discovery",
                question="No academic papers retrieved across arXiv, IEEE, or Google Scholar.",
                impact="medium",
                suggested_experiment="Broaden technical keywords or configure IEEE_API_KEY / SERPAPI_KEY.",
            )
        else:
            ctx.add_evidence(
                statement=f"Discovered {len(papers)} research paper(s) across configured academic sources.",
                category=ClaimCategory.FACT,
                confidence=0.85,
                citation_ids=[p.citation_id for p in papers[:5]],
            )
        return papers

    def _build_latest_news(
        self,
        request: ResearchIntelligenceRequest,
        res: ProviderFetchResult | None,
        ctx: RunContext,
    ) -> list[NewsArticle]:
        items = res.items if res else []
        if not items:
            ctx.add_unknown(
                topic="latest_news_aggregation",
                question=f"No recent news articles retrieved for {request.target_market}.",
                impact="low",
                suggested_experiment="Set NEWS_API_KEY to aggregate real-time market news.",
            )
            return []

        articles: list[NewsArticle] = []
        for item in items:
            title = item.get("title") or "Untitled news article"
            content = item.get("content") or title
            cid = ctx.citations.register(
                title=title,
                url=item.get("url"),
                source_type=SourceType.NEWS,
                publisher=item.get("publisher"),
                published_at=parse_iso_datetime(item.get("published_at")),
                snippet=content,
                confidence=0.75,
            )
            articles.append(
                NewsArticle(
                    title=title,
                    publisher=item.get("publisher"),
                    published_at=parse_iso_datetime(item.get("published_at")),
                    source_content=content,
                    interpretation=(
                        f"Signals active media coverage in {request.target_market}; verify commercial impact before treating as demand proof."
                    ),
                    url=item.get("url"),
                    citation_id=cid,
                )
            )
        return articles

    def _build_market_trends(
        self,
        request: ResearchIntelligenceRequest,
        res: ProviderFetchResult | None,
        ctx: RunContext,
    ) -> list[MarketTrend]:
        items = res.items if res else []
        if not items:
            ctx.add_unknown(
                topic="market_trends",
                question=f"What macro and buyer behavior shifts are accelerating in {request.target_market}?",
                impact="medium",
            )
            return []

        trends: list[MarketTrend] = []
        for item in items:
            cid = ctx.citations.register(
                title=item.get("title") or "Market trend signal",
                url=item.get("url"),
                source_type=SourceType.INDUSTRY_REPORT,
                publisher=item.get("publisher"),
                published_at=parse_iso_datetime(item.get("published_at")),
                snippet=item.get("snippet"),
            )
            trends.append(
                MarketTrend(
                    trend=item.get("title") or "Observed market trend",
                    direction="emerging",
                    drivers=[item.get("snippet") or "Evidence snippet from retrieved report."],
                    confidence=0.65,
                    citation_ids=[cid],
                )
            )
        return trends

    def _build_industry_reports(
        self,
        request: ResearchIntelligenceRequest,
        res: ProviderFetchResult | None,
        ctx: RunContext,
    ) -> list[IndustryReportSummary]:
        items = res.items if res else []
        if not items:
            ctx.add_unknown(
                topic="industry_reports",
                question=f"No third-party industry reports retrieved for {request.target_market}.",
                impact="medium",
            )
            return []

        reports: list[IndustryReportSummary] = []
        for item in items:
            cid = ctx.citations.register(
                title=item.get("title") or "Industry report",
                url=item.get("url"),
                source_type=SourceType.INDUSTRY_REPORT,
                publisher=item.get("publisher"),
                published_at=parse_iso_datetime(item.get("published_at")),
                snippet=item.get("snippet"),
            )
            reports.append(
                IndustryReportSummary(
                    title=item.get("title") or "Industry report",
                    publisher=item.get("publisher"),
                    published_at=parse_iso_datetime(item.get("published_at")),
                    key_takeaways=[item.get("snippet") or "Summary unavailable."],
                    url=item.get("url"),
                    citation_id=cid,
                )
            )
        return reports

    def _build_competitor_candidates(
        self,
        request: ResearchIntelligenceRequest,
        res: ProviderFetchResult | None,
        ctx: RunContext,
    ) -> list[CompetitorCandidate]:
        candidates: list[CompetitorCandidate] = []
        seen_urls: set[str] = set()
        for item in (res.items if res else [])[
            : request.effective_max_results_per_source
        ]:
            title = (item.get("title") or "").strip()
            url = item.get("url")
            if not title and not url:
                continue
            if url and url in seen_urls:
                continue
            if url:
                seen_urls.add(url)

            summary = (item.get("snippet") or "").strip()
            citation_id = ctx.citations.register(
                title=title or "Potential competitor search result",
                url=url,
                source_type=SourceType.WEB_SEARCH,
                publisher=item.get("publisher"),
                published_at=parse_iso_datetime(item.get("published_at")),
                snippet=summary,
                confidence=0.55,
            )
            candidates.append(
                CompetitorCandidate(
                    name=title or "Untitled company match",
                    publisher=item.get("publisher"),
                    summary=summary or "Search result excerpt unavailable.",
                    url=url,
                    citation_id=citation_id,
                )
            )

        if candidates:
            ctx.add_evidence(
                statement=(
                    f"Discovered {len(candidates)} potential company match(es) for "
                    f"{request.target_market}."
                ),
                category=ClaimCategory.HYPOTHESIS,
                confidence=0.55,
                citation_ids=[candidate.citation_id for candidate in candidates],
                notes="These are unverified search leads, not confirmed direct competitors.",
            )
        return candidates

    def _estimate_tam_sam_som(
        self,
        request: ResearchIntelligenceRequest,
        reports: list[IndustryReportSummary],
        ctx: RunContext,
    ) -> MarketSizingEstimate:
        """Compute deterministic TAM/SAM/SOM without inventing market figures."""
        inputs = request.tam_inputs
        report_cids = [r.citation_id for r in reports]

        if inputs and inputs.total_target_customers and inputs.annual_acv_usd:
            tam_val = float(inputs.total_target_customers) * float(inputs.annual_acv_usd)
            sam_val = tam_val * float(inputs.serviceable_share)
            som_val = sam_val * float(inputs.obtainable_share)

            ctx.add_evidence(
                statement=(
                    f"Bottom-up TAM estimated at ${tam_val:,.0f}, SAM at ${sam_val:,.0f}, "
                    f"and SOM at ${som_val:,.0f} from user-supplied unit assumptions."
                ),
                category=ClaimCategory.ASSUMPTION,
                confidence=0.6,
                citation_ids=report_cids,
                notes="Requires customer count and willingness-to-pay validation.",
            )
            return MarketSizingEstimate(
                tam=MarketTierEstimate(
                    value_usd=round(tam_val, 2),
                    methodology="bottom_up",
                    formula="total_target_customers * annual_acv_usd",
                    assumptions=[
                        f"total_target_customers = {inputs.total_target_customers:,}",
                        f"annual_acv_usd = ${inputs.annual_acv_usd:,.2f}",
                    ],
                    citation_ids=report_cids,
                ),
                sam=MarketTierEstimate(
                    value_usd=round(sam_val, 2),
                    methodology="bottom_up",
                    formula="tam_usd * serviceable_share",
                    assumptions=[f"serviceable_share = {inputs.serviceable_share:.2%}"],
                    citation_ids=report_cids,
                ),
                som=MarketTierEstimate(
                    value_usd=round(som_val, 2),
                    methodology="bottom_up",
                    formula="sam_usd * obtainable_share",
                    assumptions=[f"obtainable_share = {inputs.obtainable_share:.2%}"],
                    citation_ids=report_cids,
                ),
                methodology_notes="Deterministic bottom-up estimate using explicit founder inputs.",
            )

        if inputs and inputs.top_down_tam_usd:
            tam_val = float(inputs.top_down_tam_usd)
            sam_val = tam_val * float(inputs.serviceable_share)
            som_val = sam_val * float(inputs.obtainable_share)
            ctx.add_evidence(
                statement=f"Top-down TAM=${tam_val:,.0f}, SAM=${sam_val:,.0f}, SOM=${som_val:,.0f}.",
                category=ClaimCategory.ASSUMPTION,
                confidence=0.5,
                citation_ids=report_cids,
            )
            return MarketSizingEstimate(
                tam=MarketTierEstimate(
                    value_usd=round(tam_val, 2),
                    methodology="top_down",
                    formula="top_down_tam_usd",
                    assumptions=[f"top_down_tam_usd = ${tam_val:,.2f}"],
                    citation_ids=report_cids,
                ),
                sam=MarketTierEstimate(
                    value_usd=round(sam_val, 2),
                    methodology="top_down",
                    formula="tam_usd * serviceable_share",
                    assumptions=[f"serviceable_share = {inputs.serviceable_share:.2%}"],
                    citation_ids=report_cids,
                ),
                som=MarketTierEstimate(
                    value_usd=round(som_val, 2),
                    methodology="top_down",
                    formula="sam_usd * obtainable_share",
                    assumptions=[f"obtainable_share = {inputs.obtainable_share:.2%}"],
                    citation_ids=report_cids,
                ),
                methodology_notes="Top-down estimate; pair with bottom-up customer count & ACV validation.",
            )

        ctx.add_unknown(
            topic="tam_sam_som",
            question=(
                "Missing total_target_customers + annual_acv_usd (or verified top_down_tam_usd) "
                "to calculate TAM/SAM/SOM without inventing market numbers."
            ),
            impact="high",
            suggested_experiment="Estimate reachable ICP count in target geography and test willingness-to-pay pricing.",
        )
        return MarketSizingEstimate(
            tam=MarketTierEstimate(
                value_usd=None,
                methodology="insufficient_inputs",
                formula="total_target_customers * annual_acv_usd",
                assumptions=["Uncalculated: awaiting verified customer count and ACV."],
                citation_ids=report_cids,
            ),
            sam=MarketTierEstimate(
                value_usd=None,
                methodology="insufficient_inputs",
                formula="tam_usd * serviceable_share",
                assumptions=["Uncalculated: depends on TAM and ICP segment filter."],
                citation_ids=report_cids,
            ),
            som=MarketTierEstimate(
                value_usd=None,
                methodology="insufficient_inputs",
                formula="sam_usd * obtainable_share",
                assumptions=["Uncalculated: depends on SAM and GTM capture capacity."],
                citation_ids=report_cids,
            ),
            methodology_notes=(
                "No market sizing figures invented. Supply tam_inputs or cited industry report data."
            ),
        )

    def _build_pain_points(
        self,
        request: ResearchIntelligenceRequest,
        res: ProviderFetchResult | None,
        ctx: RunContext,
    ) -> list[CustomerPainPoint]:
        items = res.items if res else []
        if not items:
            ctx.add_unknown(
                topic="customer_pain_points",
                question=f"What top workflow pain points affect {request.target_customer or request.target_market}?",
                impact="high",
                suggested_experiment="Run 10 structured customer problem interviews.",
            )
            return []

        pain_points: list[CustomerPainPoint] = []
        segment = request.target_customer or request.target_market
        for item in items:
            cid = ctx.citations.register(
                title=item.get("title") or "Customer pain point source",
                url=item.get("url"),
                source_type=SourceType.COMMUNITY_THREAD,
                publisher=item.get("publisher"),
                snippet=item.get("snippet"),
            )
            pain_points.append(
                CustomerPainPoint(
                    segment=segment,
                    pain_point=item.get("snippet") or item.get("title") or "Pain point signal",
                    frequency_signal="observed_in_search",
                    severity="medium",
                    citation_ids=[cid],
                )
            )
        return pain_points

    def _build_emerging_tech(
        self,
        request: ResearchIntelligenceRequest,
        res: ProviderFetchResult | None,
        papers: list[ResearchPaper],
        ctx: RunContext,
    ) -> list[EmergingTechSignal]:
        signals: list[EmergingTechSignal] = []
        items = res.items if res else []
        for item in items:
            cid = ctx.citations.register(
                title=item.get("title") or "Emerging technology signal",
                url=item.get("url"),
                source_type=SourceType.NEWS,
                publisher=item.get("publisher"),
                snippet=item.get("snippet"),
            )
            signals.append(
                EmergingTechSignal(
                    technology=item.get("title") or "Emerging capability",
                    maturity_level="early_adoption",
                    adoption_signal=item.get("snippet") or "Observed in industry coverage.",
                    startup_implication=f"Assess build-vs-buy leverage for {request.startup_idea[:80]}.",
                    citation_ids=[cid],
                )
            )
        for paper in papers[:3]:
            signals.append(
                EmergingTechSignal(
                    technology=paper.title,
                    maturity_level="experimental",
                    adoption_signal=f"Published on {paper.source}",
                    startup_implication="Potential R&D differentiator if reproducible in production.",
                    citation_ids=[paper.citation_id],
                )
            )
        if not signals:
            ctx.add_unknown(
                topic="emerging_technology_tracking",
                question=f"Which emerging technologies could alter unit economics in {request.target_market}?",
                impact="low",
            )
        return signals

    def _build_gap_analysis(
        self,
        competitors: list[CompetitorProfile],
        solutions: list[ExistingSolutionItem],
        pain_points: list[CustomerPainPoint],
        ctx: RunContext,
    ) -> list[GapAnalysisItem]:
        gaps: list[GapAnalysisItem] = []
        for pain in pain_points[:5]:
            gaps.append(
                GapAnalysisItem(
                    gap_area="Unresolved customer friction",
                    current_market_state=(
                        f"{len(competitors)} tracked competitor(s) and {len(solutions)} existing alternative(s) observed."
                    ),
                    desired_state=f"Directly eliminate: {pain.pain_point[:180]}",
                    severity=pain.severity,
                    citation_ids=pain.citation_ids,
                )
            )
        for comp in competitors:
            if comp.weaknesses:
                gaps.append(
                    GapAnalysisItem(
                        gap_area=f"Competitor coverage gap ({comp.name})",
                        current_market_state="; ".join(comp.weaknesses[:2]),
                        desired_state=f"Validate whether {comp.name} underserves target segment.",
                        severity="medium",
                        citation_ids=comp.citation_ids,
                    )
                )
        if not gaps:
            ctx.add_unknown(
                topic="gap_analysis",
                question="Insufficient competitor/pain-point evidence to establish verified market gaps.",
                impact="medium",
            )
        return gaps

    def _build_swot(
        self,
        request: ResearchIntelligenceRequest,
        competitors: list[CompetitorProfile],
        trends: list[MarketTrend],
        pain_points: list[CustomerPainPoint],
        gaps: list[GapAnalysisItem],
        ctx: RunContext,
    ) -> SWOTAnalysis:
        strengths: list[SWOTEntry] = []
        weaknesses: list[SWOTEntry] = []
        opportunities: list[SWOTEntry] = []
        threats: list[SWOTEntry] = []

        if gaps:
            strengths.append(
                SWOTEntry(
                    point="Focused problem positioning around identified market gaps",
                    rationale=f"Derived from {len(gaps)} observed gap signal(s) in {request.target_market}.",
                    citation_ids=gaps[0].citation_ids,
                )
            )
        else:
            strengths.append(
                SWOTEntry(
                    point="Early-stage agility (hypothesis)",
                    rationale="No external validation data yet; requires customer discovery.",
                )
            )

        if ctx.unknowns:
            weaknesses.append(
                SWOTEntry(
                    point=f"{len(ctx.unknowns)} unresolved evidence gap(s) in validation baseline",
                    rationale="Market sizing, buyer willingness-to-pay, or competitor details still unverified.",
                )
            )

        for trend in trends[:3]:
            opportunities.append(
                SWOTEntry(
                    point=trend.trend,
                    rationale="Observed market trend supporting timing.",
                    citation_ids=trend.citation_ids,
                )
            )
        for pain in pain_points[:2]:
            opportunities.append(
                SWOTEntry(
                    point=f"Address pain point: {pain.pain_point[:120]}",
                    rationale="Customer friction signal detected.",
                    citation_ids=pain.citation_ids,
                )
            )

        for comp in competitors[:3]:
            threats.append(
                SWOTEntry(
                    point=f"Incumbent competition from {comp.name}",
                    rationale=comp.history or "Active market participant.",
                    citation_ids=comp.citation_ids,
                )
            )
        if not threats:
            threats.append(
                SWOTEntry(
                    point="Status-quo inertia and unmapped substitutes",
                    rationale="Buyers may stick to manual workarounds even without named competitors.",
                )
            )

        return SWOTAnalysis(
            strengths=strengths,
            weaknesses=weaknesses,
            opportunities=opportunities,
            threats=threats,
        )

    def _build_opportunities(
        self,
        request: ResearchIntelligenceRequest,
        trends: list[MarketTrend],
        gaps: list[GapAnalysisItem],
        pain_points: list[CustomerPainPoint],
        emerging_tech: list[EmergingTechSignal],
        ctx: RunContext,
    ) -> list[OpportunitySignal]:
        opportunities: list[OpportunitySignal] = []
        segment = request.target_customer or request.target_market

        for gap in gaps[:3]:
            why_now = (
                trends[0].trend
                if trends
                else (
                    emerging_tech[0].technology
                    if emerging_tech
                    else "Requires timing validation with early adopters."
                )
            )
            opportunities.append(
                OpportunitySignal(
                    title=f"Opportunity: {gap.gap_area}",
                    description=gap.desired_state,
                    target_segment=segment,
                    why_now=why_now,
                    supporting_citation_ids=gap.citation_ids,
                    recommended_experiment=(
                        "Run a 1-week concierge or landing-page test measuring qualified signups."
                    ),
                )
            )

        if not opportunities and pain_points:
            p = pain_points[0]
            opportunities.append(
                OpportunitySignal(
                    title="Pain-point wedge MVP",
                    description=p.pain_point[:200],
                    target_segment=p.segment,
                    why_now="Direct customer friction identified.",
                    supporting_citation_ids=p.citation_ids,
                    recommended_experiment="Prototype single-workflow fix for 5 design partners.",
                )
            )

        if not opportunities:
            ctx.add_unknown(
                topic="opportunity_detection",
                question="Which high-urgency wedge problem has confirmed buyer willingness to pay?",
                impact="high",
            )
        return opportunities

    @staticmethod
    def _extract_facet(snippets: list[str], keywords: tuple[str, ...]) -> str | None:
        for snippet in snippets:
            lower = snippet.lower()
            if any(kw in lower for kw in keywords):
                return snippet[:260]
        return None

    @staticmethod
    def _extract_products(items: list[dict[str, Any]]) -> list[str]:
        titles = [item.get("title", "").strip() for item in items if item.get("title")]
        return titles[:4]

    @staticmethod
    def _detect_stale_citations(ctx: RunContext) -> None:
        cutoff = datetime.now(timezone.utc) - timedelta(days=365 * 2)
        for cit in ctx.citations.all():
            if cit.published_at and cit.published_at < cutoff:
                ctx.add_evidence(
                    statement=f"Source '{cit.title}' is older than 24 months ({cit.published_at.date()}).",
                    category=ClaimCategory.CONFLICT,
                    confidence=0.8,
                    citation_ids=[cit.source_id],
                    notes="Stale source warning (FR-026).",
                    is_stale=True,
                )
