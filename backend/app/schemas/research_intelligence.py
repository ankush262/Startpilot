from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field

from app.schemas.evidence import (
    AgentRunMetadata,
    EvidenceGap,
    EvidenceItem,
    SourceCitation,
    SourceConflict,
)


class ResearchCapability(str, Enum):
    """All 14 capabilities of the Research & Market Intelligence agent."""

    COMPETITOR_ANALYSIS = "competitor_analysis"
    EXISTING_SOLUTION_ANALYSIS = "existing_solution_analysis"
    RESEARCH_PAPER_DISCOVERY = "research_paper_discovery"
    LATEST_NEWS_AGGREGATION = "latest_news_aggregation"
    MARKET_TRENDS = "market_trends"
    TAM_SAM_SOM = "tam_sam_som"
    INDUSTRY_REPORTS = "industry_reports"
    SWOT = "swot"
    GAP_ANALYSIS = "gap_analysis"
    CUSTOMER_PAIN_POINTS = "customer_pain_points"
    EMERGING_TECHNOLOGY_TRACKING = "emerging_technology_tracking"
    OPPORTUNITY_DETECTION = "opportunity_detection"
    STARTUP_FAILURE_RESEARCH = "startup_failure_research"
    BLOG_ARTICLE_DISCOVERY = "blog_article_discovery"


class TamSamSomInputs(BaseModel):
    """Explicit assumptions for deterministic TAM/SAM/SOM calculation."""

    total_target_customers: int | None = Field(default=None, ge=1)
    annual_acv_usd: float | None = Field(default=None, gt=0)
    serviceable_share: float = Field(default=0.25, gt=0.0, le=1.0)
    obtainable_share: float = Field(default=0.05, gt=0.0, le=1.0)
    top_down_tam_usd: float | None = Field(default=None, gt=0)


class ResearchIntelligenceRequest(BaseModel):
    """Input contract for the Research & Market Intelligence agent."""

    project_id: str | None = None
    startup_idea: str = Field(..., min_length=3)
    target_market: str = Field(..., min_length=2)
    target_customer: str | None = None
    geography: str = "Global"
    competitors: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    capabilities: list[ResearchCapability] = Field(
        default_factory=lambda: list(ResearchCapability)
    )
    tam_inputs: TamSamSomInputs | None = None
    max_results_per_source: int = Field(default=8, ge=1, le=20)


class CompetitorCandidate(BaseModel):
    """Unverified potential competitor or alternative discovered from web search."""

    name: str
    publisher: str | None = None
    summary: str
    url: str | None = None
    citation_id: str


class CompetitorProfile(BaseModel):
    """Structured competitor intelligence covering all 5 required facets."""

    name: str
    website: str | None = None
    history: str | None = None
    products: list[str] = Field(default_factory=list)
    funding_summary: str | None = None
    target_customers: str | None = None
    future_plans: str | None = None
    strengths: list[str] = Field(default_factory=list)
    weaknesses: list[str] = Field(default_factory=list)
    citation_ids: list[str] = Field(default_factory=list)
    evidence_gaps: list[str] = Field(default_factory=list)


class ExistingSolutionItem(BaseModel):
    """Analysis of current alternatives and status-quo workarounds."""

    name: str
    category: str
    how_users_solve_today: str
    limitations: list[str] = Field(default_factory=list)
    switching_cost: str = "unknown"
    citation_ids: list[str] = Field(default_factory=list)


class ResearchPaper(BaseModel):
    """Academic or technical paper discovered from IEEE, arXiv, or Google Scholar."""

    title: str
    authors: list[str] = Field(default_factory=list)
    source: str  # IEEE | arXiv | Google Scholar
    published_at: datetime | None = None
    abstract_summary: str
    relevance_to_idea: str
    url: str | None = None
    citation_id: str


class NewsArticle(BaseModel):
    """News item keeping raw source content separate from AI interpretation."""

    title: str
    publisher: str | None = None
    published_at: datetime | None = None
    source_content: str
    interpretation: str
    url: str | None = None
    citation_id: str


class StartupFailureEvidence(BaseModel):
    """Search-result lead about startup shutdowns, failures, or postmortems."""

    title: str
    publisher: str | None = None
    published_at: datetime | None = None
    summary: str
    url: str | None = None
    citation_id: str


class BlogArticle(BaseModel):
    """Public blog or editorial article discovered through web search."""

    title: str
    publisher: str | None = None
    published_at: datetime | None = None
    summary: str
    url: str | None = None
    citation_id: str


class MarketTrend(BaseModel):
    """Observed market direction with drivers and confidence."""

    trend: str
    direction: str  # accelerating | emerging | plateauing | declining
    drivers: list[str] = Field(default_factory=list)
    time_horizon: str = "12-24 months"
    confidence: float = Field(default=0.6, ge=0.0, le=1.0)
    citation_ids: list[str] = Field(default_factory=list)


class MarketTierEstimate(BaseModel):
    """Single TAM, SAM, or SOM tier calculation."""

    value_usd: float | None = None
    methodology: str
    formula: str
    assumptions: list[str] = Field(default_factory=list)
    citation_ids: list[str] = Field(default_factory=list)


class MarketSizingEstimate(BaseModel):
    """Explicit, assumption-backed TAM/SAM/SOM breakdown."""

    tam: MarketTierEstimate
    sam: MarketTierEstimate
    som: MarketTierEstimate
    is_estimate: bool = True
    methodology_notes: str


class IndustryReportSummary(BaseModel):
    """Synthesized industry report record."""

    title: str
    publisher: str | None = None
    published_at: datetime | None = None
    key_takeaways: list[str] = Field(default_factory=list)
    url: str | None = None
    citation_id: str


class SWOTEntry(BaseModel):
    """Single SWOT bullet linked to evidence."""

    point: str
    rationale: str
    citation_ids: list[str] = Field(default_factory=list)


class SWOTAnalysis(BaseModel):
    """Evidence-backed SWOT matrix for the startup idea."""

    strengths: list[SWOTEntry] = Field(default_factory=list)
    weaknesses: list[SWOTEntry] = Field(default_factory=list)
    opportunities: list[SWOTEntry] = Field(default_factory=list)
    threats: list[SWOTEntry] = Field(default_factory=list)


class GapAnalysisItem(BaseModel):
    """Market or capability gap between current offerings and customer needs."""

    gap_area: str
    current_market_state: str
    desired_state: str
    severity: str = "medium"
    citation_ids: list[str] = Field(default_factory=list)


class CustomerPainPoint(BaseModel):
    """Customer friction signal extracted from market and research evidence."""

    segment: str
    pain_point: str
    frequency_signal: str = "moderate"
    severity: str = "medium"
    current_workaround: str | None = None
    citation_ids: list[str] = Field(default_factory=list)


class EmergingTechSignal(BaseModel):
    """Tracked emerging technology relevant to the startup domain."""

    technology: str
    maturity_level: str  # experimental | early_adoption | mainstream
    adoption_signal: str
    startup_implication: str
    citation_ids: list[str] = Field(default_factory=list)


class OpportunitySignal(BaseModel):
    """Actionable startup opportunity derived from gaps, trends, and pain points."""

    title: str
    description: str
    target_segment: str
    why_now: str
    supporting_citation_ids: list[str] = Field(default_factory=list)
    recommended_experiment: str


class ResearchIntelligenceReport(BaseModel):
    """Complete structured output from the Research & Market Intelligence agent."""

    run_id: str | None = None
    output_schema_version: int = 1
    project_id: str | None = None
    startup_idea: str
    target_market: str
    geography: str
    competitor_candidates: list[CompetitorCandidate] = Field(default_factory=list)
    competitor_discovery_query: str | None = None
    competitor_analysis: list[CompetitorProfile] = Field(default_factory=list)
    existing_solutions: list[ExistingSolutionItem] = Field(default_factory=list)
    research_papers: list[ResearchPaper] = Field(default_factory=list)
    latest_news: list[NewsArticle] = Field(default_factory=list)
    blog_articles: list[BlogArticle] = Field(default_factory=list)
    blog_search_query: str | None = None
    startup_failure_evidence: list[StartupFailureEvidence] = Field(default_factory=list)
    startup_failure_query: str | None = None
    market_trends: list[MarketTrend] = Field(default_factory=list)
    tam_sam_som: MarketSizingEstimate | None = None
    industry_reports: list[IndustryReportSummary] = Field(default_factory=list)
    swot: SWOTAnalysis | None = None
    gap_analysis: list[GapAnalysisItem] = Field(default_factory=list)
    customer_pain_points: list[CustomerPainPoint] = Field(default_factory=list)
    emerging_technologies: list[EmergingTechSignal] = Field(default_factory=list)
    opportunities: list[OpportunitySignal] = Field(default_factory=list)
    citations: list[SourceCitation] = Field(default_factory=list)
    evidence_items: list[EvidenceItem] = Field(default_factory=list)
    conflicts: list[SourceConflict] = Field(default_factory=list)
    unknowns: list[EvidenceGap] = Field(default_factory=list)
    metadata: AgentRunMetadata
