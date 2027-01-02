# legal.py — Ananya · Legal & Trademark contracts.
# Informational only: checklists and official-portal pointers, never legal
# advice or representation. Filings always need founder approval.
from enum import Enum
from pydantic import BaseModel, Field


class LegalFocus(str, Enum):
    FULL = "full"; ENTITY = "entity"; TRADEMARK = "trademark"
    COMPLIANCE = "compliance"; CONTRACTS = "contracts"; PRIVACY = "privacy"


class LegalRequest(BaseModel):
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
    focus: LegalFocus = LegalFocus.FULL
    founders: int = Field(default=1, ge=1, le=20)
    sells_food: bool = False
    handles_personal_data: bool = True
    college_project: bool = True


class EntityOption(BaseModel):
    name: str
    best_for: str
    pros: list[str] = Field(default_factory=list)
    cons: list[str] = Field(default_factory=list)
    setup_cost_estimate: str = ""   # labelled estimate, verify on portal
    annual_compliance: str = ""
    liability: str = ""
    fundraising: str = ""


class ChecklistItem(BaseModel):
    step: str
    portal: str
    url: str = ""
    when: str = ""
    note: str = ""


class ComplianceItem(BaseModel):
    item: str
    frequency: str
    portal: str
    url: str = ""
    applies_when: str = ""
    note: str = ""


class ContractItem(BaseModel):
    name: str
    purpose: str
    when: str = ""
    priority: str = "P1"  # P0|P1|P2


class CostItem(BaseModel):
    item: str
    estimate: str
    note: str = ""


class TrademarkPlan(BaseModel):
    name: str
    classes: list[str] = Field(default_factory=list)
    risk_notes: list[str] = Field(default_factory=list)
    search_steps: list[str] = Field(default_factory=list)
    domain_social_checklist: list[str] = Field(default_factory=list)
    status: str = "Not searched yet — run the official IP India search before filing."


class LegalReport(BaseModel):
    agent: str = "Ananya · Legal & Trademark"
    idea_name: str
    focus: str
    source: str  # llm+deterministic | deterministic
    confidence: float
    disclaimer: str
    recommendation: str
    entity_options: list[EntityOption]
    recommended_entity: str
    registration_checklist: list[ChecklistItem]
    trademark: TrademarkPlan
    compliance_calendar: list[ComplianceItem]
    contracts: list[ContractItem]
    ip_ownership: list[str]
    privacy_checklist: list[str]
    costs: list[CostItem]
    risks: list[str]
    next_actions: list[str]
    provenance: dict = Field(default_factory=dict)
    unknowns: list[str]
