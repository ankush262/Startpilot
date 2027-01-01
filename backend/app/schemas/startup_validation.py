from enum import Enum
from uuid import uuid4
from pydantic import BaseModel, Field

from app.schemas.evidence import (
    AgentRunMetadata,
    EvidenceGap,
    EvidenceItem,
    SourceCitation,
    SourceConflict,
)
from app.schemas.research_intelligence import ResearchIntelligenceReport
from app.schemas.social_intelligence import SocialIntelligenceReport


class ValidationCapability(str, Enum):
    """All 7 capabilities of the Startup Validation agent."""

    AI_IDEA_VALIDATION = "ai_idea_validation"
    LEAN_CANVAS = "lean_canvas"
    BUSINESS_MODEL_CANVAS = "business_model_canvas"
    CUSTOMER_PERSONAS = "customer_personas"
    PROBLEM_SOLUTION_FIT = "problem_solution_fit"
    PRODUCT_MARKET_FIT_SCORE = "product_market_fit_score"
    AI_FEEDBACK_RECOMMENDATIONS = "ai_feedback_recommendations"


class StartupStage(str, Enum):
    """Founder project maturity stage (FR-002 / FR-010)."""

    IDEA = "idea"
    PROTOTYPE = "prototype"
    MVP = "mvp"
    EARLY_REVENUE = "early_revenue"


class TractionSignals(BaseModel):
    """Founder-reported validation traction (never fabricated by the agent)."""

    customer_interviews_count: int = Field(default=0, ge=0)
    waitlist_or_loi_count: int = Field(default=0, ge=0)
    active_pilot_users: int = Field(default=0, ge=0)
    paying_customers: int = Field(default=0, ge=0)
    monthly_retention_pct: float | None = Field(default=None, ge=0.0, le=100.0)


class StartupValidationRequest(BaseModel):
    """Input contract for the Startup Validation specialist agent (FR-010..FR-017)."""

    project_id: str | None = None
    assessment_id: str | None = None
    previous_assessment_id: str | None = None
    revision: int = Field(default=1, ge=1)

    startup_idea: str = Field(..., min_length=3)
    problem_statement: str | None = None
    proposed_solution: str | None = None
    target_customer: str | None = None
    geography: str = "Global"
    stage: StartupStage = StartupStage.IDEA
    constraints: list[str] = Field(default_factory=list)
    revenue_model_hypothesis: str | None = None
    unfair_advantage_hypothesis: str | None = None
    pricing_hypothesis_usd: float | None = Field(default=None, gt=0)
    traction: TractionSignals = Field(default_factory=TractionSignals)

    capabilities: list[ValidationCapability] = Field(
        default_factory=lambda: list(ValidationCapability)
    )
    research_report: ResearchIntelligenceReport | None = None
    social_report: SocialIntelligenceReport | None = None


class ClarifyingQuestion(BaseModel):
    """Targeted question for essential missing founder context (FR-011)."""

    field: str
    question: str
    why_it_matters: str
    priority: str = "high"


class IdeaValidationSummary(BaseModel):
    """Structured idea validation outcome separating facts, assumptions, and unknowns."""

    verdict: str  # early_hypothesis | promising_needs_validation | strong_evidence | high_risk
    executive_summary: str
    strengths: list[str] = Field(default_factory=list)
    key_risks: list[str] = Field(default_factory=list)
    clarifying_questions: list[ClarifyingQuestion] = Field(default_factory=list)
    verified_facts: list[str] = Field(default_factory=list)
    key_assumptions: list[str] = Field(default_factory=list)
    testable_hypotheses: list[str] = Field(default_factory=list)
    critical_unknowns: list[str] = Field(default_factory=list)


class CanvasSection(BaseModel):
    """Editable canvas block with explicit validation state (FR-030)."""

    items: list[str] = Field(default_factory=list)
    status: str = "hypothesis"  # validated | partial_evidence | hypothesis | unknown
    citation_ids: list[str] = Field(default_factory=list)


class LeanCanvas(BaseModel):
    """9-block Lean Canvas tailored for early-stage startup validation."""

    problem: CanvasSection
    solution: CanvasSection
    key_metrics: CanvasSection
    unique_value_proposition: CanvasSection
    unfair_advantage: CanvasSection
    channels: CanvasSection
    customer_segments: CanvasSection
    cost_structure: CanvasSection
    revenue_streams: CanvasSection


class BusinessModelCanvas(BaseModel):
    """9-block Business Model Canvas for operational and commercial structure."""

    key_partners: CanvasSection
    key_activities: CanvasSection
    key_resources: CanvasSection
    value_propositions: CanvasSection
    customer_relationships: CanvasSection
    channels: CanvasSection
    customer_segments: CanvasSection
    cost_structure: CanvasSection
    revenue_streams: CanvasSection


class CustomerPersona(BaseModel):
    """Structured ICP / buyer persona profile."""

    persona_name: str
    segment: str
    profile_summary: str
    jobs_to_be_done: list[str] = Field(default_factory=list)
    pain_points: list[str] = Field(default_factory=list)
    current_alternatives: list[str] = Field(default_factory=list)
    buying_triggers: list[str] = Field(default_factory=list)
    willingness_to_pay_hypothesis: str
    preferred_channels: list[str] = Field(default_factory=list)
    evidence_status: str = "hypothesis"
    citation_ids: list[str] = Field(default_factory=list)


class ProblemSolutionFitAssessment(BaseModel):
    """Evaluation of how well the proposed solution addresses verified customer pains."""

    fit_score: float = Field(ge=0.0, le=100.0)
    fit_level: str  # unverified | weak | emerging | strong
    core_problem: str
    proposed_value_proposition: str
    addressed_pain_points: list[str] = Field(default_factory=list)
    unaddressed_gaps: list[str] = Field(default_factory=list)
    rationale: str
    citation_ids: list[str] = Field(default_factory=list)


class ScoreCriterion(BaseModel):
    """Visible scoring criterion for explainable readiness/PMF scoring (FR-016)."""

    name: str
    weight: float = Field(gt=0.0, le=1.0)
    score: float = Field(ge=0.0, le=100.0)
    weighted_contribution: float = Field(ge=0.0, le=100.0)
    evidence_basis: str
    limitation: str


class ProductMarketFitScore(BaseModel):
    """Explainable 0-100 score; explicitly marked as non-predictive (FR-016)."""

    overall_score: float = Field(ge=0.0, le=100.0)
    readiness_band: str  # pre_validation | problem_discovery | solution_validation | early_pmf | strong_pmf
    criteria: list[ScoreCriterion] = Field(default_factory=list)
    is_guarantee: bool = False
    disclaimer: str = (
        "Explainable heuristic score based on available evidence and founder-reported traction; "
        "this score is not a guarantee of startup or market success."
    )


class ValidationExperiment(BaseModel):
    """Concrete experiment designed to test an unverified assumption."""

    hypothesis: str
    experiment_design: str
    success_metric: str
    pass_threshold: str
    estimated_effort: str = "1-2 weeks"


class FounderRecommendation(BaseModel):
    """Prioritized recommendation linked to evidence gaps or risks."""

    priority: str  # P0 | P1 | P2
    category: str
    title: str
    action: str
    rationale: str
    experiment: ValidationExperiment | None = None


class StartupValidationReport(BaseModel):
    """Complete structured output from the Startup Validation agent."""

    run_id: str | None = None
    output_schema_version: int = 1
    project_id: str | None = None
    assessment_id: str = Field(default_factory=lambda: f"val_{uuid4().hex[:10]}")
    previous_assessment_id: str | None = None
    revision: int = 1
    startup_idea: str

    idea_validation: IdeaValidationSummary | None = None
    lean_canvas: LeanCanvas | None = None
    business_model_canvas: BusinessModelCanvas | None = None
    customer_personas: list[CustomerPersona] = Field(default_factory=list)
    problem_solution_fit: ProblemSolutionFitAssessment | None = None
    product_market_fit_score: ProductMarketFitScore | None = None
    recommendations: list[FounderRecommendation] = Field(default_factory=list)

    citations: list[SourceCitation] = Field(default_factory=list)
    evidence_items: list[EvidenceItem] = Field(default_factory=list)
    conflicts: list[SourceConflict] = Field(default_factory=list)
    unknowns: list[EvidenceGap] = Field(default_factory=list)
    metadata: AgentRunMetadata
