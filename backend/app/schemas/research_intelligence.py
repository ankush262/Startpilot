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


class ResearchFocus(str, Enum):
    """Which slice of Aarav's research a run should concentrate on."""

    FULL = "full"
    MARKET = "market"
    COMPETITORS = "competitors"
    CUSTOMER = "customer"
    TRENDS = "trends"


class ResearchDepth(str, Enum):
    """How many results per source a run should pull."""

    QUICK = "quick"
    STANDARD = "standard"
    DEEP = "deep"


# Capabilities each focus mode runs. ``full`` is every capability; a narrower
# focus intersects with the requested capabilities (see
# ``ResearchIntelligenceRequest.effective_capabilities``).
FOCUS_CAPABILITIES: dict[ResearchFocus, tuple[ResearchCapability, ...]] = {
    ResearchFocus.FULL: tuple(ResearchCapability),
    ResearchFocus.MARKET: (
        ResearchCapability.MARKET_TRENDS,
        ResearchCapability.TAM_SAM_SOM,
        ResearchCapability.INDUSTRY_REPORTS,
        ResearchCapability.SWOT,
        ResearchCapability.GAP_ANALYSIS,
        ResearchCapability.OPPORTUNITY_DETECTION,
        ResearchCapability.LATEST_NEWS_AGGREGATION,
    ),
    ResearchFocus.COMPETITORS: (
        ResearchCapability.COMPETITOR_ANALYSIS,
        ResearchCapability.EXISTING_SOLUTION_ANALYSIS,
        ResearchCapability.GAP_ANALYSIS,
        ResearchCapability.SWOT,
        ResearchCapability.STARTUP_FAILURE_RESEARCH,
    ),
    ResearchFocus.CUSTOMER: (
        ResearchCapability.CUSTOMER_PAIN_POINTS,
        ResearchCapability.EXISTING_SOLUTION_ANALYSIS,
        ResearchCapability.GAP_ANALYSIS,
        ResearchCapability.OPPORTUNITY_DETECTION,
    ),
    ResearchFocus.TRENDS: (
        ResearchCapability.MARKET_TRENDS,
        ResearchCapability.EMERGING_TECHNOLOGY_TRACKING,
        ResearchCapability.LATEST_NEWS_AGGREGATION,
        ResearchCapability.BLOG_ARTICLE_DISCOVERY,
        ResearchCapability.RESEARCH_PAPER_DISCOVERY,
        ResearchCapability.INDUSTRY_REPORTS,
    ),
}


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
    # Optional startup-profile fields; when present they sharpen every search
    # query (see ResearchIntelligenceAgent._build_search_context).
    problem: str | None = None
    solution: str | None = None
    sector: str | None = None
    stage: str | None = None
    revenue_model: str | None = None
    focus: ResearchFocus = ResearchFocus.FULL
    depth: ResearchDepth = ResearchDepth.STANDARD
    competitors: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    capabilities: list[ResearchCapability] = Field(
        default_factory=lambda: list(ResearchCapability)
    )
    tam_inputs: TamSamSomInputs | None = None
    max_results_per_source: int = Field(default=8, ge=1, le=20)

    def effective_capabilities(self) -> list[ResearchCapability]:
        """Capabilities this run actually executes, in canonical order.

        Backward compatible: ``focus=full`` (the default) runs exactly the
        requested capabilities, as before. A narrower focus restricts the
        requested set to that focus's capabilities; if that intersection is
        empty (explicit capabilities all outside the focus), the focus set
        itself runs so the run is never silently empty.
        """
        requested = set(self.capabilities)
        if self.focus is ResearchFocus.FULL:
            selected = requested
        else:
            selected = requested & set(FOCUS_CAPABILITIES[self.focus])
            if not selected:
                selected = set(FOCUS_CAPABILITIES[self.focus])
        return [cap for cap in ResearchCapability if cap in selected]

    @property
    def effective_max_results_per_source(self) -> int:
        """Per-source result cap after applying ``depth``.

        ``standard`` keeps the caller's ``max_results_per_source`` (default 8,
        unchanged from before); ``quick`` caps it at 3 and ``deep`` raises it
        to at least 15 (never above the schema maximum of 20).
        """
        if self.depth is ResearchDepth.QUICK:
            return min(3, self.max_results_per_source)
        if self.depth is ResearchDepth.DEEP:
            return min(20, max(15, self.max_results_per_source))
        return self.max_results_per_source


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
    focus: ResearchFocus = ResearchFocus.FULL
    depth: ResearchDepth = ResearchDepth.STANDARD
    # Deterministic digest of the structured findings below: counts and the
    # top opportunity/trend/pain point when present, with estimates and
    # unknowns labelled as such. Never introduces facts of its own.
    executive_summary: str = ""
    # 0-1, derived only from citation count vs. weighted unknowns (see
    # ResearchIntelligenceAgent._confidence). 0 when nothing was cited.
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    next_research_actions: list[str] = Field(default_factory=list)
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


class ResearchAgentStatus(BaseModel):
    """Public status of Aarav, the Research & Intelligence teammate.

    Provider fields are configured/not-configured booleans only; secret
    values are never included.
    """

    teammate: str = "Aarav"
    role: str = "Research & Intelligence"
    agent_id: str = "research_market_intelligence"
    status: str = "available"
    capabilities: list[str] = Field(
        default_factory=lambda: [cap.value for cap in ResearchCapability]
    )
    capability_count: int = len(ResearchCapability)
    focus_modes: dict[str, list[str]] = Field(
        default_factory=lambda: {
            focus.value: [cap.value for cap in caps]
            for focus, caps in FOCUS_CAPABILITIES.items()
        }
    )
    depth_modes: list[str] = Field(
        default_factory=lambda: [depth.value for depth in ResearchDepth]
    )
    llm_provider_configured: bool = False
    llm_required: bool = False
    search_provider_configured: bool = False
    free_search_fallback_available: bool = True
    providers: dict[str, bool] = Field(default_factory=dict)
    evidence_policy: str = (
        "Every finding is tied to a citation where a source was retrieved; "
        "anything not retrieved is reported as an explicit unknown with a "
        "suggested experiment, and market sizing is labelled an estimate "
        "built only from supplied assumptions — figures are never invented."
    )
    note: str = (
        "Aarav runs over the search provider layer: keyed Serper/Tavily/"
        "Brave/Google Programmable Search when configured, always augmented "
        "by free Google News RSS, Bing RSS, DuckDuckGo, Reddit and Hacker "
        "News — no search key required."
    )
