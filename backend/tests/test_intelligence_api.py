import asyncio
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock

from fastapi.testclient import TestClient

from app.api.intelligence import (
    get_agent_capabilities,
    get_agent_run_repository,
    get_intelligence_service,
    run_intelligence_briefing,
)
from app.core.config import get_settings
from app.main import app
from app.orchestrator.intelligence_workflow import IntelligenceBriefingRequest
from app.repositories.agent_runs import AgentRunRepository
from app.services.intelligence_service import IntelligenceService
from tests.test_research_intelligence_agent import FakeResearchProvider
from tests.test_social_intelligence_agent import FakeSocialProvider
from tests.test_startup_validation_agent import FakeLLMProvider


class TestIntelligenceOrchestratorAndAPI(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.service = IntelligenceService(
            research_provider=FakeResearchProvider(),
            social_provider=FakeSocialProvider(),
            llm_provider=FakeLLMProvider(),
        )
        self.run_db_path = Path(self.temp_dir.name) / "agent-runs.sqlite3"
        self.run_repository = AgentRunRepository(self.run_db_path)
        app.dependency_overrides[get_intelligence_service] = lambda: self.service
        app.dependency_overrides[get_agent_run_repository] = (
            lambda: self.run_repository
        )
        self.client = TestClient(app)

    def tearDown(self) -> None:
        app.dependency_overrides.clear()
        self.temp_dir.cleanup()

    def test_capability_catalogue_counts(self) -> None:
        catalogue = asyncio.run(get_agent_capabilities(service=self.service))
        self.assertEqual(catalogue["research_market_intelligence"]["count"], 14)
        self.assertEqual(catalogue["social_intelligence"]["count"], 9)
        self.assertEqual(catalogue["startup_validation"]["count"], 7)
        self.assertEqual(catalogue["ai_research_assistant_rag"]["count"], 7)
        self.assertEqual(catalogue["branding_identity"]["count"], 6)

    def test_unified_briefing_merges_research_and_social_signals(self) -> None:
        req = IntelligenceBriefingRequest(
            project_id="proj_99",
            startup_idea="AI Cofounder workspace",
            target_market="Startup tools",
            competitors=["AcmeAI"],
        )

        briefing = asyncio.run(
            run_intelligence_briefing(
                request=req,
                service=self.service,
                repository=self.run_repository,
            )
        )

        self.assertEqual(briefing.project_id, "proj_99")
        self.assertGreater(briefing.total_citations, 0)
        self.assertTrue(
            any("[reddit]" in p for p in briefing.cross_signal_pain_points)
        )

    def test_http_endpoints_end_to_end(self) -> None:
        health = self.client.get("/health")
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.json(), {"status": "ok"})

        configured_frontend = get_settings().frontend_url.split(",")[0].strip().rstrip("/")
        preflight = self.client.options(
            "/api/v1/agents/capabilities",
            headers={
                "Origin": configured_frontend,
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "content-type",
            },
        )
        self.assertEqual(preflight.status_code, 200)
        self.assertEqual(
            preflight.headers["access-control-allow-origin"],
            configured_frontend,
        )

        caps = self.client.get("/api/v1/agents/capabilities")
        self.assertEqual(caps.status_code, 200)
        self.assertEqual(caps.json()["research_market_intelligence"]["count"], 14)
        self.assertEqual(caps.json()["social_intelligence"]["count"], 9)
        self.assertEqual(caps.json()["startup_validation"]["count"], 7)
        self.assertEqual(caps.json()["ai_research_assistant_rag"]["count"], 7)
        self.assertEqual(caps.json()["branding_identity"]["count"], 6)

        res_resp = self.client.post(
            "/api/v1/agents/research-intelligence/run",
            json={
                "startup_idea": "AI Cofounder workspace",
                "target_market": "Startup tools",
                "competitors": ["AcmeAI"],
            },
        )
        self.assertEqual(res_resp.status_code, 200)
        self.assertEqual(len(res_resp.json()["metadata"]["capabilities_executed"]), 14)
        self.assertEqual(
            res_resp.json()["metadata"]["run_id"],
            res_resp.json()["run_id"],
        )

        soc_resp = self.client.post(
            "/api/v1/agents/social-intelligence/run",
            json={
                "topic": "AI Cofounder tools",
                "competitors": ["AcmeAI"],
            },
        )
        self.assertEqual(soc_resp.status_code, 200)
        self.assertEqual(len(soc_resp.json()["metadata"]["capabilities_executed"]), 9)

        brief_resp = self.client.post(
            "/api/v1/agents/intelligence-briefing/run",
            json={
                "startup_idea": "AI Cofounder workspace",
                "target_market": "Startup tools",
                "competitors": ["AcmeAI"],
            },
        )
        self.assertEqual(brief_resp.status_code, 200)
        self.assertGreater(brief_resp.json()["total_citations"], 0)

        val_resp = self.client.post(
            "/api/v1/agents/startup-validation/run",
            json={
                "startup_idea": "AI Cofounder workspace",
                "target_customer": "Early-stage founders",
            },
        )
        self.assertEqual(val_resp.status_code, 200)
        self.assertEqual(len(val_resp.json()["metadata"]["capabilities_executed"]), 7)
        self.assertFalse(val_resp.json()["product_market_fit_score"]["is_guarantee"])

        brand_resp = self.client.post(
            "/api/v1/agents/branding-identity/run",
            json={"startup_idea": "AI Cofounder workspace"},
        )
        self.assertEqual(brand_resp.status_code, 200)
        self.assertEqual(len(brand_resp.json()["metadata"]["capabilities_executed"]), 6)
        self.assertEqual(
            brand_resp.json()["trademark_search"]["status"], "not_checked"
        )

        full_resp = self.client.post(
            "/api/v1/agents/full-validation-workflow/run",
            json={
                "project_id": "proj_full_api",
                "startup_idea": "AI Cofounder workspace",
                "target_market": "Startup tools",
                "target_customer": "Early-stage founders",
                "competitors": ["AcmeAI"],
                "problem_statement": "Disconnected tools lose founder evidence.",
                "proposed_solution": "Unified cited validation workspace.",
            },
        )
        self.assertEqual(full_resp.status_code, 200)
        full_report = full_resp.json()
        self.assertGreater(len(full_report["startup_validation"]["citations"]), 0)
        self.assertTrue(full_report["run_id"].startswith("run_"))
        self.assertEqual(full_report["output_schema_version"], 1)

        saved_runs = self.client.get(
            "/api/v1/agents/projects/proj_full_api/runs"
        )
        self.assertEqual(saved_runs.status_code, 200)
        self.assertEqual(len(saved_runs.json()), 1)
        self.assertEqual(saved_runs.json()[0]["status"], "completed")
        self.assertEqual(saved_runs.json()[0]["result"]["run_id"], full_report["run_id"])
        restored_runs = AgentRunRepository(self.run_db_path).list_project_runs(
            "proj_full_api"
        )
        self.assertEqual(restored_runs[0]["run_id"], full_report["run_id"])

        upload_resp = self.client.post(
            "/api/v1/rag/documents/upload",
            data={
                "project_id": "proj_rag_http",
                "kb_scope": "uploaded_pdf",
                "title": "MVP Architecture Notes",
            },
            files={
                "file": (
                    "architecture.md",
                    b"# Architecture\nFastAPI backend with hybrid RAG retrieval and citations.",
                    "text/markdown",
                )
            },
        )
        self.assertEqual(upload_resp.status_code, 200)
        doc_id = upload_resp.json()["doc_id"]
        self.assertEqual(upload_resp.json()["status"], "indexed")

        list_resp = self.client.get("/api/v1/rag/projects/proj_rag_http/documents")
        self.assertEqual(list_resp.status_code, 200)
        self.assertEqual(len(list_resp.json()), 1)

        rag_resp = self.client.post(
            "/api/v1/agents/rag-assistant/run",
            json={
                "project_id": "proj_rag_http",
                "query": "hybrid RAG retrieval",
            },
        )
        self.assertEqual(rag_resp.status_code, 200)
        self.assertEqual(len(rag_resp.json()["metadata"]["capabilities_executed"]), 7)
        self.assertGreater(len(rag_resp.json()["source_details"]), 0)

        del_resp = self.client.delete(
            f"/api/v1/rag/projects/proj_rag_http/documents/{doc_id}"
        )
        self.assertEqual(del_resp.status_code, 200)
        self.assertTrue(del_resp.json()["deleted"])

    def test_failed_agent_run_is_retained_and_reported(self) -> None:
        self.service.run_research_intelligence = AsyncMock(
            side_effect=RuntimeError("test execution failure")
        )

        response = self.client.post(
            "/api/v1/agents/research-intelligence/run",
            json={
                "project_id": "proj_failed_api",
                "startup_idea": "AI cofounder research workspace",
                "target_market": "Startup tools",
            },
        )

        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json()["detail"]["error_type"], "RuntimeError")
        run_id = response.json()["detail"]["run_id"]
        saved_runs = self.client.get(
            "/api/v1/agents/projects/proj_failed_api/runs"
        )
        self.assertEqual(saved_runs.status_code, 200)
        self.assertEqual(saved_runs.json()[0]["run_id"], run_id)
        self.assertEqual(saved_runs.json()[0]["status"], "failed")

    def test_project_folder_lifecycle_and_document_assignment(self) -> None:
        project_id = "proj_folder_lifecycle"
        folder_response = self.client.post(
            f"/api/v1/rag/projects/{project_id}/folders",
            json={"name": "Customer interviews"},
        )
        self.assertEqual(folder_response.status_code, 201)
        folder_id = folder_response.json()["folder_id"]

        duplicate_response = self.client.post(
            f"/api/v1/rag/projects/{project_id}/folders",
            json={"name": " customer interviews "},
        )
        self.assertEqual(duplicate_response.status_code, 409)

        other_project_folder = self.client.post(
            "/api/v1/rag/projects/another_project/folders",
            json={"name": "Customer interviews"},
        )
        self.assertEqual(other_project_folder.status_code, 201)
        self.assertNotEqual(other_project_folder.json()["folder_id"], folder_id)

        upload_response = self.client.post(
            "/api/v1/rag/documents/upload",
            data={"project_id": project_id, "folder_id": folder_id},
            files={
                "file": (
                    "interview.md",
                    b"# Interview\nCustomers struggle to manage client handoffs.",
                    "text/markdown",
                )
            },
        )
        self.assertEqual(upload_response.status_code, 200)
        document_id = upload_response.json()["doc_id"]
        self.assertEqual(upload_response.json()["folder_id"], folder_id)

        listed_folders = self.client.get(
            f"/api/v1/rag/projects/{project_id}/folders"
        )
        self.assertEqual(listed_folders.status_code, 200)
        self.assertEqual(listed_folders.json()[0]["document_count"], 1)

        renamed_folder = self.client.patch(
            f"/api/v1/rag/projects/{project_id}/folders/{folder_id}",
            json={"name": "Founder interviews"},
        )
        self.assertEqual(renamed_folder.status_code, 200)
        self.assertEqual(renamed_folder.json()["name"], "Founder interviews")

        moved_document = self.client.patch(
            f"/api/v1/rag/projects/{project_id}/documents/{document_id}/folder",
            json={"folder_id": None},
        )
        self.assertEqual(moved_document.status_code, 200)
        self.assertIsNone(moved_document.json()["folder_id"])

        moved_back = self.client.patch(
            f"/api/v1/rag/projects/{project_id}/documents/{document_id}/folder",
            json={"folder_id": folder_id},
        )
        self.assertEqual(moved_back.status_code, 200)
        self.assertEqual(moved_back.json()["folder_id"], folder_id)

        delete_response = self.client.delete(
            f"/api/v1/rag/projects/{project_id}/folders/{folder_id}"
        )
        self.assertEqual(delete_response.status_code, 200)
        listed_documents = self.client.get(
            f"/api/v1/rag/projects/{project_id}/documents"
        )
        self.assertEqual(len(listed_documents.json()), 1)
        self.assertIsNone(listed_documents.json()[0]["folder_id"])

        retained_file_response = self.client.post(
            "/api/v1/agents/rag-assistant/run",
            json={
                "project_id": project_id,
                "query": "customers manage client handoffs",
            },
        )
        self.assertEqual(retained_file_response.status_code, 200)
        self.assertGreater(len(retained_file_response.json()["source_details"]), 0)

        wrong_project_delete = self.client.delete(
            f"/api/v1/rag/projects/another_project/folders/{folder_id}"
        )
        self.assertEqual(wrong_project_delete.status_code, 404)


if __name__ == "__main__":
    unittest.main()
