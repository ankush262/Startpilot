import asyncio
import unittest
from unittest.mock import patch

import httpx

from app.core.config import Settings
from app.tools.social_tools import DefaultSocialDataProvider


class _MockResponse:
    def __init__(self, payload: dict, status_code: int = 200) -> None:
        self.payload = payload
        self.status_code = status_code

    def json(self) -> dict:
        return self.payload

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            request = httpx.Request("POST", "https://api.producthunt.com/v2/api/graphql")
            response = httpx.Response(self.status_code, request=request)
            raise httpx.HTTPStatusError(
                f"request failed for {request.url}",
                request=request,
                response=response,
            )


class _MockAsyncClient:
    last_instance = None
    instances = []
    response_payload: dict = {}
    response_payloads: list[dict] = []

    def __init__(self, *args, **kwargs) -> None:
        self.headers = kwargs.get("headers", {})
        self.url = None
        self.payload = None
        self.requests = []
        type(self).last_instance = self
        type(self).instances.append(self)

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        return None

    async def post(self, url: str, **kwargs) -> _MockResponse:
        self.url = url
        self.payload = kwargs.get("json")
        self.requests.append({"url": url, "payload": self.payload})
        payload = (
            type(self).response_payloads.pop(0)
            if type(self).response_payloads
            else type(self).response_payload
        )
        return _MockResponse(payload)


class TestProductHuntProvider(unittest.TestCase):
    def test_product_hunt_fetch_uses_access_token_and_returns_existing_products(self) -> None:
        _MockAsyncClient.response_payloads = []
        _MockAsyncClient.instances = []
        _MockAsyncClient.response_payload = {
            "data": {
                "posts": {
                    "edges": [
                        {
                            "node": {
                                "name": "ClinicFlow",
                                "tagline": "Scheduling tools for clinics",
                                "description": "Automates appointment reminders.",
                                "website": "https://clinicflow.example",
                                "votesCount": 240,
                                "commentsCount": 18,
                                "reviewsCount": 7,
                                "reviewsRating": 4.8,
                                "createdAt": "2026-10-01T00:00:00Z",
                                "url": "https://www.producthunt.com/posts/clinicflow",
                                "topics": {"edges": [{"node": {"name": "Healthcare"}}]},
                                "makers": [{"name": "A. Maker"}],
                            }
                        }
                    ]
                }
            }
        }
        provider = DefaultSocialDataProvider(
            Settings(product_hunt_token="test-access-token", _env_file=None)
        )

        with patch("app.tools.social_tools.httpx.AsyncClient", _MockAsyncClient):
            result = asyncio.run(
                provider.fetch_product_hunt("healthcare", limit=5)
            )

        request = _MockAsyncClient.last_instance
        self.assertEqual(result.status, "live")
        self.assertEqual(result.items[0]["name"], "ClinicFlow")
        self.assertEqual(result.items[0]["description"], "Automates appointment reminders.")
        self.assertEqual(result.items[0]["website"], "https://clinicflow.example")
        self.assertEqual(result.items[0]["reviews_count"], 7)
        self.assertEqual(
            request.headers["Authorization"],
            "Bearer test-access-token",
        )
        self.assertEqual(request.url, "https://api.producthunt.com/v2/api/graphql")
        self.assertEqual(request.payload["variables"], {"first": 5, "topic": "healthcare"})

    def test_product_hunt_graphql_errors_are_not_reported_as_empty_success(self) -> None:
        api_token = "test-access-token"
        _MockAsyncClient.response_payloads = []
        _MockAsyncClient.instances = []
        _MockAsyncClient.response_payload = {
            "errors": [{"message": f"Invalid request token {api_token}"}]
        }
        provider = DefaultSocialDataProvider(
            Settings(product_hunt_token=api_token, _env_file=None)
        )

        with patch("app.tools.social_tools.httpx.AsyncClient", _MockAsyncClient):
            result = asyncio.run(provider.fetch_product_hunt("healthcare"))

        self.assertEqual(result.status, "error")
        self.assertEqual(
            result.warnings,
            ["Product Hunt rejected the GraphQL request."],
        )
        self.assertNotIn(api_token, " ".join(result.warnings))

    def test_product_hunt_falls_back_to_idea_matched_launches(self) -> None:
        _MockAsyncClient.instances = []
        _MockAsyncClient.response_payloads = [
            {"data": {"posts": {"edges": []}}},
            {
                "data": {
                    "posts": {
                        "edges": [
                            {
                                "node": {
                                    "name": "ClinicFlow",
                                    "tagline": "Clinic scheduling made simple",
                                    "description": "Manage appointment scheduling.",
                                    "votesCount": 150,
                                    "topics": {"edges": [{"node": {"name": "Healthcare"}}]},
                                    "makers": [],
                                }
                            },
                            {
                                "node": {
                                    "name": "Writing Assistant",
                                    "tagline": "Draft better blog posts",
                                    "description": "AI writing for teams.",
                                    "votesCount": 500,
                                    "topics": {"edges": []},
                                    "makers": [],
                                }
                            },
                        ]
                    }
                }
            },
        ]
        provider = DefaultSocialDataProvider(
            Settings(product_hunt_token="test-access-token", _env_file=None)
        )

        with patch("app.tools.social_tools.httpx.AsyncClient", _MockAsyncClient):
            result = asyncio.run(
                provider.fetch_product_hunt("clinic scheduling", limit=3)
            )

        self.assertEqual(result.status, "live")
        self.assertEqual([item["name"] for item in result.items], ["ClinicFlow"])
        self.assertEqual(
            result.items[0]["matched_terms"],
            ["clinic", "scheduling"],
        )
        self.assertIn("broader results were filtered", result.warnings[0])
        first_request, fallback_request = _MockAsyncClient.last_instance.requests[-2:]
        self.assertEqual(
            first_request["payload"]["variables"]["topic"],
            "clinic-scheduling",
        )
        self.assertIsNone(fallback_request["payload"]["variables"]["topic"])


if __name__ == "__main__":
    unittest.main()
