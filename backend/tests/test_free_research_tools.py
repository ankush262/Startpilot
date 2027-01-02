import asyncio
import unittest
from unittest.mock import patch

import httpx

from app.core.config import Settings
from app.tools.research_tools import DefaultResearchDataProvider


class _MockResponse:
    def __init__(
        self,
        status_code: int,
        *,
        json_data=None,
        text: str = "",
        request_url: str = "https://example.com",
    ) -> None:
        self.status_code = status_code
        self._json_data = json_data
        self.text = text
        self.request_url = request_url
        self.headers = {"content-type": "application/json"}

    def json(self):
        return self._json_data

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            req = httpx.Request("GET", self.request_url)
            resp = httpx.Response(self.status_code, request=req)
            raise httpx.HTTPStatusError(
                f"error for url '{req.url}'", request=req, response=resp
            )


class _MockAsyncClient:
    def __init__(self, *args, **kwargs) -> None:
        pass

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        return None

    async def post(self, url: str, **kwargs):
        if "google.serper.dev" in url:
            return _MockResponse(403)
        return _MockResponse(404)

    async def get(self, url: str, **kwargs):
        if "newsapi.org" in url:
            api_key = kwargs.get("params", {}).get("apiKey", "")
            return _MockResponse(
                401,
                request_url=f"{url}?apiKey={api_key}",
            )
        if "en.wikipedia.org" in url:
            return _MockResponse(
                200,
                json_data={
                    "query": {
                        "search": [
                            {
                                "title": "Startup company",
                                "snippet": "A <span>startup</span> is a company.",
                                "timestamp": "2026-01-01T00:00:00Z",
                            }
                        ]
                    }
                },
            )
        if "hn.algolia.com" in url:
            return _MockResponse(
                200,
                json_data={
                    "hits": [
                        {
                            "objectID": "123",
                            "title": "Ask HN: Startup validation tools",
                            "url": "https://news.ycombinator.com/item?id=123",
                            "created_at": "2026-06-01T00:00:00Z",
                        }
                    ]
                },
            )
        if "api.github.com" in url:
            return _MockResponse(
                200,
                json_data={
                    "items": [
                        {
                            "full_name": "org/startpilot",
                            "html_url": "https://github.com/org/startpilot",
                            "description": "Founder workspace",
                            "updated_at": "2026-05-01T00:00:00Z",
                        }
                    ]
                },
            )
        if "api.duckduckgo.com" in url:
            return _MockResponse(202, text="")
        if "news.google.com/rss" in url:
            rss = (
                "<rss><channel><item>"
                "<title>AI Startups Raise Seed Rounds</title>"
                "<link>https://news.example.com/1</link>"
                "<pubDate>Mon, 01 Jun 2026 10:00:00 GMT</pubDate>"
                "<description>Funding news summary.</description>"
                "<source>ExampleNews</source>"
                "</item></channel></rss>"
            )
            return _MockResponse(200, text=rss)
        if "api.openalex.org" in url:
            return _MockResponse(
                200,
                json_data={
                    "results": [
                        {
                            "title": "Empirical Startup Validation",
                            "publication_date": "2026-02-01",
                            "cited_by_count": 12,
                            "doi": "https://doi.org/10.1000/xyz",
                            "authorships": [{"author": {"display_name": "Jane Doe"}}],
                        }
                    ]
                },
            )
        return _MockResponse(404)


class TestFreeResearchTools(unittest.TestCase):
    def test_serper_403_falls_back_to_free_web_search(self) -> None:
        settings = Settings(serper_api_key="invalid-test-key", _env_file=None)
        provider = DefaultResearchDataProvider(settings)

        with patch("app.tools.research_tools.httpx.AsyncClient", _MockAsyncClient), patch("app.tools.search_providers.httpx.AsyncClient", _MockAsyncClient):
            res = asyncio.run(provider.search_web("startup validation", max_results=4))

        self.assertEqual(res.provider_name, "search_layer")
        self.assertEqual(res.status, "live")
        self.assertGreaterEqual(len(res.items), 1)
        publishers = {item["publisher"] for item in res.items}
        # Relevance gate drops off-topic free results (Wikipedia/GitHub mocks).
        self.assertIn("Hacker News", publishers)

    def test_free_news_rss_and_openalex_fallbacks(self) -> None:
        settings = Settings(_env_file=None)
        provider = DefaultResearchDataProvider(settings)

        with patch("app.tools.research_tools.httpx.AsyncClient", _MockAsyncClient), patch("app.tools.search_providers.httpx.AsyncClient", _MockAsyncClient):
            news = asyncio.run(provider.search_news("AI startups", max_results=3))
            papers = asyncio.run(provider.search_google_scholar("startup validation", max_results=3))

        self.assertEqual(news.provider_name, "search_layer")
        self.assertEqual(news.status, "live")
        self.assertIn("ExampleNews", {i["publisher"] for i in news.items})

        self.assertEqual(papers.provider_name, "openalex")
        self.assertEqual(papers.status, "live")
        self.assertEqual(papers.items[0]["source"], "OpenAlex")

    def test_newsapi_error_warning_does_not_expose_api_key(self) -> None:
        api_key = "test-newsapi-secret"
        settings = Settings(news_api_key=api_key, _env_file=None)
        provider = DefaultResearchDataProvider(settings)

        with patch("app.tools.research_tools.httpx.AsyncClient", _MockAsyncClient), patch("app.tools.search_providers.httpx.AsyncClient", _MockAsyncClient):
            news = asyncio.run(provider.search_news("AI startups", max_results=3))

        self.assertEqual(news.provider_name, "search_layer")
        self.assertEqual(news.status, "live")
        self.assertIn("NewsAPI lookup failed with HTTP 401.", news.warnings)
        self.assertNotIn(api_key, " ".join(news.warnings))


if __name__ == "__main__":
    unittest.main()
