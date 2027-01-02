# planning.py — Kabir · Planning & Product contracts.
from enum import Enum
from pydantic import BaseModel, Field


class PlanningFocus(str, Enum):
    FULL = "full"; MVP = "mvp"; ROADMAP = "roadmap"
    ARCHITECTURE = "architecture"; SPRINT = "sprint"


class PlanningRequest(BaseModel):
    project_id: str | None = None
    idea_name: str = "StartPilot"
    pitch: str = ""
    problem: str = ""
    solution: str = ""
    customer: str = ""
    sector: str = ""
    stage: str = "idea"
    location: str = "Pune, India"
    revenue_model: str = ""
    built_so_far: str = ""
    team: str = ""
    funding_need: str = ""
    validation_decision: str | None = None
    validation_score: float | None = None
    riskiest_assumption: str | None = None
    research_findings: list[str] = Field(default_factory=list)
    competitor_names: list[str] = Field(default_factory=list)
    focus: PlanningFocus = PlanningFocus.FULL
    team_size: int = Field(default=2, ge=1, le=50)
    timeline_weeks: int = Field(default=12, ge=2, le=52)


class Feature(BaseModel):
    name: str; description: str; priority: str  # must|should|could|wont
    impact: int; effort: int; owner: str = "Kabir"
    acceptance: str = ""


class RoadmapPhase(BaseModel):
    horizon: str; title: str; goal: str
    milestones: list[str] = Field(default_factory=list)
    exit_gate: str = ""


class Sprint(BaseModel):
    week: str; theme: str; tasks: list[str] = Field(default_factory=list)
    demo: str = ""


class BoardTask(BaseModel):
    title: str; column: str  # todo|doing|done
    owner: str = "Founder"; priority: str = "P1"


class Metric(BaseModel):
    name: str; target: str; why: str; cadence: str = "weekly"


class PlanningReport(BaseModel):
    agent: str = "Kabir · Planning & Product"
    idea_name: str
    focus: str
    source: str  # llm+deterministic | deterministic
    product_vision: str
    north_star: str
    mvp_scope: dict[str, list[str]]
    features: list[Feature]
    user_stories: list[str]
    screens: list[str]
    tech_stack: list[str]
    architecture: list[str]
    database_entities: list[str]
    api_list: list[str]
    roadmap: list[RoadmapPhase]
    sprints: list[Sprint]
    task_board: list[BoardTask]
    risks: list[str]
    dependencies: list[str]
    metrics: list[Metric]
    next_actions: list[str]
    unknowns: list[str]
    confidence: float
    provenance: dict = Field(default_factory=dict)
    note: str = "Effort/timeline figures are planning estimates, not commitments. Validate before building beyond MVP."
