from enum import Enum

from pydantic import BaseModel, Field

from app.schemas.evidence import AgentRunMetadata, EvidenceGap, SourceCitation


class BrandingCapability(str, Enum):
    """The six Branding & Identity capabilities listed in the PRD."""

    COMPANY_NAMES = "company_names"
    DOMAIN_AVAILABILITY = "domain_availability"
    TRADEMARK_SEARCH = "trademark_search"
    LOGO_IDEAS = "logo_ideas"
    BRAND_IDENTITY = "brand_identity"
    TAGLINE = "tagline"


class BrandingIdentityRequest(BaseModel):
    """Input contract for the Branding & Identity specialist agent."""

    project_id: str | None = None
    startup_idea: str = Field(..., min_length=3)
    target_customer: str | None = None
    target_market: str | None = None
    geography: str = "Global"
    preferred_name_style: str | None = None
    brand_values: list[str] = Field(default_factory=list)
    capabilities: list[BrandingCapability] = Field(
        default_factory=lambda: list(BrandingCapability)
    )


class CompanyNameIdea(BaseModel):
    name: str
    rationale: str


class DomainSuggestion(BaseModel):
    domain: str
    availability_status: str = "not_checked"
    note: str = (
        "Public web search is not a registrar check; availability remains unverified."
    )


class TrademarkSearchSummary(BaseModel):
    status: str = "not_checked"
    jurisdiction: str
    note: str
    web_search_check_ids: list[str] = Field(default_factory=list)


class BrandSearchResult(BaseModel):
    title: str
    url: str | None = None
    snippet: str | None = None
    publisher: str | None = None
    citation_id: str


class BrandWebSearchCheck(BaseModel):
    check_id: str
    category: str
    candidate: str
    query: str
    provider: str
    status: str
    results: list[BrandSearchResult] = Field(default_factory=list)


class LogoConcept(BaseModel):
    concept_name: str
    visual_direction: str
    rationale: str


class BrandIdentity(BaseModel):
    positioning_statement: str
    brand_personality: list[str] = Field(default_factory=list)
    audience: str
    key_messages: list[str] = Field(default_factory=list)
    visual_direction: str


class BrandingIdentityReport(BaseModel):
    run_id: str | None = None
    output_schema_version: int = 1
    project_id: str | None = None
    company_name_ideas: list[CompanyNameIdea] = Field(default_factory=list)
    domain_suggestions: list[DomainSuggestion] = Field(default_factory=list)
    trademark_search: TrademarkSearchSummary | None = None
    logo_ideas: list[LogoConcept] = Field(default_factory=list)
    brand_identity: BrandIdentity | None = None
    taglines: list[str] = Field(default_factory=list)
    web_search_checks: list[BrandWebSearchCheck] = Field(default_factory=list)
    citations: list[SourceCitation] = Field(default_factory=list)
    unknowns: list[EvidenceGap] = Field(default_factory=list)
    metadata: AgentRunMetadata
