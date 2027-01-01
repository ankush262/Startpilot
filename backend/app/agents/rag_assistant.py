import asyncio
from datetime import datetime, timedelta, timezone

from app.agents.base import BaseSpecialistAgent, RunContext
from app.integrations.llm_provider import LLMProvider
from app.rag.models import KBScope, RetrievedChunk
from app.rag.store import KnowledgeStore
from app.schemas.evidence import ClaimCategory, SourceType
from app.schemas.rag_assistant import (
    AIResearchReport,
    AIResearchReportSection,
    NewsPaperSummary,
    RagAssistantReport,
    RagAssistantRequest,
    RagCapability,
    RagChatAnswer,
    RetrievedCitationDetail,
)
from app.schemas.social_intelligence import SentimentLabel
from app.tools.base import ProviderFetchResult, score_text_sentiment

_SCOPE_TO_SOURCE_TYPE: dict[KBScope, SourceType] = {
    KBScope.RESEARCH_PAPER: SourceType.RESEARCH_PAPER,
    KBScope.UPLOADED_PDF: SourceType.KNOWLEDGE_BASE,
    KBScope.NEWS: SourceType.NEWS,
    KBScope.STARTUP_KB: SourceType.KNOWLEDGE_BASE,
    KBScope.COMPETITOR_KB: SourceType.COMPETITOR_SITE,
}


class RagAssistantAgent(
    BaseSpecialistAgent[RagAssistantRequest, RagAssistantReport]
):
    """Specialist agent delivering the 7 AI Research Assistant / RAG capabilities."""

    agent_name = "ai_research_assistant_rag"

    def __init__(
        self,
        store: KnowledgeStore,
        llm_provider: LLMProvider | None = None,
    ) -> None:
        self._store = store
        self._llm = llm_provider

    async def run(self, request: RagAssistantRequest) -> RagAssistantReport:
        """Ingest any inline items, run hybrid retrieval per capability, and synthesize."""
        ctx = RunContext(self.agent_name)
        requested = set(request.capabilities)

        for item in request.inline_knowledge:
            await self._store.ingest_text(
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

        # Retrieve relevant chunks concurrently per requested scope.
        retrieval_tasks: dict[str, object] = {}
        if RagCapability.CHAT_WITH_RESEARCH_PAPERS in requested:
            retrieval_tasks["papers"] = self._store.search(
                project_id=request.project_id,
                query=request.query,
                kb_scopes=[KBScope.RESEARCH_PAPER],
                approved_only=request.approved_only,
                top_k=request.top_k,
            )
        if RagCapability.CHAT_WITH_UPLOADED_PDFS in requested:
            retrieval_tasks["pdfs"] = self._store.search(
                project_id=request.project_id,
                query=request.query,
                kb_scopes=[KBScope.UPLOADED_PDF],
                approved_only=request.approved_only,
                top_k=request.top_k,
            )
        if RagCapability.NEWS_SUMMARIES in requested:
            retrieval_tasks["news"] = self._store.search(
                project_id=request.project_id,
                query=request.query,
                kb_scopes=[KBScope.NEWS],
                approved_only=request.approved_only,
                top_k=request.top_k,
            )
        if (
            RagCapability.STARTUP_KNOWLEDGE_BASE in requested
            or RagCapability.AI_REPORTS in requested
            or RagCapability.CITATIONS in requested
        ):
            retrieval_tasks["startup_kb"] = self._store.search(
                project_id=request.project_id,
                query=request.query,
                kb_scopes=None,  # Entire approved project knowledge base (FR-023)
                approved_only=request.approved_only,
                top_k=request.top_k,
            )
        if RagCapability.COMPETITOR_KNOWLEDGE_BASE in requested:
            retrieval_tasks["competitor_kb"] = self._store.search(
                project_id=request.project_id,
                query=request.query,
                kb_scopes=[KBScope.COMPETITOR_KB],
                competitor_name=request.competitor_name,
                approved_only=request.approved_only,
                top_k=request.top_k,
            )

        retrieved_by_bucket: dict[str, list[RetrievedChunk]] = {}
        if retrieval_tasks:
            keys = list(retrieval_tasks.keys())
            results = await asyncio.gather(*retrieval_tasks.values())
            for k, r in zip(keys, results):
                retrieved_by_bucket[k] = r

        source_details_map: dict[str, RetrievedCitationDetail] = {}

        paper_answer = (
            await self._answer_scope(
                scope_label="research_papers",
                query=request.query,
                hits=retrieved_by_bucket.get("papers", []),
                empty_question="No matching research papers found in project knowledge base.",
                ctx=ctx,
                details_map=source_details_map,
            )
            if RagCapability.CHAT_WITH_RESEARCH_PAPERS in requested
            else None
        )
        pdf_answer = (
            await self._answer_scope(
                scope_label="uploaded_pdfs",
                query=request.query,
                hits=retrieved_by_bucket.get("pdfs", []),
                empty_question="No matching sections found in uploaded PDFs.",
                ctx=ctx,
                details_map=source_details_map,
            )
            if RagCapability.CHAT_WITH_UPLOADED_PDFS in requested
            else None
        )
        news_summaries = (
            await self._build_news_summaries(
                request.query,
                retrieved_by_bucket.get("news", []),
                ctx,
                source_details_map,
            )
            if RagCapability.NEWS_SUMMARIES in requested
            else []
        )
        startup_kb_answer = (
            await self._answer_scope(
                scope_label="startup_knowledge_base",
                query=request.query,
                hits=retrieved_by_bucket.get("startup_kb", []),
                empty_question="No approved project artifacts matched this query in the startup knowledge base.",
                ctx=ctx,
                details_map=source_details_map,
            )
            if RagCapability.STARTUP_KNOWLEDGE_BASE in requested
            else None
        )
        competitor_kb_answer = (
            await self._answer_scope(
                scope_label="competitor_knowledge_base",
                query=request.query,
                hits=retrieved_by_bucket.get("competitor_kb", []),
                empty_question=(
                    f"No competitor knowledge entries found for '{request.competitor_name or request.query}'."
                ),
                ctx=ctx,
                details_map=source_details_map,
            )
            if RagCapability.COMPETITOR_KNOWLEDGE_BASE in requested
            else None
        )

        all_hits = self._dedup_hits(
            [
                hit
                for hits in retrieved_by_bucket.values()
                for hit in hits
            ]
        )
        self._detect_conflicts_and_staleness(all_hits, source_details_map, ctx)

        ai_report = (
            await self._build_ai_report(
                request.query,
                all_hits,
                source_details_map,
                ctx,
            )
            if RagCapability.AI_REPORTS in requested
            else None
        )

        source_details = (
            list(source_details_map.values())
            if RagCapability.CITATIONS in requested
            else []
        )

        ctx.record_provider(
            ProviderFetchResult(
                provider_name="hybrid_rag_store",
                status="live" if all_hits else "empty",
            )
        )

        return RagAssistantReport(
            project_id=request.project_id,
            query=request.query,
            paper_chat_answer=paper_answer,
            pdf_chat_answer=pdf_answer,
            news_summaries=news_summaries,
            startup_kb_answer=startup_kb_answer,
            competitor_kb_answer=competitor_kb_answer,
            ai_report=ai_report,
            source_details=source_details,
            citations=ctx.citations.all(),
            evidence_items=ctx.evidence,
            conflicts=ctx.conflicts,
            unknowns=ctx.unknowns,
            metadata=ctx.build_metadata([c.value for c in request.capabilities]),
        )

    def _register_hit(
        self,
        hit: RetrievedChunk,
        ctx: RunContext,
        details_map: dict[str, RetrievedCitationDetail],
    ) -> str:
        chunk = hit.chunk
        cid = ctx.citations.register(
            title=chunk.title,
            url=chunk.source_url or chunk.file_name,
            source_type=_SCOPE_TO_SOURCE_TYPE.get(
                chunk.kb_scope, SourceType.KNOWLEDGE_BASE
            ),
            publisher=chunk.publisher,
            author=chunk.author,
            published_at=chunk.published_at,
            snippet=chunk.text[:400],
            confidence=hit.hybrid_score,
        )
        is_stale = self._is_stale(chunk.published_at)
        key = f"{cid}:p{chunk.page_number or 0}"
        if key not in details_map:
            details_map[key] = RetrievedCitationDetail(
                citation_id=cid,
                doc_id=chunk.doc_id,
                title=chunk.title,
                kb_scope=chunk.kb_scope,
                file_name=chunk.file_name,
                url=chunk.source_url,
                page_number=chunk.page_number,
                section_heading=chunk.section_heading,
                published_at=chunk.published_at,
                retrieved_at=chunk.retrieved_at,
                relevance_score=hit.hybrid_score,
                snippet=chunk.text[:320],
                is_stale=is_stale,
            )
        return cid

    async def _answer_scope(
        self,
        *,
        scope_label: str,
        query: str,
        hits: list[RetrievedChunk],
        empty_question: str,
        ctx: RunContext,
        details_map: dict[str, RetrievedCitationDetail],
    ) -> RagChatAnswer:
        if not hits:
            ctx.add_unknown(
                topic=scope_label,
                question=empty_question,
                impact="medium",
                suggested_experiment="Upload relevant documents or ingest approved research reports into this project KB.",
            )
            return RagChatAnswer(
                scope_label=scope_label,
                answer=empty_question,
                confidence=0.0,
                evidence_gaps=[empty_question],
            )

        cids: list[str] = []
        page_refs: list[str] = []
        points: list[str] = []
        for hit in hits:
            cid = self._register_hit(hit, ctx, details_map)
            if cid not in cids:
                cids.append(cid)
            ref = self._format_page_ref(hit)
            if ref not in page_refs:
                page_refs.append(ref)
            points.append(f"[{cid} | {ref}] {hit.chunk.text[:220]}")

        answer_text = await self._synthesize_answer(scope_label, query, hits, ctx)
        avg_conf = round(sum(h.hybrid_score for h in hits) / len(hits), 3)

        ctx.add_evidence(
            statement=f"Answered '{query}' from {scope_label} using {len(hits)} retrieved chunk(s).",
            category=ClaimCategory.FACT,
            confidence=avg_conf,
            citation_ids=cids,
        )

        return RagChatAnswer(
            scope_label=scope_label,
            answer=answer_text,
            grounded_points=points,
            citation_ids=cids,
            page_references=page_refs,
            confidence=avg_conf,
        )

    async def _build_news_summaries(
        self,
        query: str,
        hits: list[RetrievedChunk],
        ctx: RunContext,
        details_map: dict[str, RetrievedCitationDetail],
    ) -> list[NewsPaperSummary]:
        if not hits:
            ctx.add_unknown(
                topic="news_summaries",
                question=f"No ingested news sources matched '{query}' in project KB.",
                impact="low",
            )
            return []

        summaries: list[NewsPaperSummary] = []
        for hit in hits:
            cid = self._register_hit(hit, ctx, details_map)
            chunk = hit.chunk
            is_stale = self._is_stale(chunk.published_at)
            interpretation = (
                f"Relevance to '{query}' (score={hit.hybrid_score}): "
                f"review alongside corroborating market/customer evidence before deciding."
            )
            if self._llm:
                res = await self._llm.generate_json(
                    system_prompt=(
                        "Separate factual source content from analytical interpretation. "
                        "Return JSON with key 'interpretation' (1-2 concise sentences)."
                    ),
                    user_prompt=f"Query: {query}\nSource excerpt: {chunk.text[:600]}",
                )
                ctx.record_provider(
                    ProviderFetchResult(
                        provider_name=res.provider,
                        status=res.status,
                        warnings=[res.warning] if res.warning else [],
                    )
                )
                if res.status == "live" and res.content and res.content.get("interpretation"):
                    interpretation = str(res.content["interpretation"])

            summaries.append(
                NewsPaperSummary(
                    title=chunk.title,
                    publisher=chunk.publisher,
                    published_at=chunk.published_at,
                    source_content=chunk.text[:450],
                    interpretation=interpretation,
                    url_or_file=chunk.source_url or chunk.file_name,
                    citation_id=cid,
                    is_stale=is_stale,
                )
            )
        return summaries

    async def _build_ai_report(
        self,
        query: str,
        all_hits: list[RetrievedChunk],
        details_map: dict[str, RetrievedCitationDetail],
        ctx: RunContext,
    ) -> AIResearchReport:
        if not all_hits:
            return AIResearchReport(
                title=f"Research Report: {query}",
                executive_summary="No grounded sources available in this project's knowledge base for the requested query.",
                sections=[],
                limitations=["Upload PDFs, papers, or approved research into the project KB to generate an evidence-backed report."],
            )

        by_scope: dict[KBScope, list[RetrievedChunk]] = {}
        for hit in all_hits:
            by_scope.setdefault(hit.chunk.kb_scope, []).append(hit)

        sections: list[AIResearchReportSection] = []
        all_cids: list[str] = []
        for scope, scope_hits in by_scope.items():
            cids = [self._register_hit(h, ctx, details_map) for h in scope_hits]
            for c in cids:
                if c not in all_cids:
                    all_cids.append(c)
            findings = [
                f"{h.chunk.title} ({self._format_page_ref(h)}): {h.chunk.text[:180]}"
                for h in scope_hits[:4]
            ]
            sections.append(
                AIResearchReportSection(
                    heading=scope.value.replace("_", " ").title(),
                    summary=f"Synthesized from {len(scope_hits)} retrieved passage(s) in {scope.value}.",
                    key_findings=findings,
                    citation_ids=list(dict.fromkeys(cids)),
                )
            )

        exec_summary = await self._synthesize_answer("ai_report", query, all_hits[:6], ctx)
        limitations = [u.question for u in ctx.unknowns[:4]]
        if ctx.conflicts:
            limitations.append(
                f"{len(ctx.conflicts)} source conflict(s) detected; verify primary sources before acting."
            )

        return AIResearchReport(
            title=f"Evidence-Backed Research Report: {query}",
            executive_summary=exec_summary,
            sections=sections,
            limitations=limitations,
        )

    async def _synthesize_answer(
        self,
        scope_label: str,
        query: str,
        hits: list[RetrievedChunk],
        ctx: RunContext,
    ) -> str:
        if self._llm:
            context_block = "\n".join(
                f"- [{self._format_page_ref(h)}] {h.chunk.title}: {h.chunk.text[:400]}"
                for h in hits[:5]
            )
            res = await self._llm.generate_json(
                system_prompt=(
                    "Answer strictly from the provided project knowledge snippets. "
                    "Never invent facts, URLs, or page numbers. "
                    "Return JSON with key 'answer' (concise grounded paragraph)."
                ),
                user_prompt=f"Scope: {scope_label}\nQuestion: {query}\nSources:\n{context_block}",
            )
            ctx.record_provider(
                ProviderFetchResult(
                    provider_name=res.provider,
                    status=res.status,
                    warnings=[res.warning] if res.warning else [],
                )
            )
            if res.status == "live" and res.content and res.content.get("answer"):
                return str(res.content["answer"])

        top = hits[0]
        return (
            f"Based on {len(hits)} retrieved passage(s) in {scope_label} "
            f"(top match: {top.chunk.title}, {self._format_page_ref(top)}): "
            f"{top.chunk.text[:280]}"
        )

    def _detect_conflicts_and_staleness(
        self,
        hits: list[RetrievedChunk],
        details_map: dict[str, RetrievedCitationDetail],
        ctx: RunContext,
    ) -> None:
        pos_hits: list[tuple[RetrievedChunk, str]] = []
        neg_hits: list[tuple[RetrievedChunk, str]] = []
        for hit in hits:
            cid = self._register_hit(hit, ctx, details_map)
            if self._is_stale(hit.chunk.published_at):
                ctx.add_evidence(
                    statement=f"Source '{hit.chunk.title}' is older than 24 months ({hit.chunk.published_at.date()}).",
                    category=ClaimCategory.CONFLICT,
                    confidence=0.85,
                    citation_ids=[cid],
                    notes="Stale source warning (FR-026).",
                    is_stale=True,
                )
            label, _ = score_text_sentiment(hit.chunk.text)
            if label == SentimentLabel.POSITIVE:
                pos_hits.append((hit, cid))
            elif label == SentimentLabel.NEGATIVE:
                neg_hits.append((hit, cid))

        if pos_hits and neg_hits:
            p_hit, p_cid = pos_hits[0]
            n_hit, n_cid = neg_hits[0]
            ctx.add_conflict(
                topic="retrieved_kb_evidence",
                claim_a=f"{p_hit.chunk.title}: {p_hit.chunk.text[:160]}",
                claim_b=f"{n_hit.chunk.title}: {n_hit.chunk.text[:160]}",
                source_ids=[p_cid, n_cid],
                resolution_note="Conflicting positive vs. negative signals found in retrieved documents (FR-026).",
            )

    @staticmethod
    def _dedup_hits(hits: list[RetrievedChunk]) -> list[RetrievedChunk]:
        seen: set[str] = set()
        deduped: list[RetrievedChunk] = []
        for h in sorted(hits, key=lambda item: item.hybrid_score, reverse=True):
            if h.chunk.chunk_id not in seen:
                seen.add(h.chunk.chunk_id)
                deduped.append(h)
        return deduped

    @staticmethod
    def _format_page_ref(hit: RetrievedChunk) -> str:
        parts: list[str] = []
        if hit.chunk.file_name:
            parts.append(hit.chunk.file_name)
        if hit.chunk.page_number is not None:
            parts.append(f"p.{hit.chunk.page_number}")
        if hit.chunk.section_heading:
            parts.append(f"sec:{hit.chunk.section_heading}")
        return ", ".join(parts) if parts else hit.chunk.kb_scope.value

    @staticmethod
    def _is_stale(published_at: datetime | None) -> bool:
        if not published_at:
            return False
        cutoff = datetime.now(timezone.utc) - timedelta(days=365 * 2)
        pub = (
            published_at.replace(tzinfo=timezone.utc)
            if published_at.tzinfo is None
            else published_at
        )
        return pub < cutoff
