# Golden dataset: rerun on every teammate change. Deterministic, no keys.
import asyncio, copy, json, pathlib
from app.agents.legal_agent import LegalAgent
from app.agents.planning_agent import PlanningAgent
from app.agents.marketing_agent import topic_ideas, queue_add, queue_update
from app.schemas.legal import LegalRequest
from app.schemas.planning import PlanningRequest
from app.schemas.marketing import StartupProfileIn
from app.schemas.startup_validation import StartupValidationRequest, TractionSignals
from app.agents.startup_validation import StartupValidationAgent
CASES=json.loads((pathlib.Path(__file__).parent/"golden_cases.json").read_text())
def run(c): return asyncio.run(c)
def test_golden_all_cases():
    for case in copy.deepcopy(CASES):
        exp=case.pop("expect"); sells=case.pop("sells_food",False)
        legal=run(LegalAgent().run(LegalRequest(**case,sells_food=sells,founders=2)))
        assert "not legal advice" in legal.disclaimer.lower()
        assert legal.provenance["profile_hash"] and legal.unknowns
        if "legal_sector" in exp:
            blob=json.dumps(legal.model_dump(mode="json")).lower(); assert exp["legal_sector"].lower() in blob
        plan=run(PlanningAgent().run(PlanningRequest(**case)))
        assert plan.mvp_scope["must"] and plan.roadmap and plan.provenance["confidence_basis"]
        topics=topic_ideas(StartupProfileIn(name=case["idea_name"],pitch=case["pitch"],problem=case["problem"],customer=case["customer"],sector=case["sector"]))
        assert len(topics)>=8
def test_golden_validation_and_approval_gate():
    case=copy.deepcopy(CASES[0]); case.pop("expect")
    req=StartupValidationRequest(startup_idea=case["pitch"],idea_name=case["idea_name"],problem_statement=case["problem"],target_customer=case["customer"],traction=TractionSignals())
    report=run(StartupValidationAgent().run(req))
    assert report.metadata.profile_hash is None or isinstance(report.metadata.profile_hash,str)
    assert report.unknowns or report.critical_unknowns
    item=queue_add("Golden approval gate post",None,False)
    assert item.status in ("draft","scheduled")  # never auto-published without approval

def test_social_classify_and_honest_unknowns():
    from app.api.social import classify, sentiment
    assert classify("https://reddit.com/r/startups/x")=="discussions"
    assert classify("https://linkedin.com/posts/x")=="social"
    assert classify("https://medium.com/@a/b")=="blogs"
    assert sentiment("growth funding opportunity")[0]=="positive"
