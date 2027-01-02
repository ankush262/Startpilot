from datetime import datetime, timezone
from enum import Enum
from typing import Any, Literal
from pydantic import BaseModel, Field


class ClaimCategory(str, Enum):
    """Epistemic classification aligned with the AI Cofounder evidence loop."""

    FACT = "fact"
    ASSUMPTION = "assumption"
    HYPOTHESIS = "hypothesis"
    CONFLICT = "conflict"
    UNKNOWN = "unknown"


class SourceType(str, Enum):
    """Supported provenance types for citations."""

    COMPETITOR_SITE = "competitor_site"
    RESEARCH_PAPER = "research_paper"
    NEWS = "news"
    INDUSTRY_REPORT = "industry_report"
    SOCIAL_POST = "social_post"
    COMMUNITY_THREAD = "community_thread"
    VIDEO = "video"
    WEB_SEARCH = "web_search"
    KNOWLEDGE_BASE = "knowledge_base"
    SYNTHESIS = "synthesis"


class SourceCitation(BaseModel):
    """Traceable source reference for a claim or finding."""

    source_id: str
    title: str
    url: str | None = None
    source_type: SourceType
    publisher: str | None = None
    author: str | None = None
    published_at: datetime | None = None
    retrieved_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    jurisdiction: str | None = None
    snippet: str | None = None
    confidence: float = Field(default=0.7, ge=0.0, le=1.0)


class EvidenceItem(BaseModel):
    """Classified claim linked to supporting citations."""

    id: str
    statement: str
    category: ClaimCategory
    confidence: float = Field(default=0.5, ge=0.0, le=1.0)
    citation_ids: list[str] = Field(default_factory=list)
    notes: str | None = None
    is_stale: bool = False


class EvidenceGap(BaseModel):
    """Explicit unknown or missing evidence required for founder decisions."""

    topic: str
    question: str
    impact: str = "medium"
    suggested_experiment: str | None = None


class SourceConflict(BaseModel):
    """Visible conflict between two retrieved claims or sources."""

    topic: str
    claim_a: str
    claim_b: str
    source_ids: list[str] = Field(default_factory=list)
    resolution_note: str | None = None


class AgentRunMetadata(BaseModel):
    """Execution telemetry and capability tracking for an agent run."""

    agent_name: str
    run_id: str | None = None
    output_schema_version: int = 1
    capabilities_executed: list[str] = Field(default_factory=list)
    started_at: datetime
    completed_at: datetime
    duration_ms: int = Field(ge=0)
    warnings: list[str] = Field(default_factory=list)
    provider_status: dict[str, str] = Field(default_factory=dict)
    provider: str = "deterministic"
    model: str | None = None
    generated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    profile_hash: str | None = None
    profile_version: str = "profile-v1"
    sources_count: int = 0
    confidence: float | None = None
    confidence_basis: str = "Model estimate — not a measured probability; verify claims against linked sources."


class AgentRunRecord(BaseModel):
    """Persisted agent execution and its versioned result."""

    run_id: str
    project_id: str | None = None
    agent_id: str
    status: Literal["running", "completed", "failed"]
    started_at: datetime
    completed_at: datetime | None = None
    output_schema_version: int = 1
    result: dict[str, Any] | None = None
    error_type: str | None = None
