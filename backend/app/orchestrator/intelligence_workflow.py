import asyncio
from pydantic import BaseModel, Field

from app.agents.research_intelligence import ResearchIntelligenceAgent
from app.agents.social_intelligence import SocialIntelligenceAgent
from app.agents.startup_validation import StartupValidationAgent
from app.schemas.research_intelligence import (
    ResearchIntelligenceReport,
    ResearchIntelligenceRequest,
    TamSamSomInputs,
)
from app.schemas.social_intelligence import (
    SentimentLabel,
    SocialIntelligenceReport,
    SocialIntelligenceRequest,
)
from app.schemas.startup_validation import (
    StartupStage,
    StartupValidationReport,
    StartupValidationRequest,
    TractionSignals,
)


class IntelligenceBriefingRequest(BaseModel):
    """Combined request running Research & Market + Social Intelligence in parallel."""

    project_id: str | None = None
    startup_idea: str = Field(..., min_length=3)
    target_market: str = Field(..., min_length=2)
    target_customer: str | None = None
    geography: str = "Global"
    competitors: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    subreddits: list[str] = Field(default_factory=list)
    linkedin_companies: list[str] = Field(default_factory=list)
    facebook_groups: list[str] = Field(default_factory=list)
    tam_inputs: TamSamSomInputs | None = None
    lookback_days: int = Field(default=30, ge=1, le=365)


class IntelligenceBriefingReport(BaseModel):
    """Unified founder briefing merging market research and social signals."""

    run_id: str | None = None
    output_schema_version: int = 1
    project_id: str | None = None
    research_intelligence: ResearchIntelligenceReport
    social_intelligence: SocialIntelligenceReport
    cross_signal_pain_points: list[str] = Field(default_factory=list)
    total_citations: int = 0
    total_unknowns: int = 0


class FullValidationWorkflowRequest(IntelligenceBriefingRequest):
    """End-to-end PRD journey: Research + Social -> Startup Validation."""

    problem_statement: str | None = None
    proposed_solution: str | None = None
    stage: StartupStage = StartupStage.IDEA
    constraints: list[str] = Field(default_factory=list)
    revenue_model_hypothesis: str | None = None
    unfair_advantage_hypothesis: str | None = None
    pricing_hypothesis_usd: float | None = Field(default=None, gt=0)
    traction: TractionSignals = Field(default_factory=TractionSignals)


class FullValidationWorkflowReport(BaseModel):
    """Complete 3-agent validation output matching PRD Section 6 journey."""

    run_id: str | None = None
    output_schema_version: int = 1
    project_id: str | None = None
    briefing: IntelligenceBriefingReport
    startup_validation: StartupValidationReport


class IntelligenceOrchestrator:
    """Workflow engine coordinating Research, Social, and Startup Validation agents."""

    def __init__(
        self,
        research_agent: ResearchIntelligenceAgent,
        social_agent: SocialIntelligenceAgent,
        validation_agent: StartupValidationAgent | None = None,
    ) -> None:
        self._research_agent = research_agent
        self._social_agent = social_agent
        self._validation_agent = validation_agent or StartupValidationAgent()

    async def run_briefing(
        self, request: IntelligenceBriefingRequest
    ) -> IntelligenceBriefingReport:
        """Run Research & Social agents in parallel and synthesize cross-agent signals."""
        research_req = ResearchIntelligenceRequest(
            project_id=request.project_id,
            startup_idea=request.startup_idea,
            target_market=request.target_market,
            target_customer=request.target_customer,
            geography=request.geography,
            competitors=request.competitors,
            keywords=request.keywords,
            tam_inputs=request.tam_inputs,
        )
        social_req = SocialIntelligenceRequest(
            project_id=request.project_id,
            topic=request.target_market,
            keywords=request.keywords,
            competitors=request.competitors,
            subreddits=request.subreddits,
            linkedin_companies=request.linkedin_companies,
            facebook_groups=request.facebook_groups,
            lookback_days=request.lookback_days,
        )

        research_report, social_report = await asyncio.gather(
            self._research_agent.run(research_req),
            self._social_agent.run(social_req),
        )

        cross_pains: list[str] = [
            p.pain_point[:180] for p in research_report.customer_pain_points[:5]
        ]
        for post in [
            *social_report.reddit_discussions,
            *social_report.hacker_news_discussions,
            *social_report.x_trends,
        ]:
            if post.sentiment == SentimentLabel.NEGATIVE and len(cross_pains) < 10:
                cross_pains.append(
                    f"[{post.platform.value}] {post.title or post.content_excerpt[:140]}"
                )

        unique_citations = {
            c.source_id
            for c in [*research_report.citations, *social_report.citations]
        }

        return IntelligenceBriefingReport(
            project_id=request.project_id,
            research_intelligence=research_report,
            social_intelligence=social_report,
            cross_signal_pain_points=cross_pains,
            total_citations=len(unique_citations),
            total_unknowns=len(research_report.unknowns) + len(social_report.unknowns),
        )

    async def run_full_validation(
        self, request: FullValidationWorkflowRequest
    ) -> FullValidationWorkflowReport:
        """Execute Phase 1 (Research + Social) then Phase 2 (Startup Validation)."""
        briefing = await self.run_briefing(request)
        validation_req = StartupValidationRequest(
            project_id=request.project_id,
            startup_idea=request.startup_idea,
            problem_statement=request.problem_statement,
            proposed_solution=request.proposed_solution,
            target_customer=request.target_customer,
            geography=request.geography,
            stage=request.stage,
            constraints=request.constraints,
            revenue_model_hypothesis=request.revenue_model_hypothesis,
            unfair_advantage_hypothesis=request.unfair_advantage_hypothesis,
            pricing_hypothesis_usd=request.pricing_hypothesis_usd,
            traction=request.traction,
            research_report=briefing.research_intelligence,
            social_report=briefing.social_intelligence,
        )
        validation_report = await self._validation_agent.run(validation_req)
        return FullValidationWorkflowReport(
            project_id=request.project_id,
            briefing=briefing,
            startup_validation=validation_report,
        )
