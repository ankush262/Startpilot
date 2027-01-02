import asyncio
import unittest

from app.agents.planning_agent import PlanningAgent
from app.integrations.llm_provider import LLMGenerationResult
from app.schemas.planning import PlanningFocus, PlanningRequest

CAMPUSKART = dict(
    idea_name="CampusKart", pitch="Rent/buy semester items inside campus",
    problem="Students buy items for one semester then waste them",
    solution="Verified in-campus marketplace with pickup",
    customer="Hostel students in Pune", sector="EdTech", stage="idea",
    location="Pune, India", revenue_model="Commission per transaction",
    validation_decision="pivot", validation_score=68.3,
    riskiest_assumption="Students will pay instead of free WhatsApp groups",
    research_findings=["WhatsApp groups are the incumbent"],
    competitor_names=["WhatsApp groups", "OLX"])


class FakeLLM:
    async def generate_json(self, *, system_prompt, user_prompt):
        return LLMGenerationResult(provider="fake", status="live", content={
            "product_vision": "CampusKart: trusted semester-item exchange for every hostel.",
            "extra_next_actions": ["Book 10 pilot interviews this week."]})


class TestKabirPlanning(unittest.TestCase):
    def test_full_plan_sections(self):
        r = asyncio.run(PlanningAgent().run(PlanningRequest(**CAMPUSKART)))
        self.assertEqual(r.source, "deterministic")
        self.assertTrue(r.mvp_scope["must"] and r.mvp_scope["wont"])
        self.assertGreaterEqual(len(r.features), 8)
        self.assertEqual([p.horizon for p in r.roadmap],
                         ["30 days", "60 days", "90 days"])
        self.assertTrue(r.sprints and r.task_board and r.metrics)
        self.assertTrue(any("WhatsApp" in x for x in r.risks))
        self.assertIn("concierge-thin", r.product_vision)  # pivot caution

    def test_focus_modes_and_llm_enrichment(self):
        for focus in PlanningFocus:
            r = asyncio.run(PlanningAgent(FakeLLM()).run(
                PlanningRequest(**CAMPUSKART, focus=focus)))
            self.assertEqual(r.focus, focus.value)
            self.assertEqual(r.source, "llm+deterministic")
            self.assertIn("trusted semester-item", r.product_vision)

    def test_thin_idea_unknowns(self):
        r = asyncio.run(PlanningAgent().run(PlanningRequest(idea_name="X")))
        self.assertGreaterEqual(len(r.unknowns), 2)
        self.assertLess(r.confidence, 0.6)


if __name__ == "__main__":
    unittest.main()
