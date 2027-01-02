# Meera — Validation & Strategy workspace tests.
import asyncio
from app.agents.startup_validation import StartupValidationAgent
from app.schemas.startup_validation import StartupValidationRequest, ValidationFocus

def run_req(**kw):
    base=dict(startup_idea="CampusKart campus marketplace", idea_name="CampusKart",
        problem_statement="Students waste money re-buying semester essentials while seniors discard usable goods every semester.",
        proposed_solution="Verified campus marketplace with pickup points",
        target_customer="College students in Pune hostels", geography="Pune, India", location="Pune, India",
        sector="EdTech marketplace", revenue_model_hypothesis="Commission + rental share",
        built_so_far="UI prototype", team="Student founder team",
        competitor_names=["WhatsApp groups","OLX"],
        research_findings=["Students re-buy essentials each semester (demo)"])
    base.update(kw); return StartupValidationRequest(**base)

def test_meera_sections():
    r=asyncio.run(StartupValidationAgent().run(run_req()))
    assert r.decision in ("build","pivot","kill") and r.decision_reasoning
    assert len(r.score_breakdown)==7
    assert {c.name for c in r.score_breakdown}=={"Problem severity","Customer clarity","Market","Competition","Feasibility","Revenue","Founder fit"}
    assert r.riskiest_assumption and len(r.assumptions)>=4
    assert len(r.experiment_plan)==5 and all(s.pass_gate and s.fail_gate for s in r.experiment_plan)
    assert len(r.interview_script)>=6 and r.landing_page_test["cta"]
    assert len(r.pricing_test)==3 and "estimate" in r.pricing_test[1].price_label
    assert r.evidence_summary and 0<=r.confidence<=1 and r.next_actions

def test_focus_modes():
    for f in ValidationFocus:
        r=asyncio.run(StartupValidationAgent().run(run_req(focus=f)))
        assert r.focus==f.value and r.experiment_plan

def test_thin_idea_kill_or_pivot_not_build():
    r=asyncio.run(StartupValidationAgent().run(StartupValidationRequest(startup_idea="An app for stuff")))
    assert r.decision in ("pivot","kill")

def test_status_endpoint(client=None):
    from fastapi.testclient import TestClient
    from app.main import app
    c=TestClient(app); res=c.get("/api/v1/agents/validation/status")
    assert res.status_code==200 and res.json()["agent"]=="Meera"
    assert "pricing" in res.json()["focus_modes"]
