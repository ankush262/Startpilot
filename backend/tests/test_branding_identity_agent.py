import asyncio
import unittest

from app.agents.branding_identity import BrandingIdentityAgent
from app.integrations.llm_provider import LLMGenerationResult
from app.schemas.branding_identity import BrandingIdentityRequest
from app.tools.base import ProviderFetchResult


class FakeBrandingLLM:
    async def generate_json(
        self, *, system_prompt: str, user_prompt: str
    ) -> LLMGenerationResult:
        return LLMGenerationResult(
            provider="fake_llm",
            status="live",
            content={
                "company_name_ideas": [
                    {"name": "Foundry", "rationale": "Suggests building a company."}
                ],
                "domain_suggestions": [{"domain": "foundry.example"}],
                "logo_ideas": [
                    {
                        "concept_name": "Open Workshop",
                        "visual_direction": "A simple geometric mark.",
                        "rationale": "Signals collaboration.",
                    }
                ],
                "brand_identity": {
                    "positioning_statement": "A clear workspace for founders.",
                    "brand_personality": ["practical", "trustworthy"],
                    "audience": "Early-stage founders",
                    "key_messages": ["Keep decisions connected."],
                    "visual_direction": "Warm, minimal, and legible.",
                },
                "taglines": ["Build with clarity."],
            },
        )


class FakeBrandingSearch:
    def __init__(self) -> None:
        self.queries: list[str] = []

    async def search_web(
        self, query: str, max_results: int = 5
    ) -> ProviderFetchResult:
        self.queries.append(query)
        return ProviderFetchResult(
            provider_name="fake_search",
            status="live",
            items=[
                {
                    "title": f"Search result for {query}",
                    "url": "https://example.test/brand-result",
                    "snippet": "An existing public web mention.",
                    "publisher": "Example",
                }
            ][:max_results],
        )


class TestBrandingIdentityAgent(unittest.TestCase):
    def test_web_search_adds_citations_without_claiming_clearance(self) -> None:
        request = BrandingIdentityRequest(
            project_id="proj_1",
            startup_idea="A collaborative workspace for early-stage founders",
            target_customer="Early-stage founders",
            geography="United States",
        )
        search = FakeBrandingSearch()

        report = asyncio.run(
            BrandingIdentityAgent(FakeBrandingLLM(), search).run(request)
        )

        self.assertEqual(len(report.company_name_ideas), 1)
        self.assertEqual(report.company_name_ideas[0].name, "Foundry")
        self.assertEqual(report.domain_suggestions[0].availability_status, "not_checked")
        self.assertEqual(report.trademark_search.status, "web_search_only")
        self.assertEqual(len(search.queries), 3)
        self.assertEqual(len(report.web_search_checks), 3)
        self.assertEqual(len(report.citations), 1)
        self.assertEqual(report.web_search_checks[0].results[0].citation_id, report.citations[0].source_id)
        self.assertTrue(report.logo_ideas)
        self.assertIsNotNone(report.brand_identity)
        self.assertEqual(report.taglines, ["Build with clarity."])
        self.assertIn("domain_availability", [gap.topic for gap in report.unknowns])
        self.assertIn("trademark_clearance", [gap.topic for gap in report.unknowns])
        self.assertEqual(len(report.metadata.capabilities_executed), 6)


if __name__ == "__main__":
    unittest.main()
