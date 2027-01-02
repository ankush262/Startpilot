from collections.abc import Awaitable, Callable
from typing import TypeVar

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel

from app.core.config import get_settings
from app.orchestrator.intelligence_workflow import (
    FullValidationWorkflowReport,
    FullValidationWorkflowRequest,
    IntelligenceBriefingReport,
    IntelligenceBriefingRequest,
)
from app.repositories.agent_runs import AgentRunRepository
from app.schemas.branding_identity import (
    BrandingIdentityReport,
    BrandingIdentityRequest,
)
from app.schemas.evidence import AgentRunRecord
from app.schemas.rag_assistant import RagAssistantReport, RagAssistantRequest
from app.schemas.research_intelligence import (
    ResearchAgentStatus,
    ResearchIntelligenceReport,
    ResearchIntelligenceRequest,
)
from app.schemas.social_intelligence import (
    SocialIntelligenceReport,
    SocialIntelligenceRequest,
)
from app.schemas.startup_validation import (
    StartupValidationReport,
    StartupValidationRequest,
    ValidationAgentStatus,
)
from app.services.intelligence_service import (
    IntelligenceService,
    get_default_intelligence_service,
)

router = APIRouter(prefix="/agents", tags=["Intelligence Agents"])
ReportT = TypeVar("ReportT", bound=BaseModel)


def get_intelligence_service() -> IntelligenceService:
    """FastAPI dependency returning the shared IntelligenceService instance."""
    return get_default_intelligence_service()


def get_agent_run_repository() -> AgentRunRepository:
    """Return the repository for persisted project agent runs."""
    return AgentRunRepository(get_settings().agent_runs_db_path)


async def _run_and_persist(
    *,
    project_id: str | None,
    agent_id: str,
    execute: Callable[[], Awaitable[ReportT]],
    repository: AgentRunRepository,
) -> ReportT:
    run_id = repository.start_run(project_id, agent_id)
    try:
        report = await execute()
        metadata = getattr(report, "metadata", None)
        if isinstance(metadata, BaseModel):
            report = report.model_copy(
                update={
                    "metadata": metadata.model_copy(
                        update={"run_id": run_id, "output_schema_version": 1}
                    )
                }
            )
        persisted_report = report.model_copy(
            update={"run_id": run_id, "output_schema_version": 1}
        )
        repository.complete_run(
            run_id,
            persisted_report.model_dump(mode="json"),
            schema_version=1,
        )
        return persisted_report
    except Exception as exc:
        repository.fail_run(run_id, type(exc).__name__)
        raise HTTPException(
            status_code=500,
            detail={
                "message": "Agent execution failed.",
                "run_id": run_id,
                "error_type": type(exc).__name__,
            },
        ) from exc


@router.get("/projects/{project_id}/runs", response_model=list[AgentRunRecord])
async def list_project_agent_runs(
    project_id: str,
    limit: int = Query(default=50, ge=1, le=100),
    repository: AgentRunRepository = Depends(get_agent_run_repository),
) -> list[AgentRunRecord]:
    """List recent agent runs and their persisted results for one project."""
    return repository.list_project_runs(project_id, limit=limit)


@router.get("/capabilities")
async def get_agent_capabilities(
    service: IntelligenceService = Depends(get_intelligence_service),
) -> dict[str, dict[str, object]]:
    """List capabilities for Research (12), Social (9), Validation (7), and RAG (7)."""
    return service.list_capabilities()


@router.get("/research/status", response_model=ResearchAgentStatus)
async def get_research_agent_status() -> ResearchAgentStatus:
    """Status of Aarav (Research & Intelligence): capabilities, focus/depth
    modes, and provider configuration as booleans only — never secret values.
    """
    settings = get_settings()
    from app.tools.search_providers import SearchProviderLayer
    layer_status = SearchProviderLayer(settings).provider_status()
    providers = {
        **layer_status["keyed"],
        **layer_status["free"],
        "ieee": bool(settings.ieee_api_key),
        "serpapi": bool(settings.serpapi_key),
    }
    return ResearchAgentStatus(
        llm_provider_configured=any(
            bool(key)
            for key in (
                settings.openrouter_api_key,
                settings.openai_api_key,
                settings.gemini_api_key,
                settings.anthropic_api_key,
            )
        ),
        search_provider_configured=True,  # free providers always available
        providers=providers,
    )


@router.post(
    "/research-intelligence/run",
    response_model=ResearchIntelligenceReport,
)
async def run_research_intelligence(
    request: ResearchIntelligenceRequest,
    service: IntelligenceService = Depends(get_intelligence_service),
    repository: AgentRunRepository = Depends(get_agent_run_repository),
) -> ResearchIntelligenceReport:
    """Run the Research & Market Intelligence specialist agent."""
    return await _run_and_persist(
        project_id=request.project_id,
        agent_id="research_market_intelligence",
        execute=lambda: service.run_research_intelligence(request),
        repository=repository,
    )


@router.post(
    "/social-intelligence/run",
    response_model=SocialIntelligenceReport,
)
async def run_social_intelligence(
    request: SocialIntelligenceRequest,
    service: IntelligenceService = Depends(get_intelligence_service),
    repository: AgentRunRepository = Depends(get_agent_run_repository),
) -> SocialIntelligenceReport:
    """Run the Social Intelligence specialist agent."""
    return await _run_and_persist(
        project_id=request.project_id,
        agent_id="social_intelligence",
        execute=lambda: service.run_social_intelligence(request),
        repository=repository,
    )


@router.get("/validation/status", response_model=ValidationAgentStatus)
async def get_validation_agent_status() -> ValidationAgentStatus:
    """Status of Meera (Validation & Strategy) — booleans only, no secrets."""
    st = get_settings()
    return ValidationAgentStatus(llm_provider_configured=any(bool(k) for k in (
        st.openrouter_api_key, st.openai_api_key, st.gemini_api_key, st.anthropic_api_key)))


@router.post(
    "/startup-validation/run",
    response_model=StartupValidationReport,
)
async def run_startup_validation(
    request: StartupValidationRequest,
    service: IntelligenceService = Depends(get_intelligence_service),
    repository: AgentRunRepository = Depends(get_agent_run_repository),
) -> StartupValidationReport:
    """Run the Startup Validation specialist agent."""
    return await _run_and_persist(
        project_id=request.project_id,
        agent_id="startup_validation",
        execute=lambda: service.run_startup_validation(request),
        repository=repository,
    )


@router.post(
    "/branding-identity/run",
    response_model=BrandingIdentityReport,
)
async def run_branding_identity(
    request: BrandingIdentityRequest,
    service: IntelligenceService = Depends(get_intelligence_service),
    repository: AgentRunRepository = Depends(get_agent_run_repository),
) -> BrandingIdentityReport:
    """Run the Branding & Identity specialist agent."""
    return await _run_and_persist(
        project_id=request.project_id,
        agent_id="branding_identity",
        execute=lambda: service.run_branding_identity(request),
        repository=repository,
    )


@router.post(
    "/rag-assistant/run",
    response_model=RagAssistantReport,
)
async def run_rag_assistant(
    request: RagAssistantRequest,
    service: IntelligenceService = Depends(get_intelligence_service),
    repository: AgentRunRepository = Depends(get_agent_run_repository),
) -> RagAssistantReport:
    """Run the AI Research Assistant / RAG specialist agent."""
    return await _run_and_persist(
        project_id=request.project_id,
        agent_id="ai_research_assistant_rag",
        execute=lambda: service.run_rag_assistant(request),
        repository=repository,
    )


@router.post(
    "/intelligence-briefing/run",
    response_model=IntelligenceBriefingReport,
)
async def run_intelligence_briefing(
    request: IntelligenceBriefingRequest,
    service: IntelligenceService = Depends(get_intelligence_service),
    repository: AgentRunRepository = Depends(get_agent_run_repository),
) -> IntelligenceBriefingReport:
    """Run Research & Social Intelligence agents concurrently."""
    return await _run_and_persist(
        project_id=request.project_id,
        agent_id="intelligence_briefing",
        execute=lambda: service.run_briefing(request),
        repository=repository,
    )


@router.post(
    "/full-validation-workflow/run",
    response_model=FullValidationWorkflowReport,
)
async def run_full_validation_workflow(
    request: FullValidationWorkflowRequest,
    service: IntelligenceService = Depends(get_intelligence_service),
    repository: AgentRunRepository = Depends(get_agent_run_repository),
) -> FullValidationWorkflowReport:
    """Run Research + Social Intelligence followed by Startup Validation."""
    return await _run_and_persist(
        project_id=request.project_id,
        agent_id="full_validation_workflow",
        execute=lambda: service.run_full_validation(request),
        repository=repository,
    )
