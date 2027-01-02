from email.utils import parsedate_to_datetime
import html
import re
from typing import Any, Protocol
from urllib.parse import quote_plus
import xml.etree.ElementTree as ET

import httpx

from app.core.config import Settings
from app.tools.base import ProviderFetchResult
from app.tools.search_providers import SearchProviderLayer

_TAG_RE = re.compile(r"<[^>]+>")


def _strip_html(raw: str | None) -> str:
    if not raw:
        return ""
    return " ".join(_TAG_RE.sub(" ", html.unescape(raw)).split())


class ResearchDataProvider(Protocol):
    """Port interface for all Research & Market Intelligence external tools."""

    async def search_web(self, query: str, max_results: int = 5) -> ProviderFetchResult: ...
    async def search_arxiv(self, query: str, max_results: int = 5) -> ProviderFetchResult: ...
    async def search_ieee(self, query: str, max_results: int = 5) -> ProviderFetchResult: ...
    async def search_google_scholar(self, query: str, max_results: int = 5) -> ProviderFetchResult: ...
    async def search_news(self, query: str, max_results: int = 5) -> ProviderFetchResult: ...



class DefaultResearchDataProvider:
    """Research provider backed by the shared search provider layer.

    Web/news search runs keyed providers (Serper/Tavily/Brave/Google
    Programmable Search) when configured and always augments with free
    Google News RSS, Bing RSS, DuckDuckGo, Reddit and Hacker News, so a
    dead key never empties Aarav's citations.
    """

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._search = SearchProviderLayer(settings)

    def _headers(self) -> dict[str, str]:
        return {"User-Agent": self._settings.user_agent}

    def search_provider_status(self) -> dict:
        return self._search.provider_status()

    async def search_web(self, query: str, max_results: int = 5) -> ProviderFetchResult:
        return await self._search.search(query, max_results)

    async def search_news(self, query: str, max_results: int = 5) -> ProviderFetchResult:
        """NewsAPI when configured, augmented by free Google/Bing News RSS."""
        warnings: list[str] = []
        items: list[dict] = []
        if self._settings.news_api_key:
            try:
                async with httpx.AsyncClient(
                    timeout=self._settings.http_timeout_seconds,
                    headers=self._headers(),
                ) as client:
                    resp = await client.get(
                        "https://newsapi.org/v2/everything",
                        params={"q": query, "pageSize": max_results,
                                "sortBy": "publishedAt", "language": "en",
                                "apiKey": self._settings.news_api_key},
                    )
                    resp.raise_for_status()
                    data = resp.json()
                items = [
                    {
                        "title": a.get("title", ""),
                        "publisher": a.get("source", {}).get("name"),
                        "published_at": a.get("publishedAt"),
                        "snippet": a.get("description") or a.get("content") or "",
                        "content": a.get("description") or a.get("content") or "",
                        "url": a.get("url"),
                        "provider": "news_api",
                        "source_type": "news",
                    }
                    for a in data.get("articles", [])[:max_results]
                ]
            except httpx.HTTPStatusError as exc:
                warnings.append(f"NewsAPI lookup failed with HTTP {exc.response.status_code}.")
            except Exception as exc:
                warnings.append(f"NewsAPI lookup failed ({type(exc).__name__}).")
        free = await self._search.search_news(query, max_results)
        warnings.extend(free.warnings)
        from app.tools.search_providers import dedupe_items
        merged = dedupe_items([*items, *free.items])[:max_results]
        return ProviderFetchResult(
            provider_name="search_layer",
            status="live" if merged else "error",
            items=merged,
            warnings=warnings,
        )

    async def search_arxiv(self, query: str, max_results: int = 5) -> ProviderFetchResult:
        """Query the public arXiv Atom API (no API key required)."""
        encoded = quote_plus(query)
        url = (
            "https://export.arxiv.org/api/query"
            f"?search_query=all:{encoded}&start=0&max_results={max_results}"
        )
        try:
            async with httpx.AsyncClient(
                timeout=self._settings.http_timeout_seconds,
                headers=self._headers(),
            ) as client:
                resp = await client.get(url)
                resp.raise_for_status()
            root = ET.fromstring(resp.text)
            ns = {"atom": "http://www.w3.org/2005/Atom"}
            items: list[dict[str, Any]] = []
            for entry in root.findall("atom:entry", ns)[:max_results]:
                title = (entry.findtext("atom:title", default="", namespaces=ns) or "").strip()
                summary = (entry.findtext("atom:summary", default="", namespaces=ns) or "").strip()
                published = entry.findtext("atom:published", default=None, namespaces=ns)
                paper_url = entry.findtext("atom:id", default=None, namespaces=ns)
                authors = [
                    (a.findtext("atom:name", default="", namespaces=ns) or "").strip()
                    for a in entry.findall("atom:author", ns)
                ]
                items.append(
                    {
                        "title": " ".join(title.split()),
                        "authors": [a for a in authors if a],
                        "source": "arXiv",
                        "published_at": published,
                        "abstract": " ".join(summary.split()),
                        "url": paper_url,
                    }
                )
            return ProviderFetchResult(provider_name="arxiv", status="live", items=items)
        except Exception as exc:
            return ProviderFetchResult(
                provider_name="arxiv",
                status="error",
                warnings=[f"arXiv lookup failed: {exc}"],
            )

    async def search_ieee(self, query: str, max_results: int = 5) -> ProviderFetchResult:
        """Query IEEE Xplore metadata API when IEEE_API_KEY is configured."""
        if not self._settings.ieee_api_key:
            return ProviderFetchResult(
                provider_name="ieee",
                status="unconfigured",
                warnings=["Set IEEE_API_KEY to enable IEEE Xplore paper discovery."],
            )
        try:
            async with httpx.AsyncClient(
                timeout=self._settings.http_timeout_seconds,
                headers=self._headers(),
            ) as client:
                resp = await client.get(
                    "https://ieeexploreapi.ieee.org/api/v1/search/articles",
                    params={
                        "apikey": self._settings.ieee_api_key,
                        "querytext": query,
                        "max_records": max_results,
                    },
                )
                resp.raise_for_status()
                data = resp.json()
            items = [
                {
                    "title": art.get("title", ""),
                    "authors": [
                        a.get("full_name", "")
                        for a in art.get("authors", {}).get("authors", [])
                        if a.get("full_name")
                    ],
                    "source": "IEEE",
                    "published_at": art.get("publication_year"),
                    "abstract": art.get("abstract", ""),
                    "url": art.get("html_url") or art.get("pdf_url"),
                }
                for art in data.get("articles", [])[:max_results]
            ]
            return ProviderFetchResult(provider_name="ieee", status="live", items=items)
        except Exception as exc:
            return ProviderFetchResult(
                provider_name="ieee",
                status="error",
                warnings=[f"IEEE Xplore lookup failed: {exc}"],
            )

    async def search_google_scholar(
        self, query: str, max_results: int = 5
    ) -> ProviderFetchResult:
        """Query Google Scholar via SerpAPI or fall back to free OpenAlex scholarly index."""
        if self._settings.serpapi_key:
            try:
                async with httpx.AsyncClient(
                    timeout=self._settings.http_timeout_seconds,
                    headers=self._headers(),
                ) as client:
                    resp = await client.get(
                        "https://serpapi.com/search.json",
                        params={
                            "engine": "google_scholar",
                            "q": query,
                            "num": max_results,
                            "api_key": self._settings.serpapi_key,
                        },
                    )
                    resp.raise_for_status()
                    data = resp.json()
                items = [
                    {
                        "title": r.get("title", ""),
                        "authors": [
                            a.get("name", "")
                            for a in r.get("publication_info", {}).get("authors", [])
                            if a.get("name")
                        ],
                        "source": "Google Scholar",
                        "published_at": None,
                        "abstract": r.get("snippet", ""),
                        "url": r.get("link"),
                    }
                    for r in data.get("organic_results", [])[:max_results]
                ]
                return ProviderFetchResult(
                    provider_name="google_scholar", status="live", items=items
                )
            except Exception as exc:
                return ProviderFetchResult(
                    provider_name="google_scholar",
                    status="error",
                    warnings=[f"Google Scholar lookup failed: {exc}"],
                )

        # Free no-key scholarly fallback via OpenAlex API
        try:
            async with httpx.AsyncClient(
                timeout=self._settings.http_timeout_seconds,
                headers=self._headers(),
            ) as client:
                resp = await client.get(
                    "https://api.openalex.org/works",
                    params={"search": query, "per-page": max_results},
                )
                resp.raise_for_status()
                data = resp.json()
            items = [
                {
                    "title": w.get("title") or "Untitled work",
                    "authors": [
                        a.get("author", {}).get("display_name", "")
                        for a in w.get("authorships", [])[:5]
                        if a.get("author", {}).get("display_name")
                    ],
                    "source": "OpenAlex",
                    "published_at": w.get("publication_date"),
                    "abstract": (
                        f"OpenAlex scholarly work (cited_by_count={w.get('cited_by_count', 0)})."
                    ),
                    "url": w.get("doi") or w.get("id"),
                }
                for w in data.get("results", [])[:max_results]
            ]
            return ProviderFetchResult(provider_name="openalex", status="live", items=items)
        except Exception as exc:
            return ProviderFetchResult(
                provider_name="openalex",
                status="error",
                warnings=[f"OpenAlex scholarly lookup failed: {exc}"],
            )

