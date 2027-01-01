import asyncio
import unittest

from app.agents.research_intelligence import ResearchIntelligenceAgent
from app.schemas.evidence import ClaimCategory
from app.schemas.research_intelligence import (
    ResearchCapability,
    ResearchIntelligenceRequest,
    TamSamSomInputs,
)
from app.tools.base import ProviderFetchResult


class FakeResearchProvider:
    """Deterministic research provider double for testing all agent capabilities."""

    def __init__(self) -> None:
        self.web_queries: list[str] = []

    async def search_web(self, query: str, max_results: int = 5) -> ProviderFetchResult:
        self.web_queries.append(query)
        if "AcmeAI" in query:
            return ProviderFetchResult(
                provider_name="fake_web",
                status="live",
                items=[
                    {
                        "title": "AcmeAI — AI Ops Platform",
                        "url": "https://acme.example.com",
                        "publisher": "acme.example.com",
                        "published_at": "2026-01-15T00:00:00Z",
                        "snippet": (
                            "Founded in 2022, AcmeAI raised $12M Series A from SeedVC for enterprise teams "
                            "and plans an autonomous compliance roadmap."
                        ),
                    }
                ],
            )
        return ProviderFetchResult(
            provider_name="fake_web",
            status="live",
            items=[
                {
                    "title": f"Market signal for {query[:30]}",
                    "url": "https://reports.example.com/market",
                    "publisher": "reports.example.com",
                    "published_at": "2026-03-01T00:00:00Z",
                    "snippet": "Teams face slow manual workflows and fragmented data across tools.",
                }
            ],
        )

    async def search_arxiv(self, query: str, max_results: int = 5) -> ProviderFetchResult:
        return ProviderFetchResult(
            provider_name="arxiv",
            status="live",
            items=[
                {
                    "title": "Evidence-Grounded Multi-Agent Workflows",
                    "authors": ["A. Researcher"],
                    "source": "arXiv",
                    "published_at": "2026-02-01T00:00:00Z",
                    "abstract": "Investigates citation-grounded agent architectures.",
                    "url": "https://arxiv.org/abs/2602.00001",
                }
            ],
        )

    async def search_ieee(self, query: str, max_results: int = 5) -> ProviderFetchResult:
        return ProviderFetchResult(
            provider_name="ieee",
            status="live",
            items=[
                {
                    "title": "Automated Market Gap Extraction",
                    "authors": ["B. Engineer"],
                    "source": "IEEE",
                    "published_at": "2025-11-10T00:00:00Z",
                    "abstract": "Structured extraction from industry corpora.",
                    "url": "https://ieeexplore.ieee.org/document/999999",
                }
            ],
        )

    async def search_google_scholar(
        self, query: str, max_results: int = 5
    ) -> ProviderFetchResult:
        return ProviderFetchResult(
            provider_name="google_scholar",
            status="live",
            items=[
                {
                    "title": "Startup Validation Decision Loops",
                    "authors": ["C. Economist"],
                    "source": "Google Scholar",
                    "published_at": None,
                    "abstract": "Empirical study on hypothesis-driven founders.",
                    "url": "https://scholar.google.com/example",
                }
            ],
        )

    async def search_news(self, query: str, max_results: int = 5) -> ProviderFetchResult:
        return ProviderFetchResult(
            provider_name="news_api",
            status="live",
            items=[
                {
                    "title": "Founder workspace adoption grows in 2026",
                    "publisher": "TechNews",
                    "published_at": "2026-10-01T00:00:00Z",
                    "content": "Early-stage teams consolidate validation and planning workflows.",
                    "url": "https://news.example.com/article",
                }
            ],
        )


class EmptyResearchProvider:
    """Provider returning unconfigured/empty results to verify zero hallucination."""

    async def search_web(self, query: str, max_results: int = 5) -> ProviderFetchResult:
        return ProviderFetchResult(provider_name="web_search", status="unconfigured")

    async def search_arxiv(self, query: str, max_results: int = 5) -> ProviderFetchResult:
        return ProviderFetchResult(provider_name="arxiv", status="unconfigured")

    async def search_ieee(self, query: str, max_results: int = 5) -> ProviderFetchResult:
        return ProviderFetchResult(provider_name="ieee", status="unconfigured")

    async def search_google_scholar(
        self, query: str, max_results: int = 5
    ) -> ProviderFetchResult:
        return ProviderFetchResult(provider_name="google_scholar", status="unconfigured")

    async def search_news(self, query: str, max_results: int = 5) -> ProviderFetchResult:
        return ProviderFetchResult(provider_name="news_api", status="unconfigured")


class TestResearchIntelligenceAgent(unittest.TestCase):
    def test_all_capabilities_with_citations_and_tam_math(self) -> None:
        agent = ResearchIntelligenceAgent(provider=FakeResearchProvider())
        request = ResearchIntelligenceRequest(
            project_id="proj_1",
            startup_idea="Evidence-backed AI cofounder workspace",
            target_market="Startup productivity software",
            target_customer="Early-stage founders",
            geography="Global",
            competitors=["AcmeAI"],
            keywords=["founder", "validation"],
            tam_inputs=TamSamSomInputs(
                total_target_customers=100_000,
                annual_acv_usd=1_200.0,
                serviceable_share=0.25,
                obtainable_share=0.05,
            ),
        )

        report = asyncio.run(agent.run(request))

        self.assertEqual(len(report.metadata.capabilities_executed), len(ResearchCapability))
        self.assertEqual(len(report.competitor_analysis), 1)
        comp = report.competitor_analysis[0]
        self.assertEqual(comp.name, "AcmeAI")
        self.assertIn("2022", comp.history or "")
        self.assertIn("$12M", comp.funding_summary or "")
        self.assertIsNotNone(comp.target_customers)
        self.assertIsNotNone(comp.future_plans)

        self.assertEqual(len(report.research_papers), 3)
        sources = {p.source for p in report.research_papers}
        self.assertEqual(sources, {"arXiv", "IEEE", "Google Scholar"})

        self.assertEqual(len(report.latest_news), 1)
        self.assertNotEqual(
            report.latest_news[0].source_content,
            report.latest_news[0].interpretation,
        )

        self.assertIsNotNone(report.tam_sam_som)
        self.assertEqual(report.tam_sam_som.tam.value_usd, 120_000_000.0)
        self.assertEqual(report.tam_sam_som.sam.value_usd, 30_000_000.0)
        self.assertEqual(report.tam_sam_som.som.value_usd, 1_500_000.0)

        self.assertTrue(report.existing_solutions)
        self.assertTrue(report.market_trends)
        self.assertTrue(report.industry_reports)
        self.assertIsNotNone(report.swot)
        self.assertTrue(report.gap_analysis)
        self.assertTrue(report.customer_pain_points)
        self.assertTrue(report.emerging_technologies)
        self.assertTrue(report.opportunities)
        self.assertTrue(report.citations)

    def test_startup_failure_research_returns_search_leads_and_citations(self) -> None:
        provider = FakeResearchProvider()
        agent = ResearchIntelligenceAgent(provider=provider)
        request = ResearchIntelligenceRequest(
            startup_idea="A new productivity tool for founders",
            target_market="Startup productivity software",
            geography="Global",
            keywords=["founders", "workflow"],
            capabilities=[ResearchCapability.STARTUP_FAILURE_RESEARCH],
        )

        report = asyncio.run(agent.run(request))

        self.assertIn("startup graveyard", provider.web_queries[0].lower())
        self.assertIn("postmortem", provider.web_queries[0].lower())
        self.assertEqual(report.startup_failure_query, provider.web_queries[0])
        self.assertTrue(report.startup_failure_evidence)
        finding = report.startup_failure_evidence[0]
        self.assertTrue(finding.citation_id)
        self.assertTrue(any(citation.source_id == finding.citation_id for citation in report.citations))
        self.assertEqual(report.evidence_items[0].category, ClaimCategory.HYPOTHESIS)
        self.assertIn("verify", report.evidence_items[0].notes or "")

    def test_competitor_discovery_runs_from_idea_when_names_are_not_provided(self) -> None:
        provider = FakeResearchProvider()
        agent = ResearchIntelligenceAgent(provider=provider)
        request = ResearchIntelligenceRequest(
            startup_idea="Scheduling software that reduces missed clinic appointments",
            target_market="Clinic scheduling",
            target_customer="Independent clinics",
            capabilities=[ResearchCapability.COMPETITOR_ANALYSIS],
        )

        report = asyncio.run(agent.run(request))

        query = provider.web_queries[0]
        self.assertIn("direct competitors", query)
        self.assertIn(request.startup_idea, query)
        self.assertIn(request.target_customer, query)
        self.assertEqual(report.competitor_discovery_query, query)
        self.assertTrue(report.competitor_candidates)
        candidate = report.competitor_candidates[0]
        self.assertTrue(any(citation.source_id == candidate.citation_id for citation in report.citations))
        self.assertEqual(report.competitor_analysis, [])
        self.assertTrue(any(item.topic == "competitor_analysis" for item in report.unknowns))

    def test_competitor_discovery_does_not_invent_matches_without_search_results(self) -> None:
        agent = ResearchIntelligenceAgent(provider=EmptyResearchProvider())
        request = ResearchIntelligenceRequest(
            startup_idea="Scheduling software for clinics",
            target_market="Clinic scheduling",
            capabilities=[ResearchCapability.COMPETITOR_ANALYSIS],
        )

        report = asyncio.run(agent.run(request))

        self.assertEqual(report.competitor_candidates, [])
        self.assertEqual(report.competitor_analysis, [])
        self.assertTrue(any(item.topic == "competitor_analysis" for item in report.unknowns))

    def test_startup_failure_research_surfaces_missing_search_coverage(self) -> None:
        agent = ResearchIntelligenceAgent(provider=EmptyResearchProvider())
        request = ResearchIntelligenceRequest(
            startup_idea="A new productivity tool for founders",
            target_market="Startup productivity software",
            capabilities=[ResearchCapability.STARTUP_FAILURE_RESEARCH],
        )

        report = asyncio.run(agent.run(request))

        self.assertEqual(report.startup_failure_evidence, [])
        self.assertTrue(any(item.topic == "startup_failure_research" for item in report.unknowns))

    def test_blog_article_discovery_returns_search_leads_and_citations(self) -> None:
        provider = FakeResearchProvider()
        agent = ResearchIntelligenceAgent(provider=provider)
        request = ResearchIntelligenceRequest(
            startup_idea="A new productivity tool for founders",
            target_market="Startup productivity software",
            geography="Global",
            keywords=["founders", "workflow"],
            capabilities=[ResearchCapability.BLOG_ARTICLE_DISCOVERY],
        )

        report = asyncio.run(agent.run(request))

        self.assertIn("blog articles", provider.web_queries[0].lower())
        self.assertEqual(report.blog_search_query, provider.web_queries[0])
        self.assertTrue(report.blog_articles)
        article = report.blog_articles[0]
        self.assertTrue(article.citation_id)
        self.assertTrue(any(citation.source_id == article.citation_id for citation in report.citations))
        self.assertEqual(report.evidence_items[0].category, ClaimCategory.HYPOTHESIS)

    def test_blog_article_discovery_surfaces_missing_search_coverage(self) -> None:
        agent = ResearchIntelligenceAgent(provider=EmptyResearchProvider())
        request = ResearchIntelligenceRequest(
            startup_idea="A new productivity tool for founders",
            target_market="Startup productivity software",
            capabilities=[ResearchCapability.BLOG_ARTICLE_DISCOVERY],
        )

        report = asyncio.run(agent.run(request))

        self.assertEqual(report.blog_articles, [])
        self.assertTrue(any(item.topic == "blog_article_discovery" for item in report.unknowns))

    def test_unconfigured_providers_surface_unknowns_without_inventing_figures(self) -> None:
        agent = ResearchIntelligenceAgent(provider=EmptyResearchProvider())
        request = ResearchIntelligenceRequest(
            startup_idea="AI cofounder workspace",
            target_market="SaaS",
            competitors=["AcmeAI"],
        )

        report = asyncio.run(agent.run(request))

        self.assertIsNotNone(report.tam_sam_som)
        self.assertIsNone(report.tam_sam_som.tam.value_usd)
        self.assertEqual(report.tam_sam_som.tam.methodology, "insufficient_inputs")
        self.assertEqual(len(report.citations), 0)
        self.assertGreater(len(report.unknowns), 0)


if __name__ == "__main__":
    unittest.main()
