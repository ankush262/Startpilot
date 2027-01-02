from abc import ABC, abstractmethod
from datetime import datetime, timezone
import time
from typing import Generic, TypeVar
from uuid import uuid4

from app.schemas.evidence import (
    AgentRunMetadata,
    ClaimCategory,
    EvidenceGap,
    EvidenceItem,
    SourceConflict,
)
from app.tools.base import CitationRegistry, ProviderFetchResult

ReqT = TypeVar("ReqT")
RepT = TypeVar("RepT")


class RunContext:
    """Per-run mutable collector for citations, evidence, conflicts, and telemetry."""

    def __init__(self, agent_name: str, jurisdiction: str = "Global") -> None:
        self.agent_name = agent_name
        self.run_id = f"run_{uuid4().hex}"
        self.citations = CitationRegistry(default_jurisdiction=jurisdiction)
        self.evidence: list[EvidenceItem] = []
        self.conflicts: list[SourceConflict] = []
        self.unknowns: list[EvidenceGap] = []
        self.warnings: list[str] = []
        self.provider_status: dict[str, str] = {}
        self._started_at = datetime.now(timezone.utc)
        self._start_perf = time.perf_counter()

    def record_provider(self, result: ProviderFetchResult) -> None:
        """Record provider status and warnings from a tool call."""
        self.provider_status[result.provider_name] = result.status
        for warning in result.warnings:
            if warning not in self.warnings:
                self.warnings.append(warning)

    def add_evidence(
        self,
        *,
        statement: str,
        category: ClaimCategory,
        confidence: float = 0.6,
        citation_ids: list[str] | None = None,
        notes: str | None = None,
        is_stale: bool = False,
    ) -> EvidenceItem:
        """Append a classified claim linked to citations."""
        item = EvidenceItem(
            id=f"ev_{len(self.evidence) + 1:03d}",
            statement=statement,
            category=category,
            confidence=max(0.0, min(1.0, confidence)),
            citation_ids=citation_ids or [],
            notes=notes,
            is_stale=is_stale,
        )
        self.evidence.append(item)
        return item

    def add_unknown(
        self,
        *,
        topic: str,
        question: str,
        impact: str = "medium",
        suggested_experiment: str | None = None,
    ) -> None:
        """Record an explicit evidence gap without duplicating identical questions."""
        for existing in self.unknowns:
            if existing.topic == topic and existing.question == question:
                return
        self.unknowns.append(
            EvidenceGap(
                topic=topic,
                question=question,
                impact=impact,
                suggested_experiment=suggested_experiment,
            )
        )

    def add_conflict(
        self,
        *,
        topic: str,
        claim_a: str,
        claim_b: str,
        source_ids: list[str] | None = None,
        resolution_note: str | None = None,
    ) -> None:
        """Surface conflicting source claims visibly."""
        self.conflicts.append(
            SourceConflict(
                topic=topic,
                claim_a=claim_a,
                claim_b=claim_b,
                source_ids=source_ids or [],
                resolution_note=resolution_note,
            )
        )

    def build_metadata(self, capabilities_executed: list[str]) -> AgentRunMetadata:
        """Finalize execution metadata with elapsed duration."""
        completed_at = datetime.now(timezone.utc)
        duration_ms = int((time.perf_counter() - self._start_perf) * 1000)
        return AgentRunMetadata(
            agent_name=self.agent_name,
            run_id=self.run_id,
            capabilities_executed=capabilities_executed,
            started_at=self._started_at,
            completed_at=completed_at,
            duration_ms=max(0, duration_ms),
            warnings=self.warnings,
            provider_status=self.provider_status,
            provider=("llm" if any("llm" in k.lower() for k in self.provider_status) else "deterministic"),
            sources_count=len(self.citations.citations) if hasattr(self.citations,"citations") else 0,
        )


class BaseSpecialistAgent(ABC, Generic[ReqT, RepT]):
    """Abstract base contract for Startpilot specialist intelligence agents."""

    agent_name: str = "base_agent"

    @abstractmethod
    async def run(self, request: ReqT) -> RepT:
        """Execute requested specialist capabilities and return an evidence-backed report."""
        raise NotImplementedError
