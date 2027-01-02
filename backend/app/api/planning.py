# planning.py — Kabir · Planning & Product endpoints.
from fastapi import APIRouter

from app.agents.planning_agent import CAPABILITIES, PlanningAgent
from app.core.config import get_settings
from app.integrations.llm_provider import DefaultLLMProvider
from app.schemas.planning import PlanningReport, PlanningRequest

router = APIRouter(prefix="/agents/planning", tags=["Planning Agent · Kabir"])


@router.get("/status")
async def status() -> dict:
    st = get_settings()
    llm = any((st.openrouter_api_key, st.openai_api_key, st.gemini_api_key, st.anthropic_api_key))
    return {"agent": "Kabir · Planning & Product", "capabilities": CAPABILITIES,
            "focus_modes": ["full", "mvp", "roadmap", "architecture", "sprint"],
            "llm_configured": bool(llm),
            "note": "Deterministic plan always; LLM enriches vision/actions when key present."}


@router.post("/run", response_model=PlanningReport)
async def run(req: PlanningRequest) -> PlanningReport:
    return await PlanningAgent(DefaultLLMProvider(get_settings())).run(req)
