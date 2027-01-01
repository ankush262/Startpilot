import asyncio
import unittest

from fastapi.testclient import TestClient

from app.agents.research_intelligence import ResearchIntelligenceAgent
from app.main import app
from app.schemas.research_intelligence import (
    FOCUS_CAPABILITIES,
    ResearchCapability,
    ResearchDepth,
    ResearchFocus,
    ResearchIntelligenceRequest,
    TamSamSomInputs,
)
from app.tools.base import ProviderFetchResult
from tests.test_research_intelligence_agent import (
    EmptyResearchProvider,
    FakeResearchProvider,
)


class RecordingResearchProvider(FakeResearchProvider):
    """Fake provider that also records the per-source result cap it was given."""

    def __init__(self) -> None:
        super().__init__()
        self.max_results_seen: list[int] = []

    async def search_web(self, query: str, max_results: int = 5) -> ProviderFetchResult:
        self.max_results_seen.append(max_results)
        return await super().search_web(query, max_results=max_results)


def _request(**overrides) -> ResearchIntelligenceRequest:
    fields = {
        "startup_idea": "Evidence-backed AI cofounder workspace",
        "target_market": "Startup productivity software",
        "target_customer": "Early-stage founders",
        "geography": "India",
    }
    fields.update(overrides)
    return ResearchIntelligenceRequest(**fields)


class TestAaravFocusAndProfile(unittest.TestCase):
    def test_defaults_are_backward_compatible(self) -> None:
        request = _request()
        self.assertEqual(request.focus, ResearchFocus.FULL)
        self.assertEqual(request.depth, ResearchDepth.STANDARD)
        self.assertIsNone(request.problem)
        self.assertEqual(request.effective_capabilities(), list(ResearchCapability))
        self.assertEqual(request.effective_max_results_per_source, 8)

    def test_focus_competitors_restricts_capabilities(self) -> None:
        agent = ResearchIntelligenceAgent(provider=FakeResearchProvider())
        report = asyncio.run(
            agent.run(
                _request(focus=ResearchFocus.COMPETITORS, competitors=["AcmeAI"])
            )
        )

        expected = [
            cap.value
            for cap in ResearchCapability
            if cap in FOCUS_CAPABILITIES[ResearchFocus.COMPETITORS]
        ]
        self.assertEqual(report.metadata.capabilities_executed, expected)
        self.assertEqual(report.focus, ResearchFocus.COMPETITORS)
        self.assertEqual(len(report.competitor_analysis), 1)
        # Out-of-focus sections stay empty rather than being researched.
        self.assertEqual(report.market_trends, [])
        self.assertEqual(report.research_papers, [])
        self.assertEqual(report.latest_news, [])
        self.assertIsNone(report.tam_sam_som)
        self.assertIn("competitors-focus", report.executive_summary)

    def test_focus_intersects_explicit_capabilities(self) -> None:
        request = _request(
            focus=ResearchFocus.TRENDS,
            capabilities=[
                ResearchCapability.MARKET_TRENDS,
                ResearchCapability.COMPETITOR_ANALYSIS,
            ],
        )
        self.assertEqual(
            request.effective_capabilities(), [ResearchCapability.MARKET_TRENDS]
        )

    def test_focus_with_no_overlap_runs_focus_set_not_empty(self) -> None:
        request = _request(
            focus=ResearchFocus.CUSTOMER,
            capabilities=[ResearchCapability.TAM_SAM_SOM],
        )
        self.assertEqual(
            set(request.effective_capabilities()),
            set(FOCUS_CAPABILITIES[ResearchFocus.CUSTOMER]),
        )

    def test_profile_fields_feed_search_context_and_queries(self) -> None:
        provider = FakeResearchProvider()
        agent = ResearchIntelligenceAgent(provider=provider)
        request = _request(
            focus=ResearchFocus.COMPETITORS,
            competitors=["AcmeAI"],
            problem="Founders lose research evidence across disconnected tools",
            solution="One cited workspace for validation evidence",
            sector="B2B SaaS",
            stage="MVP",
            revenue_model="Subscription",
        )

        context = ResearchIntelligenceAgent._build_search_context(request)
        for fragment in (
            "lose research evidence",
            "cited workspace",
            "B2B SaaS",
            "MVP",
            "Subscription",
        ):
            self.assertIn(fragment, context)

        asyncio.run(agent.run(request))
        self.assertTrue(provider.web_queries)
        self.assertTrue(
            any("lose research evidence" in q for q in provider.web_queries)
        )
        self.assertTrue(any("Subscription" in q for q in provider.web_queries))

    def test_depth_adjusts_max_results_per_source(self) -> None:
        for depth, expected in (
            (ResearchDepth.QUICK, 3),
            (ResearchDepth.STANDARD, 8),
            (ResearchDepth.DEEP, 15),
        ):
            provider = RecordingResearchProvider()
            agent = ResearchIntelligenceAgent(provider=provider)
            request = _request(
                focus=ResearchFocus.COMPETITORS,
                competitors=["AcmeAI"],
                depth=depth,
            )
            self.assertEqual(request.effective_max_results_per_source, expected)
            report = asyncio.run(agent.run(request))
            self.assertEqual(report.depth, depth)
            self.assertTrue(provider.max_results_seen)
            self.assertTrue(
                all(seen == expected for seen in provider.max_results_seen)
            )


class TestAaravSummaryConfidenceAndActions(unittest.TestCase):
    def test_full_run_summary_confidence_and_next_actions(self) -> None:
        agent = ResearchIntelligenceAgent(provider=FakeResearchProvider())
        report = asyncio.run(
            agent.run(
                _request(
                    competitors=["AcmeAI"],
                    tam_inputs=TamSamSomInputs(
                        total_target_customers=100_000,
                        annual_acv_usd=1_200.0,
                    ),
                )
            )
        )

        self.assertEqual(report.focus, ResearchFocus.FULL)
        self.assertTrue(report.executive_summary)
        self.assertIn("full-focus", report.executive_summary)
        self.assertIn("citation(s)", report.executive_summary)
        self.assertIn("Top opportunity:", report.executive_summary)
        self.assertIn("Top trend:", report.executive_summary)
        self.assertIn("Top pain point", report.executive_summary)
        # Market size must be labelled an estimate, never a verified figure.
        self.assertIn("estimate from supplied assumptions", report.executive_summary)
        self.assertGreater(report.confidence, 0.0)
        self.assertLessEqual(report.confidence, 1.0)
        self.assertTrue(report.next_research_actions)
        self.assertTrue(all(isinstance(a, str) and a for a in report.next_research_actions))

    def test_missing_tam_inputs_labelled_unknown_in_summary(self) -> None:
        agent = ResearchIntelligenceAgent(provider=FakeResearchProvider())
        report = asyncio.run(agent.run(_request(competitors=["AcmeAI"])))
        self.assertIn("Market size is unknown", report.executive_summary)

    def test_no_key_fallback_zero_confidence_and_honest_summary(self) -> None:
        agent = ResearchIntelligenceAgent(provider=EmptyResearchProvider())
        report = asyncio.run(agent.run(_request(competitors=["AcmeAI"])))

        self.assertEqual(report.citations, [])
        self.assertEqual(report.confidence, 0.0)
        self.assertGreater(len(report.unknowns), 0)
        self.assertIn("No sources were retrieved", report.executive_summary)
        self.assertTrue(report.next_research_actions)
        self.assertIn("search provider", report.next_research_actions[0])


class TestAaravStatusEndpoint(unittest.TestCase):
    def test_research_status_endpoint(self) -> None:
        response = TestClient(app).get("/api/v1/agents/research/status")

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["teammate"], "Aarav")
        self.assertEqual(payload["role"], "Research & Intelligence")
        self.assertEqual(payload["capability_count"], 14)
        self.assertEqual(len(payload["capabilities"]), 14)
        self.assertEqual(
            set(payload["focus_modes"]),
            {"full", "market", "competitors", "customer", "trends"},
        )
        self.assertIn(
            "competitor_analysis", payload["focus_modes"]["competitors"]
        )
        self.assertNotIn("market_trends", payload["focus_modes"]["competitors"])
        self.assertEqual(payload["depth_modes"], ["quick", "standard", "deep"])
        # Provider configuration is booleans only — no secret values.
        self.assertIsInstance(payload["llm_provider_configured"], bool)
        self.assertIsInstance(payload["search_provider_configured"], bool)
        self.assertFalse(payload["llm_required"])
        self.assertTrue(payload["providers"])
        self.assertTrue(
            all(isinstance(v, bool) for v in payload["providers"].values())
        )
        self.assertIn("unknown", payload["evidence_policy"].lower())
        self.assertIn("citation", payload["evidence_policy"].lower())


if __name__ == "__main__":
    unittest.main()
