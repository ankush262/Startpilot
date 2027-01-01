from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field

from app.rag.models import KBScope
from app.schemas.evidence import (
    AgentRunMetadata,
    EvidenceGap,
    EvidenceItem,
    SourceCitation,
    SourceConflict,
)


class RagCapability(str, Enum):
    """All 7 capabilities of the AI Research Assistant / RAG agent."""

    CHAT_WITH_RESEARCH_PAPERS = "chat_with_research_papers"
    CHAT_WITH_UPLOADED_PDFS = "chat_with_uploaded_pdfs"
    NEWS_SUMMARIES = "news_summaries"
    STARTUP_KNOWLEDGE_BASE = "startup_knowledge_base"
    COMPETITOR_KNOWLEDGE_BASE = "competitor_knowledge_base"
    AI_REPORTS = "ai_reports"
    CITATIONS = "citations"


class InlineKnowledgeItem(BaseModel):
    """Optional document/artifact payload ingested into project KB before querying."""

    title: str
    text: str
    kb_scope: KBScope = KBScope.STARTUP_KB
    source_url: str | None = None
    publisher: str | None = None
    author: str | None = None
    competitor_name: str | None = None
    published_at: datetime | None = None
    page_number: int = Field(default=1, ge=1)
    approved_for_kb: bool = True


class TextIngestRequest(BaseModel):
    """API request to ingest text/research/news/competitor notes into project KB."""

    project_id: str = Field(..., min_length=1)
    items: list[InlineKnowledgeItem] = Field(..., min_length=1)


class RagAssistantRequest(BaseModel):
    """Input contract for the AI Research Assistant / RAG agent (FR-020..FR-026)."""

    project_id: str = Field(..., min_length=1)
    query: str = Field(..., min_length=2)
    capabilities: list[RagCapability] = Field(
        default_factory=lambda: list(RagCapability)
    )
    competitor_name: str | None = None
    approved_only: bool = True
    top_k: int = Field(default=6, ge=1, le=25)
    inline_knowledge: list[InlineKnowledgeItem] = Field(default_factory=list)


class RetrievedCitationDetail(BaseModel):
    """Detailed source provenance including page & section references (FR-022, FR-024)."""

    citation_id: str
    doc_id: str
    title: str
    kb_scope: KBScope
    file_name: str | None = None
    url: str | None = None
    page_number: int | None = None
    section_heading: str | None = None
    published_at: datetime | None = None
    retrieved_at: datetime
    relevance_score: float = Field(ge=0.0, le=1.0)
    snippet: str
    is_stale: bool = False


class RagChatAnswer(BaseModel):
    """Grounded Q&A answer over a specific knowledge scope."""

    scope_label: str
    answer: str
    grounded_points: list[str] = Field(default_factory=list)
    citation_ids: list[str] = Field(default_factory=list)
    page_references: list[str] = Field(default_factory=list)
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    evidence_gaps: list[str] = Field(default_factory=list)


class NewsPaperSummary(BaseModel):
    """News or paper summary keeping source content distinct from interpretation (FR-025)."""

    title: str
    publisher: str | None = None
    published_at: datetime | None = None
    source_content: str
    interpretation: str
    url_or_file: str | None = None
    citation_id: str
    is_stale: bool = False


class AIResearchReportSection(BaseModel):
    """Single synthesized section of an AI research report."""

    heading: str
    summary: str
    key_findings: list[str] = Field(default_factory=list)
    citation_ids: list[str] = Field(default_factory=list)


class AIResearchReport(BaseModel):
    """Structured multi-section AI report generated from retrieved KB evidence."""

    title: str
    executive_summary: str
    sections: list[AIResearchReportSection] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)


class RagAssistantReport(BaseModel):
    """Complete structured output from the AI Research Assistant / RAG agent."""

    run_id: str | None = None
    output_schema_version: int = 1
    project_id: str
    query: str
    paper_chat_answer: RagChatAnswer | None = None
    pdf_chat_answer: RagChatAnswer | None = None
    news_summaries: list[NewsPaperSummary] = Field(default_factory=list)
    startup_kb_answer: RagChatAnswer | None = None
    competitor_kb_answer: RagChatAnswer | None = None
    ai_report: AIResearchReport | None = None
    source_details: list[RetrievedCitationDetail] = Field(default_factory=list)

    citations: list[SourceCitation] = Field(default_factory=list)
    evidence_items: list[EvidenceItem] = Field(default_factory=list)
    conflicts: list[SourceConflict] = Field(default_factory=list)
    unknowns: list[EvidenceGap] = Field(default_factory=list)
    metadata: AgentRunMetadata
