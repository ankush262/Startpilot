import asyncio
from datetime import datetime, timezone
import unittest

from app.agents.rag_assistant import RagAssistantAgent
from app.rag.models import DocumentProcessingStatus, KBScope
from app.rag.store import InMemoryHybridKnowledgeStore
from app.schemas.rag_assistant import (
    InlineKnowledgeItem,
    RagAssistantRequest,
    RagCapability,
)
from tests.test_startup_validation_agent import FakeLLMProvider


def _build_minimal_pdf(text: str) -> bytes:
    """Create a valid single-page PDF byte stream containing searchable text."""
    stream = f"BT /F1 12 Tf 72 720 Td ({text}) Tj ET".encode("latin-1")
    objects = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>\nendobj\n",
        f"4 0 obj\n<< /Length {len(stream)} >>\nstream\n".encode("latin-1")
        + stream
        + b"\nendstream\nendobj\n",
        b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
    ]
    out = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(out))
        out.extend(obj)
    xref_start = len(out)
    out.extend(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode("latin-1"))
    for off in offsets[1:]:
        out.extend(f"{off:010d} 00000 n \n".encode("latin-1"))
    out.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_start}\n%%EOF\n".encode(
            "latin-1"
        )
    )
    return bytes(out)


class TestRagAssistantAgent(unittest.TestCase):
    def test_all_7_capabilities_pdf_page_refs_conflicts_and_isolation(self) -> None:
        store = InMemoryHybridKnowledgeStore()
        agent = RagAssistantAgent(store=store, llm_provider=FakeLLMProvider())

        # 1. Ingest a real PDF with pypdf extraction
        pdf_bytes = _build_minimal_pdf("Startpilot PDF pricing retention metrics")
        pdf_rec = asyncio.run(
            store.ingest_bytes(
                project_id="proj_alpha",
                filename="founder_deck.pdf",
                raw_bytes=pdf_bytes,
                kb_scope=KBScope.UPLOADED_PDF,
                title="Founder Deck PDF",
            )
        )
        self.assertEqual(pdf_rec.status, DocumentProcessingStatus.INDEXED)
        self.assertEqual(pdf_rec.page_count, 1)

        # 2. Ingest a document into a DIFFERENT project to verify isolation
        asyncio.run(
            store.ingest_text(
                project_id="proj_secret",
                title="Confidential Secret Note",
                text="Secret pricing strategy for project beta only.",
                kb_scope=KBScope.STARTUP_KB,
            )
        )

        # 3. Query proj_alpha across all 7 capabilities with inline papers, news, competitor & KB items
        request = RagAssistantRequest(
            project_id="proj_alpha",
            query="pricing retention metrics and competitor AcmeAI",
            competitor_name="AcmeAI",
            inline_knowledge=[
                InlineKnowledgeItem(
                    title="SaaS Retention Study 2022",
                    text="Research paper analyzing SaaS pricing retention metrics and churn.",
                    kb_scope=KBScope.RESEARCH_PAPER,
                    source_url="https://arxiv.org/abs/2201.00001",
                    published_at=datetime(2022, 1, 10, tzinfo=timezone.utc),
                    page_number=4,
                ),
                InlineKnowledgeItem(
                    title="Founder Pricing Trends News",
                    text="Great growth in usage-based pricing and strong retention metrics.",
                    kb_scope=KBScope.NEWS,
                    publisher="TechDaily",
                    source_url="https://news.example.com/pricing",
                    published_at=datetime(2026, 11, 1, tzinfo=timezone.utc),
                ),
                InlineKnowledgeItem(
                    title="AcmeAI Pricing Teardown",
                    text="AcmeAI pricing is expensive and causes poor retention metrics for small teams.",
                    kb_scope=KBScope.COMPETITOR_KB,
                    competitor_name="AcmeAI",
                    source_url="https://acme.example.com/pricing",
                ),
                InlineKnowledgeItem(
                    title="Approved Startup Pricing Memo",
                    text="Target starter pricing retention metrics benchmark is 85% monthly.",
                    kb_scope=KBScope.STARTUP_KB,
                    approved_for_kb=True,
                ),
            ],
        )

        report = asyncio.run(agent.run(request))

        self.assertEqual(len(report.metadata.capabilities_executed), len(RagCapability))
        self.assertIsNotNone(report.paper_chat_answer)
        self.assertIn("p.4", " ".join(report.paper_chat_answer.page_references))

        self.assertIsNotNone(report.pdf_chat_answer)
        self.assertIn("founder_deck.pdf, p.1", report.pdf_chat_answer.page_references)

        self.assertEqual(len(report.news_summaries), 1)
        self.assertIn("Great growth", report.news_summaries[0].source_content)
        self.assertNotEqual(
            report.news_summaries[0].source_content,
            report.news_summaries[0].interpretation,
        )

        self.assertIsNotNone(report.startup_kb_answer)
        self.assertIsNotNone(report.competitor_kb_answer)
        self.assertIn("AcmeAI", report.competitor_kb_answer.answer + " ".join(report.competitor_kb_answer.grounded_points))

        self.assertIsNotNone(report.ai_report)
        self.assertGreaterEqual(len(report.ai_report.sections), 3)
        self.assertTrue(report.source_details)
        self.assertTrue(report.citations)

        # Verify cross-project isolation
        titles = {c.title for c in report.citations}
        self.assertNotIn("Confidential Secret Note", titles)

        # Verify stale paper (2022) and positive/negative conflict detection
        self.assertTrue(any(d.is_stale for d in report.source_details))
        self.assertGreaterEqual(len(report.conflicts), 1)

    def test_unsupported_upload_marks_failed_status(self) -> None:
        store = InMemoryHybridKnowledgeStore()
        rec = asyncio.run(
            store.ingest_bytes(
                project_id="proj_1",
                filename="malware.exe",
                raw_bytes=b"MZ...",
            )
        )
        self.assertEqual(rec.status, DocumentProcessingStatus.FAILED)
        self.assertIsNotNone(rec.error_message)


if __name__ == "__main__":
    unittest.main()
