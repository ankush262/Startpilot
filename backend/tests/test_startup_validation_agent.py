import asyncio
import unittest

from app.agents.research_intelligence import ResearchIntelligenceAgent
from app.agents.social_intelligence import SocialIntelligenceAgent
from app.agents.startup_validation import StartupValidationAgent
from app.integrations.llm_provider import LLMGenerationResult
from app.schemas.research_intelligence import (
    ResearchIntelligenceRequest,
    TamSamSomInputs,
)
from app.schemas.social_intelligence import SocialIntelligenceRequest
from app.schemas.startup_validation import (
    StartupStage,
    StartupValidationRequest,
    TractionSignals,
    ValidationCapability,
)
from tests.test_research_intelligence_agent import FakeResearchProvider
from tests.test_social_intelligence_agent import FakeSocialProvider


class FakeLLMProvider:
    """Deterministic LLM double verifying optional enrichment integration."""

    async def generate_json(
        self, *, system_prompt: str, user_prompt: str
    ) -> LLMGenerationResult:
        return LLMGenerationResult(
            provider="fake_llm",
            status="live",
            content={
                "executive_summary": "LLM synthesis: strong founder problem alignment; pricing needs pilot proof.",
                "extra_risks": ["Enterprise procurement cycles may delay MVP revenue."],
                "extra_recommendations": [
                    {
                        "title": "Offer a 14-day design partner sprint",
                        "action": "Onboard 3 target startups manually to validate daily retention.",
                        "rationale": "De-risks onboarding friction before self-serve launch.",
                    }
                ],
            },
        )


class TestStartupValidationAgent(unittest.TestCase):
    def test_all_7_capabilities_with_upstream_reports_and_llm(self) -> None:
        research_report = asyncio.run(
            ResearchIntelligenceAgent(FakeResearchProvider()).run(
                ResearchIntelligenceRequest(
                    project_id="proj_1",
                    startup_idea="Evidence-backed AI cofounder workspace",
                    target_market="Startup productivity software",
                    target_customer="Early-stage founders",
                    competitors=["AcmeAI"],
                    tam_inputs=TamSamSomInputs(
                        total_target_customers=100_000,
                        annual_acv_usd=1_200.0,
                    ),
                )
            )
        )
        social_report = asyncio.run(
            SocialIntelligenceAgent(FakeSocialProvider()).run(
                SocialIntelligenceRequest(
                    project_id="proj_1",
                    topic="AI cofounder tools",
                    competitors=["AcmeAI"],
                )
            )
        )

        agent = StartupValidationAgent(llm_provider=FakeLLMProvider())
        request = StartupValidationRequest(
            project_id="proj_1",
            previous_assessment_id="val_prev01",
            revision=2,
            startup_idea="Evidence-backed AI cofounder workspace",
            problem_statement="Founders waste weeks across disconnected research and planning tools.",
            proposed_solution="Unified cited research, validation, and roadmap workspace.",
            target_customer="Early-stage B2B SaaS founders",
            geography="Global",
            stage=StartupStage.MVP,
            revenue_model_hypothesis="B2B SaaS subscription",
            unfair_advantage_hypothesis="Citation-grounded evidence graph connecting decisions to tasks",
            pricing_hypothesis_usd=49.0,
            traction=TractionSignals(
                customer_interviews_count=12,
                waitlist_or_loi_count=20,
                active_pilot_users=6,
                paying_customers=2,
                monthly_retention_pct=75.0,
            ),
            research_report=research_report,
            social_report=social_report,
        )

        report = asyncio.run(agent.run(request))

        self.assertEqual(len(report.metadata.capabilities_executed), len(ValidationCapability))
        self.assertEqual(report.revision, 2)
        self.assertEqual(report.previous_assessment_id, "val_prev01")

        self.assertIsNotNone(report.idea_validation)
        self.assertIn("LLM synthesis", report.idea_validation.executive_summary)
        self.assertIn("Enterprise procurement cycles", " ".join(report.idea_validation.key_risks))

        self.assertIsNotNone(report.lean_canvas)
        self.assertEqual(report.lean_canvas.problem.status, "partial_evidence")
        self.assertIsNotNone(report.business_model_canvas)
        self.assertGreaterEqual(len(report.customer_personas), 1)
        self.assertIn("Reddit", " ".join(report.customer_personas[0].preferred_channels))

        self.assertIsNotNone(report.problem_solution_fit)
        self.assertGreaterEqual(report.problem_solution_fit.fit_score, 70.0)

        self.assertIsNotNone(report.product_market_fit_score)
        self.assertFalse(report.product_market_fit_score.is_guarantee)
        self.assertEqual(len(report.product_market_fit_score.criteria), 5)
        self.assertAlmostEqual(
            sum(c.weight for c in report.product_market_fit_score.criteria),
            1.0,
            places=2,
        )
        self.assertTrue(report.recommendations)
        self.assertTrue(report.citations)

    def test_missing_context_generates_clarifying_questions_and_never_invents_traction(self) -> None:
        agent = StartupValidationAgent(llm_provider=None)
        request = StartupValidationRequest(
            startup_idea="AI assistant for local clinics",
        )

        report = asyncio.run(agent.run(request))

        self.assertIsNotNone(report.idea_validation)
        self.assertGreaterEqual(len(report.idea_validation.clarifying_questions), 4)
        self.assertIsNotNone(report.product_market_fit_score)
        self.assertLess(report.product_market_fit_score.overall_score, 40.0)
        self.assertFalse(report.product_market_fit_score.is_guarantee)
        self.assertGreater(len(report.unknowns), 0)
        self.assertTrue(any(r.priority == "P0" for r in report.recommendations))


if __name__ == "__main__":
    unittest.main()
