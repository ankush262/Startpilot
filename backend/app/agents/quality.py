# quality.py — shared provenance/confidence layer for all teammates.
import hashlib, json
from datetime import datetime, timezone
from app.core.config import get_settings

def profile_hash(payload) -> str:
    try: data=payload.model_dump(mode="json") if hasattr(payload,"model_dump") else dict(payload)
    except Exception: data={"value":str(payload)}
    # exclude volatile focus/project fields from identity of idea profile
    for k in ("focus","project_id"): data.pop(k,None)
    return hashlib.sha256(json.dumps(data,sort_keys=True,default=str).encode()).hexdigest()[:16]

def provenance(source="deterministic", payload=None, sources_count=0, confidence=None, basis=None):
    s=get_settings(); provider=(s.default_ai_provider or "deterministic") if "llm" in str(source) else "deterministic"
    model=None
    if provider=="gemini": model=s.gemini_model
    elif provider=="openai": model=s.openai_model
    elif provider=="anthropic": model=s.anthropic_model
    elif provider=="openrouter": model=s.openrouter_model
    return {"provider":provider,"model":model,"generated_at":datetime.now(timezone.utc).isoformat(),
      "profile_hash":profile_hash(payload) if payload is not None else None,"profile_version":"profile-v1",
      "sources_count":sources_count,"confidence":confidence,
      "confidence_basis":basis or "Model estimate — not a measured probability; verify claims against linked sources and unknowns."}
