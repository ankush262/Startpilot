"""Search provider layer: keyed APIs first, free public providers always.

Order (all optional / env-gated, every failure is graceful):
  1. Serper / Tavily / Brave / Google Programmable Search (only if keys set)
  2. Google News RSS (India locale) — free, no key
  3. Bing RSS + Bing News RSS — free, no key
  4. DuckDuckGo HTML, then Lite — free, no key
  5. Reddit public JSON — free, no key (may 403 from some IPs)
  6. Hacker News Algolia API — free, no key
  7. Wikipedia + GitHub public APIs (supplemental research signals)

Public results only: no login-walled scraping, no fabricated items.
Every item carries its provider label and a classified source_type
(news | blogs | social | discussions | web). Warnings name the providers
tried/failed without leaking keys or request URLs.
"""
from __future__ import annotations

import asyncio
from copy import deepcopy
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import html
import re
import time
from typing import Any
from urllib.parse import parse_qs, quote_plus, unquote, urlparse, urlunparse
import xml.etree.ElementTree as ET

import httpx

from app.core.config import Settings
from app.tools.base import ProviderFetchResult

_TAG_RE = re.compile(r"<[^>]+>")
_CACHE: dict[str, tuple[float, ProviderFetchResult]] = {}
_CACHE_TTL_SECONDS = 300.0

DISCUSSION_DOMAINS = (
    "reddit.com", "news.ycombinator.com", "quora.com", "indiehackers.com",
    "producthunt.com", "stackoverflow.com", "stackexchange.com",
)
SOCIAL_DOMAINS = (
    "linkedin.com", "x.com", "twitter.com", "facebook.com", "instagram.com",
    "youtube.com", "threads.net",
)
BLOG_DOMAINS = (
    "medium.com", "substack.com", "dev.to", "hashnode", "wordpress.com",
    "blogspot.com", "ghost.io",
)
NEWS_HINTS = (
    "news", "timesofindia", "hindustantimes", "thehindu", "indianexpress",
    "livemint", "inc42", "yourstory", "entrackr", "techcrunch", "reuters",
    "bloomberg", "economictimes", "business-standard", "moneycontrol",
    "ndtv", "bbc.", "cnn.", "forbes", "wired", "theverge", "venturebeat",
    "gadgets360", "analyticsindiamag", "medianama", "factor-daily",
    "the-ken", "scroll.in", "theprint", "deccanherald",
)

# Which free providers serve which requested kind. Keyed providers serve all.
_FREE_BY_KIND: dict[str, tuple[str, ...]] = {
    "news": ("google_news_rss", "bing_news_rss"),
    "blogs": ("bing_rss", "duckduckgo"),
    "social": ("bing_rss", "duckduckgo"),
    "discussions": ("reddit", "hacker_news", "bing_rss", "duckduckgo"),
    "web": ("bing_rss", "duckduckgo", "google_news_rss", "wikipedia", "github"),
}
_ALL_FREE = (
    "google_news_rss", "bing_rss", "bing_news_rss", "duckduckgo",
    "reddit", "hacker_news", "wikipedia", "github",
)


def strip_html(raw: str | None) -> str:
    if not raw:
        return ""
    return " ".join(_TAG_RE.sub(" ", html.unescape(str(raw))).split())


def domain_of(url: str | None) -> str:
    if not url:
        return ""
    try:
        return (urlparse(url).hostname or "").lower().removeprefix("www.")
    except ValueError:
        return ""


def classify_source(url: str | None, title: str = "", hint: str | None = None) -> str:
    """Classify a result as news/blogs/social/discussions/web by domain."""
    u = (url or "").lower()
    host = domain_of(url)
    if any(d in host for d in DISCUSSION_DOMAINS):
        return "discussions"
    if any(d in host for d in SOCIAL_DOMAINS):
        return "social"
    if any(d in host for d in BLOG_DOMAINS) or "/blog" in u:
        return "blogs"
    if hint in {"news", "blogs", "social", "discussions", "web"} and hint == "news":
        return "news"
    if any(h in host for h in NEWS_HINTS):
        return "news"
    if hint in {"blogs", "social", "discussions"}:
        return hint
    return "web"


def normalize_url(url: str | None) -> str:
    if not url:
        return ""
    try:
        p = urlparse(url.strip())
        return urlunparse((p.scheme.lower(), p.netloc.lower(), p.path.rstrip("/"), "", "", ""))
    except ValueError:
        return url.strip().lower()


def dedupe_items(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen_url: set[str] = set()
    seen_title: set[str] = set()
    out: list[dict[str, Any]] = []
    for item in items:
        title = " ".join(str(item.get("title") or "").split())
        if not title:
            continue
        url_key = normalize_url(item.get("url"))
        title_key = re.sub(r"[^a-z0-9]+", " ", title.lower()).strip()
        if (url_key and url_key in seen_url) or (title_key and title_key in seen_title):
            continue
        if url_key:
            seen_url.add(url_key)
        if title_key:
            seen_title.add(title_key)
        out.append(item)
    return out


def _iso_date(raw: Any) -> str | None:
    if raw is None:
        return None
    text = str(raw).strip()
    if not text:
        return None
    try:
        return parsedate_to_datetime(text).astimezone(timezone.utc).isoformat()
    except (TypeError, ValueError):
        pass
    try:
        dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).isoformat()
    except ValueError:
        return text if re.match(r"^\d{4}", text) else None


def _item(title, url, snippet, publisher, published_at, provider, hint=None, **extra):
    title = " ".join(strip_html(str(title or "")).split())
    return {
        "title": title,
        "url": url,
        "snippet": strip_html(str(snippet or ""))[:600],
        "content": strip_html(str(snippet or ""))[:600],
        "publisher": publisher or domain_of(url) or provider,
        "published_at": _iso_date(published_at),
        "provider": provider,
        "source_type": classify_source(url, title, hint),
        **extra,
    }


def parse_rss_items(text: str, provider: str, hint: str | None = None,
                    max_results: int = 10) -> list[dict[str, Any]]:
    """Parse RSS 2.0 (Google News / Bing) items."""
    root = ET.fromstring(text)
    items: list[dict[str, Any]] = []
    for entry in root.findall("./channel/item")[:max_results]:
        title = (entry.findtext("title") or "").strip()
        link = (entry.findtext("link") or "").strip()
        if not title or not link:
            continue
        source_el = entry.find("source")
        publisher = (
            source_el.text.strip()
            if source_el is not None and source_el.text and source_el.text.strip()
            else None
        )
        # Google News titles end with " - Publisher"; split for a clean title.
        if provider == "google_news_rss" and " - " in title:
            head, _, tail = title.rpartition(" - ")
            if head and tail and len(tail) < 60:
                title, publisher = head.strip(), publisher or tail.strip()
        items.append(_item(
            title, link, entry.findtext("description"), publisher,
            entry.findtext("pubDate"), provider, hint,
        ))
    return items


_DDG_LINK_RE = re.compile(
    r'<a[^>]+class="[^"]*(?:result__a|result-link)[^"]*"[^>]+href="([^"]+)"[^>]*>(.*?)</a>',
    re.IGNORECASE | re.DOTALL,
)
_DDG_SNIPPET_RE = re.compile(
    r'class="[^"]*(?:result__snippet|result-snippet)[^"]*"[^>]*>(.*?)</a?>',
    re.IGNORECASE | re.DOTALL,
)


def _decode_ddg_url(href: str) -> str:
    href = html.unescape(href)
    if href.startswith("//"):
        href = "https:" + href
    parsed = urlparse(href)
    if "duckduckgo.com" in (parsed.hostname or ""):
        uddg = parse_qs(parsed.query).get("uddg", [None])[0]
        if uddg:
            return unquote(uddg)
    return href


def parse_duckduckgo_html(text: str, max_results: int = 10) -> list[dict[str, Any]]:
    """Parse DuckDuckGo HTML/Lite result pages (uddg redirects decoded)."""
    links = _DDG_LINK_RE.findall(text)
    snippets = _DDG_SNIPPET_RE.findall(text)
    items: list[dict[str, Any]] = []
    for idx, (href, raw_title) in enumerate(links[:max_results]):
        url = _decode_ddg_url(href)
        snippet = snippets[idx] if idx < len(snippets) else ""
        items.append(_item(raw_title, url, snippet, None, None, "duckduckgo"))
    return [i for i in items if i["title"] and i["url"]]


def parse_hacker_news(payload: dict[str, Any], max_results: int = 10) -> list[dict[str, Any]]:
    items = []
    for hit in (payload.get("hits") or [])[:max_results]:
        title = hit.get("title") or hit.get("story_title")
        if not title:
            continue
        object_id = str(hit.get("objectID", ""))
        url = hit.get("url") or f"https://news.ycombinator.com/item?id={object_id}"
        items.append(_item(
            title, url,
            hit.get("story_text") or hit.get("comment_text") or title,
            "Hacker News", hit.get("created_at"), "hacker_news", "discussions",
            score=int(hit.get("points") or 0),
            num_comments=int(hit.get("num_comments") or 0),
            author=hit.get("author"),
        ))
    return items


def parse_reddit(payload: dict[str, Any], max_results: int = 10) -> list[dict[str, Any]]:
    items = []
    children = (payload.get("data") or {}).get("children") or []
    for child in children[:max_results]:
        d = child.get("data") or {}
        permalink = d.get("permalink")
        url = f"https://www.reddit.com{permalink}" if permalink else d.get("url")
        created = d.get("created_utc")
        published = (
            datetime.fromtimestamp(float(created), tz=timezone.utc).isoformat()
            if created is not None else None
        )
        items.append(_item(
            d.get("title"), url, d.get("selftext") or d.get("title"),
            f"r/{d.get('subreddit')}" if d.get("subreddit") else "Reddit",
            published, "reddit", "discussions",
            score=int(d.get("score") or 0),
            num_comments=int(d.get("num_comments") or 0),
            author=d.get("author"),
        ))
    return [i for i in items if i["title"]]


class SearchProviderLayer:
    """Aggregate search across keyed + free providers with honest warnings."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    # -- status ---------------------------------------------------------
    def provider_status(self) -> dict[str, Any]:
        s = self._settings
        keyed = {
            "serper": bool(s.serper_api_key),
            "tavily": bool(s.tavily_api_key),
            "brave": bool(getattr(s, "brave_search_api_key", None)),
            "google_programmable_search": bool(
                getattr(s, "google_search_api_key", None)
                and getattr(s, "google_search_cx", None)
            ),
            "news_api": bool(s.news_api_key),
        }
        free = {
            "google_news_rss": True,
            "bing_rss": True,
            "bing_news_rss": True,
            "duckduckgo": True,
            "reddit": True,
            "hacker_news": True,
            "wikipedia": True,
            "github": True,
        }
        return {
            "keyed": keyed,
            "free": free,
            "available": [k for k, v in {**keyed, **free}.items() if v],
            "keyed_configured": any(keyed.values()),
            "note": (
                "Free providers (Google News RSS, Bing RSS, DuckDuckGo, "
                "Reddit, Hacker News) need no key; keyed providers are used "
                "first when configured. Public results only."
            ),
        }

    def _headers(self, extra: dict[str, str] | None = None) -> dict[str, str]:
        ua = self._settings.user_agent
        if "startpilot" not in ua.lower():
            ua = f"StartPilot/0.2 (+https://startpilotapp.vercel.app) {ua}"
        return {"User-Agent": ua, "Accept-Language": "en-IN,en;q=0.9", **(extra or {})}

    @staticmethod
    def _short(query: str, words: int = 8) -> str:
        cleaned = re.sub(r"\b(OR|AND|site:\S+)\b", " ", query)
        return " ".join(cleaned.split()[:words]) or query

    @classmethod
    def _query_variants(cls, query: str) -> list[str]:
        """Full query, then broadened variants.

        An unknown brand name (e.g. CampusKart) makes Google/Bing News
        return zero items; dropping the first token and keeping sector
        keywords restores real coverage.
        """
        words = cls._short(query, 8).split()
        variants = [" ".join(words)]
        if len(words) > 4:
            variants.append(" ".join(words[1:7]))
        if len(words) > 6:
            variants.append(" ".join(words[1:5]))
        return list(dict.fromkeys(v for v in variants if v))

    # -- individual providers -------------------------------------------
    async def _serper(self, client, query, n):
        resp = await client.post(
            "https://google.serper.dev/search",
            headers=self._headers({"X-API-KEY": self._settings.serper_api_key}),
            json={"q": query, "num": n, "gl": "in", "hl": "en"},
        )
        resp.raise_for_status()
        return [_item(r.get("title"), r.get("link"), r.get("snippet"),
                      r.get("source"), r.get("date"), "serper")
                for r in resp.json().get("organic", [])[:n]]

    async def _tavily(self, client, query, n):
        resp = await client.post(
            "https://api.tavily.com/search",
            headers=self._headers(),
            json={"api_key": self._settings.tavily_api_key, "query": query,
                  "max_results": n, "include_answer": False},
        )
        resp.raise_for_status()
        return [_item(r.get("title"), r.get("url"), r.get("content"), None,
                      r.get("published_date"), "tavily")
                for r in resp.json().get("results", [])[:n]]

    async def _brave(self, client, query, n):
        resp = await client.get(
            "https://api.search.brave.com/res/v1/web/search",
            headers=self._headers({
                "X-Subscription-Token": self._settings.brave_search_api_key,
                "Accept": "application/json",
            }),
            params={"q": query, "count": min(n, 20), "country": "IN"},
        )
        resp.raise_for_status()
        results = ((resp.json().get("web") or {}).get("results") or [])
        return [_item(r.get("title"), r.get("url"), r.get("description"), None,
                      r.get("age"), "brave") for r in results[:n]]

    async def _google_cse(self, client, query, n):
        resp = await client.get(
            "https://www.googleapis.com/customsearch/v1",
            headers=self._headers(),
            params={"key": self._settings.google_search_api_key,
                    "cx": self._settings.google_search_cx,
                    "q": query, "num": min(n, 10), "gl": "in"},
        )
        resp.raise_for_status()
        return [_item(r.get("title"), r.get("link"), r.get("snippet"),
                      r.get("displayLink"), None, "google_programmable_search")
                for r in resp.json().get("items", [])[:n]]

    async def _google_news_rss(self, client, query, n):
        for variant in self._query_variants(query):
            resp = await client.get(
                "https://news.google.com/rss/search", headers=self._headers(), params={"q": variant, "hl": "en-IN", "gl": "IN", "ceid": "IN:en"},
            )
            resp.raise_for_status()
            items = parse_rss_items(resp.text, "google_news_rss", "news", n)
            if items:
                return items
        return []

    async def _bing_rss(self, client, query, n):
        for variant in self._query_variants(query):
            resp = await client.get(
                "https://www.bing.com/search", headers=self._headers(), params={"q": variant, "format": "rss", "cc": "IN"},
            )
            resp.raise_for_status()
            items = parse_rss_items(resp.text, "bing_rss", None, n)
            if items:
                return items
        return []

    async def _bing_news_rss(self, client, query, n):
        for variant in self._query_variants(query):
            resp = await client.get(
                "https://www.bing.com/news/search", headers=self._headers(), params={"q": variant, "format": "rss", "cc": "IN"},
            )
            resp.raise_for_status()
            items = parse_rss_items(resp.text, "bing_news_rss", "news", n)
            if items:
                return items
        return []

    async def _duckduckgo(self, client, query, n):
        """DuckDuckGo Lite (POST) first — HTML endpoint bot-checks many IPs."""
        last_error: Exception | None = None
        attempts = [
            ("POST", "https://lite.duckduckgo.com/lite/"),
            ("GET", "https://html.duckduckgo.com/html/"),
            ("GET", "https://lite.duckduckgo.com/lite/"),
        ]
        for method, url in attempts:
            try:
                if method == "POST":
                    resp = await client.post(
                        url, headers=self._headers(),
                        data={"q": self._short(query, 10), "kl": "in-en"})
                else:
                    resp = await client.get(
                        url, headers=self._headers(),
                        params={"q": self._short(query, 10), "kl": "in-en"})
                resp.raise_for_status()
                items = parse_duckduckgo_html(resp.text, n)
                if items:
                    return items
                if "anomaly" in resp.text.lower():
                    last_error = RuntimeError("bot-check page returned")
            except Exception as exc:
                last_error = exc
        if last_error:
            raise last_error
        return []

    async def _reddit(self, client, query, n):
        resp = await client.get(
            "https://www.reddit.com/search.json",
            headers=self._headers(),
            params={"q": self._query_variants(query)[-1], "sort": "relevance",
                    "limit": n, "raw_json": 1},
        )
        resp.raise_for_status()
        if "json" not in resp.headers.get("content-type", ""):
            raise RuntimeError("non-JSON response (likely blocked)")
        return parse_reddit(resp.json(), n)

    async def _hacker_news(self, client, query, n):
        resp = await client.get(
            "https://hn.algolia.com/api/v1/search",
            headers=self._headers(),
            params={"query": self._query_variants(query)[-1], "hitsPerPage": n},
        )
        resp.raise_for_status()
        return parse_hacker_news(resp.json(), n)

    async def _wikipedia(self, client, query, n):
        resp = await client.get(
            "https://en.wikipedia.org/w/api.php", headers=self._headers(),
            params={"action": "query", "list": "search",
                    "srsearch": self._short(query, 8),
                    "srlimit": max(2, n // 2), "format": "json", "utf8": 1},
        )
        resp.raise_for_status()
        items = []
        for hit in resp.json().get("query", {}).get("search", []):
            title = hit.get("title", "")
            items.append(_item(
                title,
                f"https://en.wikipedia.org/wiki/{quote_plus(title.replace(' ', '_'))}",
                hit.get("snippet"), "Wikipedia", hit.get("timestamp"), "wikipedia",
            ))
        return items

    async def _github(self, client, query, n):
        resp = await client.get(
            "https://api.github.com/search/repositories",
            headers=self._headers({"Accept": "application/vnd.github+json"}),
            params={"q": self._short(query, 6), "per_page": max(2, n // 2)},
        )
        resp.raise_for_status()
        return [_item(
            repo.get("full_name") or repo.get("name"), repo.get("html_url"),
            repo.get("description") or f"GitHub repository ({repo.get('stargazers_count', 0)} stars)",
            "GitHub", repo.get("updated_at"), "github",
        ) for repo in resp.json().get("items", [])]

    def _provider_calls(self, kinds: set[str] | None):
        s = self._settings
        calls: list[tuple[str, Any]] = []
        if s.serper_api_key:
            calls.append(("serper", self._serper))
        if s.tavily_api_key:
            calls.append(("tavily", self._tavily))
        if getattr(s, "brave_search_api_key", None):
            calls.append(("brave", self._brave))
        if getattr(s, "google_search_api_key", None) and getattr(s, "google_search_cx", None):
            calls.append(("google_programmable_search", self._google_cse))
        if kinds:
            free: list[str] = []
            for kind in kinds:
                for name in _FREE_BY_KIND.get(kind, ()):
                    if name not in free:
                        free.append(name)
        else:
            free = list(_ALL_FREE)
        for name in free:
            calls.append((name, getattr(self, f"_{name}")))
        return calls

    # -- aggregate --------------------------------------------------------
    async def search(
        self,
        query: str,
        max_results: int = 10,
        *,
        kinds: set[str] | None = None,
        per_provider: int | None = None,
    ) -> ProviderFetchResult:
        """Search all suitable providers concurrently; dedupe and label.

        Keyed providers run first in ranking order, free providers always
        augment them so a dead key (e.g. Serper 403) never empties results.
        """
        query = " ".join(str(query or "").split())
        if not query:
            return ProviderFetchResult(
                provider_name="search_layer", status="error",
                warnings=["Empty search query."],
            )
        cache_key = f"{query.lower()}|{max_results}|{','.join(sorted(kinds or []))}"
        cached = _CACHE.get(cache_key)
        if cached and time.monotonic() - cached[0] < _CACHE_TTL_SECONDS:
            return deepcopy(cached[1])

        n = per_provider or max(5, min(15, max_results))
        calls = self._provider_calls(kinds)
        timeout = min(float(self._settings.http_timeout_seconds or 12), 10.0)

        async def run_one(name, fn):
            try:
                async with httpx.AsyncClient(
                    timeout=timeout, headers=self._headers(), follow_redirects=True
                ) as client:
                    items = await fn(client, query, n)
                return name, items or [], None
            except httpx.HTTPStatusError as exc:
                return name, [], f"{name} failed with HTTP {exc.response.status_code}"
            except Exception as exc:
                return name, [], f"{name} failed ({type(exc).__name__})"

        outcomes = await asyncio.gather(*(run_one(name, fn) for name, fn in calls))
        warnings: list[str] = []
        tried: list[str] = []
        merged: list[dict[str, Any]] = []
        # Round-robin by provider order so one provider cannot flood results
        # and news/discussion/social variety survives the cap.
        buckets = []
        for name, items, warning in outcomes:
            tried.append(name)
            if warning:
                warnings.append(warning)
            elif not items:
                warnings.append(f"{name} returned no results")
            buckets.append(items)
        depth = max((len(b) for b in buckets), default=0)
        for idx in range(depth):
            for bucket in buckets:
                if idx < len(bucket):
                    merged.append(bucket[idx])
        # Relevance gate for noisy RSS/HTML providers: Bing RSS in
        # particular returns generic pages for long queries. Drop items
        # sharing no significant query term; keyed/community providers
        # are trusted as-is.
        stop = {"the", "and", "for", "with", "from", "india", "news", "blog",
                "article", "insights", "discussion", "forum", "community",
                "linkedin", "twitter", "youtube", "reddit", "startup",
                "company", "products", "pricing", "customers", "roadmap"}
        terms = {w for w in re.findall(r"[a-z0-9]{3,}", query.lower()) if w not in stop}
        if terms:
            def relevant(item):
                if item.get("provider") in {"serper", "tavily", "brave",
                                            "google_programmable_search", "reddit"}:
                    return True
                hay = " ".join(str(item.get(k) or "") for k in
                               ("title", "publisher", "url")).lower()
                return any(term in hay for term in terms)
            merged = [i for i in merged if relevant(i)]
        items = dedupe_items(merged)
        if kinds:
            # Keep requested kinds first, but never discard real results.
            items.sort(key=lambda i: 0 if i.get("source_type") in kinds else 1)
        items = items[:max_results]
        result = ProviderFetchResult(
            provider_name="search_layer",
            status="live" if items else "error",
            items=items,
            warnings=[
                f"Providers tried: {', '.join(tried)}.",
                *warnings,
            ],
        )
        if items:
            _CACHE[cache_key] = (time.monotonic(), deepcopy(result))
        return result

    async def search_news(self, query: str, max_results: int = 10) -> ProviderFetchResult:
        return await self.search(query, max_results, kinds={"news"})
