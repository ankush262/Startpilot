from functools import lru_cache

from app.agents.branding_identity import BrandingIdentityAgent
from app.agents.rag_assistant import RagAssistantAgent
from app.agents.research_intelligence import ResearchIntelligenceAgent
from app.agents.social_intelligence import SocialIntelligenceAgent
from app.agents.startup_validation import StartupValidationAgent
from app.core.config import Settings, get_settings
from app.integrations.llm_provider import DefaultLLMProvider, LLMProvider
from app.orchestrator.intelligence_workflow import (
    FullValidationWorkflowReport,
    FullValidationWorkflowRequest,
    IntelligenceBriefingReport,
    IntelligenceBriefingRequest,
    IntelligenceOrchestrator,
)
from app.rag.embeddings import DefaultEmbeddingProvider
from app.rag.models import DocumentRecord, FolderRecord, KBScope
from app.rag.store import InMemoryHybridKnowledgeStore, KnowledgeStore
from app.schemas.branding_identity import (
    BrandingCapability,
    BrandingIdentityReport,
    BrandingIdentityRequest,
)
from app.schemas.rag_assistant import (
    RagAssistantReport,
    RagAssistantRequest,
    RagCapability,
    TextIngestRequest,
)
from app.schemas.research_intelligence import (
    ResearchCapability,
    ResearchIntelligenceReport,
    ResearchIntelligenceRequest,
)
from app.schemas.social_intelligence import (
    SocialCapability,
    SocialIntelligenceReport,
    SocialIntelligenceRequest,
)
from app.schemas.startup_validation import (
    StartupValidationReport,
    StartupValidationRequest,
    ValidationCapability,
)
from app.tools.research_tools import DefaultResearchDataProvider, ResearchDataProvider
from app.tools.social_tools import DefaultSocialDataProvider, SocialDataProvider


class IntelligenceService:
    """Application service coordinating all 4 specialist agents and project KB."""

    def __init__(
        self,
        settings: Settings | None = None,
        research_provider: ResearchDataProvider | None = None,
        social_provider: SocialDataProvider | None = None,
        llm_provider: LLMProvider | None = None,
        knowledge_store: KnowledgeStore | None = None,
    ) -> None:
        cfg = settings or get_settings()
        llm = llm_provider or DefaultLLMProvider(cfg)
        self.knowledge_store: KnowledgeStore = (
            knowledge_store
            or InMemoryHybridKnowledgeStore(embedder=DefaultEmbeddingProvider(cfg))
        )
        research_data_provider = research_provider or DefaultResearchDataProvider(cfg)
        self.research_agent = ResearchIntelligenceAgent(
            provider=research_data_provider
        )
        self.social_agent = SocialIntelligenceAgent(
            provider=social_provider or DefaultSocialDataProvider(cfg)
        )
        self.validation_agent = StartupValidationAgent(llm_provider=llm)
        self.branding_agent = BrandingIdentityAgent(
            llm_provider=llm,
            research_provider=research_data_provider,
        )
        self.rag_agent = RagAssistantAgent(
            store=self.knowledge_store, llm_provider=llm
        )
        self.orchestrator = IntelligenceOrchestrator(
            research_agent=self.research_agent,
            social_agent=self.social_agent,
            validation_agent=self.validation_agent,
        )

    async def run_research_intelligence(
        self, request: ResearchIntelligenceRequest
    ) -> ResearchIntelligenceReport:
        """Execute Research & Market Intelligence capabilities."""
        return await self.research_agent.run(request)

    async def run_social_intelligence(
        self, request: SocialIntelligenceRequest
    ) -> SocialIntelligenceReport:
        """Execute Social Intelligence capabilities."""
        return await self.social_agent.run(request)

    async def run_startup_validation(
        self, request: StartupValidationRequest
    ) -> StartupValidationReport:
        """Execute Startup Validation capabilities."""
        return await self.validation_agent.run(request)

    async def run_branding_identity(
        self, request: BrandingIdentityRequest
    ) -> BrandingIdentityReport:
        """Execute Branding & Identity capabilities."""
        return await self.branding_agent.run(request)

    async def run_rag_assistant(
        self, request: RagAssistantRequest
    ) -> RagAssistantReport:
        """Execute AI Research Assistant / RAG capabilities."""
        return await self.rag_agent.run(request)

    async def upload_document(
        self,
        *,
        project_id: str,
        filename: str,
        raw_bytes: bytes,
        kb_scope: KBScope = KBScope.UPLOADED_PDF,
        title: str | None = None,
        competitor_name: str | None = None,
        approved_for_kb: bool = True,
    ) -> DocumentRecord:
        """Parse and index an uploaded PDF/document into project KB (FR-021)."""
        return await self.knowledge_store.ingest_bytes(
            project_id=project_id,
            filename=filename,
            raw_bytes=raw_bytes,
            kb_scope=kb_scope,
            title=title,
            competitor_name=competitor_name,
            approved_for_kb=approved_for_kb,
        )

    async def ingest_text_items(
        self, request: TextIngestRequest
    ) -> list[DocumentRecord]:
        """Ingest text, papers, news, or approved artifacts into project KB."""
        records: list[DocumentRecord] = []
        for item in request.items:
            records.append(
                await self.knowledge_store.ingest_text(
                    project_id=request.project_id,
                    title=item.title,
                    text=item.text,
                    kb_scope=item.kb_scope,
                    source_url=item.source_url,
                    publisher=item.publisher,
                    author=item.author,
                    competitor_name=item.competitor_name,
                    published_at=item.published_at,
                    page_number=item.page_number,
                    approved_for_kb=item.approved_for_kb,
                )
            )
        return records

    def list_project_documents(self, project_id: str) -> list[DocumentRecord]:
        """List documents indexed for a project."""
        return self.knowledge_store.list_documents(project_id)

    def delete_project_document(self, project_id: str, doc_id: str) -> bool:
        """Delete a document from a project's knowledge base."""
        return self.knowledge_store.delete_document(project_id, doc_id)

    def create_project_folder(self, project_id: str, name: str) -> FolderRecord:
        """Create a folder within a project's knowledge base."""
        return self.knowledge_store.create_folder(project_id, name)

    def list_project_folders(self, project_id: str) -> list[FolderRecord]:
        """List folders and their document counts for a project."""
        return self.knowledge_store.list_folders(project_id)

    def get_project_folder(
        self, project_id: str, folder_id: str
    ) -> FolderRecord | None:
        """Get a folder only when it belongs to the requested project."""
        return self.knowledge_store.get_folder(project_id, folder_id)

    def rename_project_folder(
        self, project_id: str, folder_id: str, name: str
    ) -> FolderRecord | None:
        """Rename a folder within its owning project."""
        return self.knowledge_store.rename_folder(project_id, folder_id, name)

    def delete_project_folder(self, project_id: str, folder_id: str) -> bool:
        """Delete a folder while retaining its files as unfiled documents."""
        return self.knowledge_store.delete_folder(project_id, folder_id)

    def move_project_document(
        self, project_id: str, doc_id: str, folder_id: str | None
    ) -> DocumentRecord | None:
        """Move a project document into a folder, or set it to unfiled."""
        return self.knowledge_store.move_document(project_id, doc_id, folder_id)

    async def run_briefing(
        self, request: IntelligenceBriefingRequest
    ) -> IntelligenceBriefingReport:
        """Execute unified Research + Social briefing workflow."""
        return await self.orchestrator.run_briefing(request)

    async def run_full_validation(
        self, request: FullValidationWorkflowRequest
    ) -> FullValidationWorkflowReport:
        """Execute end-to-end 3-agent validation workflow."""
        return await self.orchestrator.run_full_validation(request)

    @staticmethod
    def list_capabilities() -> dict[str, dict[str, object]]:
        """Return the catalogue of capabilities exposed by all 4 specialist agents."""
        return {
            "research_market_intelligence": {
                "count": len(ResearchCapability),
                "capabilities": [c.value for c in ResearchCapability],
            },
            "social_intelligence": {
                "count": len(SocialCapability),
                "capabilities": [c.value for c in SocialCapability],
            },
            "startup_validation": {
                "count": len(ValidationCapability),
                "capabilities": [c.value for c in ValidationCapability],
            },
            "ai_research_assistant_rag": {
                "count": len(RagCapability),
                "capabilities": [c.value for c in RagCapability],
            },
            "branding_identity": {
                "count": len(BrandingCapability),
                "capabilities": [c.value for c in BrandingCapability],
            },
        }


@lru_cache
def get_default_intelligence_service() -> IntelligenceService:
    """Singleton service instance so project KB documents persist across API calls."""
    return IntelligenceService()
