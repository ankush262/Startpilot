from datetime import datetime, timezone
from enum import Enum
from pydantic import BaseModel, Field


class KBScope(str, Enum):
    """Knowledge base partitions aligned with AI Research Assistant / RAG capabilities."""

    STARTUP_KB = "startup_kb"
    COMPETITOR_KB = "competitor_kb"
    RESEARCH_PAPER = "research_paper"
    UPLOADED_PDF = "uploaded_pdf"
    NEWS = "news"


class DocumentProcessingStatus(str, Enum):
    """Lifecycle state for uploaded/ingested documents (FR-021)."""

    QUEUED = "queued"
    PROCESSING = "processing"
    INDEXED = "indexed"
    FAILED = "failed"


class PageContent(BaseModel):
    """Normalized page/segment extracted from an uploaded file or text payload."""

    page_number: int = Field(default=1, ge=1)
    text: str


class DocumentChunk(BaseModel):
    """Indexed chunk carrying page, section, date, and project isolation metadata."""

    chunk_id: str
    doc_id: str
    project_id: str
    kb_scope: KBScope
    title: str
    file_name: str | None = None
    source_url: str | None = None
    publisher: str | None = None
    author: str | None = None
    competitor_name: str | None = None
    published_at: datetime | None = None
    retrieved_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    page_number: int | None = None
    section_heading: str | None = None
    text: str
    embedding: list[float] = Field(default_factory=list)


class DocumentRecord(BaseModel):
    """Metadata and indexing status for a document in a project's knowledge base."""

    doc_id: str
    project_id: str
    folder_id: str | None = None
    title: str
    kb_scope: KBScope
    file_name: str | None = None
    source_url: str | None = None
    publisher: str | None = None
    author: str | None = None
    competitor_name: str | None = None
    published_at: datetime | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    status: DocumentProcessingStatus = DocumentProcessingStatus.QUEUED
    page_count: int = 0
    chunk_count: int = 0
    approved_for_kb: bool = True
    error_message: str | None = None


class FolderRecord(BaseModel):
    """Project-scoped folder used to organize uploaded knowledge-base documents."""

    folder_id: str
    project_id: str
    name: str = Field(..., min_length=1, max_length=80)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    document_count: int = 0


class RetrievedChunk(BaseModel):
    """Chunk returned by hybrid lexical + semantic search with score breakdown."""

    chunk: DocumentChunk
    hybrid_score: float = Field(ge=0.0, le=1.0)
    lexical_score: float = Field(ge=0.0, le=1.0)
    semantic_score: float = Field(ge=0.0, le=1.0)
