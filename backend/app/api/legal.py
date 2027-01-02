# legal.py — Ananya · Legal & Trademark endpoints.
# Information only; no filings, no representation.
from fastapi import APIRouter

from app.agents.legal_agent import CAPABILITIES, DISCLAIMER, LegalAgent
from app.core.config import get_settings
from app.integrations.llm_provider import DefaultLLMProvider
from app.schemas.legal import LegalReport, LegalRequest

router = APIRouter(prefix="/agents/legal", tags=["Legal Agent · Ananya"])


@router.get("/status")
async def status() -> dict:
    st = get_settings()
    llm = any((st.openrouter_api_key, st.openai_api_key, st.gemini_api_key, st.anthropic_api_key))
    return {"agent": "Ananya · Legal & Trademark", "capabilities": CAPABILITIES,
            "focus_modes": ["full", "entity", "trademark", "compliance", "contracts", "privacy"],
            "llm_configured": bool(llm), "disclaimer": DISCLAIMER,
            "note": "Deterministic India checklist always; LLM enriches wording when key present. No filings are made."}


@router.post("/run", response_model=LegalReport)
async def run(req: LegalRequest) -> LegalReport:
    return await LegalAgent(DefaultLLMProvider(get_settings())).run(req)
