import asyncio
import unittest

from app.agents.legal_agent import LegalAgent
from app.integrations.llm_provider import LLMGenerationResult
from app.schemas.legal import LegalFocus, LegalRequest

CAMPUSKART = dict(
    idea_name="CampusKart", pitch="Rent/buy semester items inside campus",
    problem="Students buy items for one semester then waste them",
    solution="Verified in-campus marketplace with pickup",
    customer="Hostel students in Pune", sector="EdTech / Consumer marketplace",
    stage="idea", location="Pune, India",
    revenue_model="Commission per transaction",
    team="Final-year student founder + college project team",
    funding_need="Bootstrap first", founders=2)


class FakeLLM:
    async def generate_json(self, *, system_prompt, user_prompt):
        return LLMGenerationResult(provider="fake", status="live", content={
            "recommendation": "Start lean, search the trademark first, file only after approval.",
            "extra_next_actions": ["Book one advocate consultation this week."]})


class TestAnanyaLegal(unittest.TestCase):
    def test_full_report_sections_and_disclaimer(self):
        r = asyncio.run(LegalAgent().run(LegalRequest(**CAMPUSKART)))
        self.assertEqual(r.source, "deterministic")
        self.assertIn("not legal advice", r.disclaimer)
        self.assertEqual(len(r.entity_options), 5)
        self.assertIn(r.recommended_entity, [e.name for e in r.entity_options])
        urls = " ".join(c.url for c in r.registration_checklist)
        for portal in ("mca.gov.in", "udyamregistration.gov.in",
                       "startupindia.gov.in", "gst.gov.in", "ipindia.gov.in"):
            self.assertIn(portal, urls)
        self.assertTrue(any("Class 35" in c for c in r.trademark.classes))
        self.assertTrue(r.compliance_calendar and r.contracts and r.costs)
        self.assertTrue(any("COLLEGE IP" in x for x in r.ip_ownership))
        self.assertTrue(any("DPDP" in x for x in r.privacy_checklist))
        self.assertTrue(all("estimate" in c.estimate.lower() or "free" in c.estimate.lower()
                            for c in r.costs))

    def test_focus_modes_and_llm_enrichment(self):
        for focus in LegalFocus:
            r = asyncio.run(LegalAgent(FakeLLM()).run(
                LegalRequest(**CAMPUSKART, focus=focus)))
            self.assertEqual(r.focus, focus.value)
            self.assertEqual(r.source, "llm+deterministic")
            self.assertIn("file only after approval", r.recommendation)

    def test_food_sector_fssai(self):
        r = asyncio.run(LegalAgent().run(LegalRequest(
            **{**CAMPUSKART, "idea_name": "TiffinKart", "sector": "Food / cloud kitchen",
               "sells_food": True})))
        blob = " ".join(c.step + c.portal for c in r.registration_checklist)
        self.assertIn("FSSAI", blob)
        self.assertTrue(any("FSSAI" in c.item for c in r.compliance_calendar))
        self.assertTrue(any("Class 43" in c for c in r.trademark.classes))

    def test_thin_idea_unknowns(self):
        r = asyncio.run(LegalAgent().run(LegalRequest(idea_name="X")))
        self.assertGreaterEqual(len(r.unknowns), 2)
        self.assertLess(r.confidence, 0.6)
        self.assertEqual(r.recommended_entity, "Sole Proprietorship")


if __name__ == "__main__":
    unittest.main()
