from email.utils import parsedate_to_datetime
import html
import re
from typing import Any, Protocol
from urllib.parse import quote_plus
import xml.etree.ElementTree as ET

import httpx

from app.core.config import Settings
from app.tools.base import ProviderFetchResult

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
    """Default async provider supporting keyed APIs plus free no-key fallbacks."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def _headers(self) -> dict[str, str]:
        return {"User-Agent": self._settings.user_agent}

    async def search_web(self, query: str, max_results: int = 5) -> ProviderFetchResult:
        """Query Tavily or Serper when configured, falling back to free web APIs."""
        warnings: list[str] = []

        if self._settings.tavily_api_key:
            try:
                async with httpx.AsyncClient(
                    timeout=self._settings.http_timeout_seconds,
                    headers=self._headers(),
                ) as client:
                    resp = await client.post(
                        "https://api.tavily.com/search",
                        json={
                            "api_key": self._settings.tavily_api_key,
                            "query": query,
                            "max_results": max_results,
                            "include_answer": False,
                        },
                    )
                    resp.raise_for_status()
                    data = resp.json()
                items = [
                    {
                        "title": r.get("title", ""),
                        "url": r.get("url"),
                        "snippet": r.get("content", ""),
                        "publisher": r.get("url", "").split("/")[2]
                        if r.get("url") and "://" in r.get("url", "")
                        else None,
                        "published_at": r.get("published_date"),
                    }
                    for r in data.get("results", [])[:max_results]
                ]
                if items:
                    return ProviderFetchResult(provider_name="tavily", status="live", items=items)
            except Exception as exc:
                warnings.append(f"Tavily search failed: {exc}")

        if self._settings.serper_api_key:
            try:
                async with httpx.AsyncClient(
                    timeout=self._settings.http_timeout_seconds,
                    headers={
                        **self._headers(),
                        "X-API-KEY": self._settings.serper_api_key,
                    },
                ) as client:
                    resp = await client.post(
                        "https://google.serper.dev/search",
                        json={"q": query, "num": max_results},
                    )
                    resp.raise_for_status()
                    data = resp.json()
                items = [
                    {
                        "title": r.get("title", ""),
                        "url": r.get("link"),
                        "snippet": r.get("snippet", ""),
                        "publisher": r.get("source"),
                        "published_at": r.get("date"),
                    }
                    for r in data.get("organic", [])[:max_results]
                ]
                if items:
                    return ProviderFetchResult(
                        provider_name="serper",
                        status="live",
                        items=items,
                        warnings=warnings,
                    )
            except Exception as exc:
                warnings.append(f"Serper search failed: {exc}")

        return await self._search_free_web(query, max_results, prior_warnings=warnings)

    async def search_arxiv(self, query: str, max_results: int = 5) -> ProviderFetchResult: ...
    async def search_ieee(self, query: str, max_results: int = 5) -> ProviderFetchResult: ...
    async def search_google_scholar(self, query: str, max_results: int = 5) -> ProviderFetchResult: ...
    async def search_news(self, query: str, max_results: int = 5) -> ProviderFetchResult: ...


class DefaultResearchDataProvider:
    """Default async provider supporting keyed APIs plus free no-key fallbacks."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def _headers(self) -> dict[str, str]:
        return {"User-Agent": self._settings.user_agent}

    async def search_web(self, query: str, max_results: int = 5) -> ProviderFetchResult:
        """Query Tavily or Serper when configured, falling back to free web APIs."""
        warnings: list[str] = []

        if self._settings.tavily_api_key:
            try:
                async with httpx.AsyncClient(
                    timeout=self._settings.http_timeout_seconds,
                    headers=self._headers(),
                ) as client:
                    resp = await client.post(
                        "https://api.tavily.com/search",
                        json={
                            "api_key": self._settings.tavily_api_key,
                            "query": query,
                            "max_results": max_results,
                            "include_answer": False,
                        },
                    )
                    resp.raise_for_status()
                    data = resp.json()
                items = [
                    {
                        "title": r.get("title", ""),
                        "url": r.get("url"),
                        "snippet": r.get("content", ""),
                        "publisher": r.get("url", "").split("/")[2]
                        if r.get("url") and "://" in r.get("url", "")
                        else None,
                        "published_at": r.get("published_date"),
                    }
                    for r in data.get("results", [])[:max_results]
                ]
                if items:
                    return ProviderFetchResult(provider_name="tavily", status="live", items=items)
            except Exception as exc:
                warnings.append(f"Tavily search failed: {exc}")

        if self._settings.serper_api_key:
            try:
                async with httpx.AsyncClient(
                    timeout=self._settings.http_timeout_seconds,
                    headers={
                        **self._headers(),
                        "X-API-KEY": self._settings.serper_api_key,
                    },
                ) as client:
                    resp = await client.post(
                        "https://google.serper.dev/search",
                        json={"q": query, "num": max_results},
                    )
                    resp.raise_for_status()
                    data = resp.json()
                items = [
                    {
                        "title": r.get("title", ""),
                        "url": r.get("link"),
                        "snippet": r.get("snippet", ""),
                        "publisher": r.get("source"),
                        "published_at": r.get("date"),
                    }
                    for r in data.get("organic", [])[:max_results]
                ]
                if items:
                    return ProviderFetchResult(
                        provider_name="serper",
                        status="live",
                        items=items,
                        warnings=warnings,
                    )
            except Exception as exc:
                warnings.append(f"Serper search failed: {exc}")

        return await self._search_free_web(query, max_results, prior_warnings=warnings)

    async def _search_free_web(
        self,
        query: str,
        max_results: int,
        *,
        prior_warnings: list[str] | None = None,
    ) -> ProviderFetchResult:
        """Free no-key web discovery via Wikipedia, GitHub, Hacker News, and DuckDuckGo APIs."""
        warnings = list(prior_warnings or [])
        items: list[dict[str, Any]] = []
        # Free public APIs return nothing for very long research queries;
        # search with a shortened keyword query instead.
        short_query = " ".join(query.split()[:8])

        async with httpx.AsyncClient(
            timeout=self._settings.http_timeout_seconds,
            headers=self._headers(),
        ) as client:
            # 1. Wikipedia Open Search API
            try:
                wiki_resp = await client.get(
                    "https://en.wikipedia.org/w/api.php",
                    params={
                        "action": "query",
                        "list": "search",
                        "srsearch": query,
                        "srlimit": max(2, max_results // 2),
                        "format": "json",
                        "utf8": 1,
                    },
                )
                if wiki_resp.status_code == 200:
                    for hit in wiki_resp.json().get("query", {}).get("search", []):
                        title = hit.get("title", "")
                        slug = quote_plus(title.replace(" ", "_"))
                        items.append(
                            {
                                "title": title,
                                "url": f"https://en.wikipedia.org/wiki/{slug}",
                                "snippet": _strip_html(hit.get("snippet")),
                                "publisher": "Wikipedia",
                                "published_at": hit.get("timestamp"),
                            }
                        )
            except Exception as exc:
                warnings.append(f"Wikipedia search failed: {exc}")

            # 2. Hacker News Algolia Search API (startup/product/tech signals)
            if len(items) < max_results:
                try:
                    hn_resp = await client.get(
                        "https://hn.algolia.com/api/v1/search",
                        params={"query": query, "hitsPerPage": max_results - len(items)},
                    )
                    if hn_resp.status_code == 200:
                        for hit in hn_resp.json().get("hits", []):
                            title = hit.get("title") or hit.get("story_title")
                            if not title:
                                continue
                            object_id = str(hit.get("objectID", ""))
                            items.append(
                                {
                                    "title": title,
                                    "url": hit.get("url")
                                    or f"https://news.ycombinator.com/item?id={object_id}",
                                    "snippet": _strip_html(
                                        hit.get("story_text") or hit.get("comment_text") or title
                                    )[:300],
                                    "publisher": "Hacker News",
                                    "published_at": hit.get("created_at"),
                                }
                            )
                except Exception as exc:
                    warnings.append(f"Hacker News free web search failed: {exc}")

            # 3. GitHub Public Repositories API (open-source alternatives & tech trends)
            if len(items) < max_results:
                try:
                    gh_resp = await client.get(
                        "https://api.github.com/search/repositories",
                        headers={
                            **self._headers(),
                            "Accept": "application/vnd.github+json",
                        },
                        params={"q": query, "per_page": max_results - len(items)},
                    )
                    if gh_resp.status_code == 200:
                        for repo in gh_resp.json().get("items", []):
                            items.append(
                                {
                                    "title": repo.get("full_name") or repo.get("name", ""),
                                    "url": repo.get("html_url"),
                                    "snippet": repo.get("description")
                                    or f"GitHub repository ({repo.get('stargazers_count', 0)} stars)",
                                    "publisher": "GitHub",
                                    "published_at": repo.get("updated_at"),
                                }
                            )
                except Exception as exc:
                    warnings.append(f"GitHub search failed: {exc}")

            # 4. DuckDuckGo Instant Answer JSON API (optional enrichment when 200 JSON)
            if len(items) < max_results:
                try:
                    ddg_resp = await client.get(
                        "https://api.duckduckgo.com/",
                        params={
                            "q": query,
                            "format": "json",
                            "no_html": 1,
                            "skip_disambig": 1,
                        },
                    )
                    if ddg_resp.status_code == 200 and ddg_resp.text.strip().startswith("{"):
                        ddg = ddg_resp.json()
                        if ddg.get("AbstractText") and ddg.get("AbstractURL"):
                            items.append(
                                {
                                    "title": ddg.get("Heading") or query,
                                    "url": ddg.get("AbstractURL"),
                                    "snippet": ddg.get("AbstractText"),
                                    "publisher": ddg.get("AbstractSource") or "DuckDuckGo",
                                    "published_at": None,
                                }
                            )
                except Exception as exc:
                    warnings.append(f"DuckDuckGo Instant Answer lookup failed: {exc}")

        status = "live" if items else "error"
        return ProviderFetchResult(
            provider_name="free_web_search",
            status=status,
            items=items[:max_results],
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

    async def search_news(self, query: str, max_results: int = 5) -> ProviderFetchResult:
        """Query NewsAPI when configured, or fall back to free Google News RSS."""
        warnings: list[str] = []
        if self._settings.news_api_key:
            try:
                async with httpx.AsyncClient(
                    timeout=self._settings.http_timeout_seconds,
                    headers=self._headers(),
                ) as client:
                    resp = await client.get(
                        "https://newsapi.org/v2/everything",
                        params={
                            "q": query,
                            "pageSize": max_results,
                            "sortBy": "publishedAt",
                            "language": "en",
                            "apiKey": self._settings.news_api_key,
                        },
                    )
                    resp.raise_for_status()
                    data = resp.json()
                items = [
                    {
                        "title": a.get("title", ""),
                        "publisher": a.get("source", {}).get("name"),
                        "published_at": a.get("publishedAt"),
                        "content": a.get("description") or a.get("content") or "",
                        "url": a.get("url"),
                    }
                    for a in data.get("articles", [])[:max_results]
                ]
                return ProviderFetchResult(
                    provider_name="news_api", status="live", items=items
                )
            except httpx.HTTPStatusError as exc:
                warnings.append(
                    f"NewsAPI lookup failed with HTTP {exc.response.status_code}."
                )
            except Exception as exc:
                warnings.append(f"NewsAPI lookup failed ({type(exc).__name__}).")

        # Free no-key fallback: Google News RSS
        encoded = quote_plus(query)
        rss_url = f"https://news.google.com/rss/search?q={encoded}&hl=en-US&gl=US&ceid=US:en"
        try:
            async with httpx.AsyncClient(
                timeout=self._settings.http_timeout_seconds,
                headers=self._headers(),
            ) as client:
                resp = await client.get(rss_url)
                resp.raise_for_status()
            root = ET.fromstring(resp.text)
            items: list[dict[str, Any]] = []
            for entry in root.findall("./channel/item")[:max_results]:
                raw_pub = entry.findtext("pubDate")
                iso_pub: str | None = None
                if raw_pub:
                    try:
                        iso_pub = parsedate_to_datetime(raw_pub).isoformat()
                    except (TypeError, ValueError):
                        iso_pub = None
                source_el = entry.find("source")
                items.append(
                    {
                        "title": (entry.findtext("title") or "").strip(),
                        "publisher": source_el.text.strip()
                        if source_el is not None and source_el.text
                        else "Google News",
                        "published_at": iso_pub,
                        "content": _strip_html(entry.findtext("description"))
                        or (entry.findtext("title") or "").strip(),
                        "url": entry.findtext("link"),
                    }
                )
            return ProviderFetchResult(
                provider_name="google_news_rss",
                status="live",
                items=items,
                warnings=warnings,
            )
        except Exception as exc:
            warnings.append(f"Google News RSS lookup failed: {exc}")
            return ProviderFetchResult(
                provider_name="google_news_rss",
                status="error",
                warnings=warnings,
            )
