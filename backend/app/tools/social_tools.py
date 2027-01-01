import re

from typing import Any, Protocol

import httpx

from app.core.config import Settings
from app.tools.base import ProviderFetchResult


class SocialDataProvider(Protocol):
    """Port interface for all 7 social platform collectors."""

    async def fetch_product_hunt(self, query: str, limit: int = 10) -> ProviderFetchResult: ...
    async def fetch_linkedin_updates(
        self, query: str, companies: list[str], limit: int = 10
    ) -> ProviderFetchResult: ...
    async def fetch_reddit(
        self, query: str, subreddits: list[str], limit: int = 10
    ) -> ProviderFetchResult: ...
    async def fetch_facebook_communities(
        self, query: str, groups: list[str], limit: int = 10
    ) -> ProviderFetchResult: ...
    async def fetch_x_trends(self, query: str, limit: int = 10) -> ProviderFetchResult: ...
    async def fetch_hacker_news(self, query: str, limit: int = 10) -> ProviderFetchResult: ...
    async def fetch_youtube_insights(self, query: str, limit: int = 10) -> ProviderFetchResult: ...


class DefaultSocialDataProvider:
    """Default async social collector using public APIs and keyed platform adapters."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def _headers(self) -> dict[str, str]:
        return {"User-Agent": self._settings.user_agent}

    async def fetch_product_hunt(
        self, query: str, limit: int = 10
    ) -> ProviderFetchResult:
        """Query Product Hunt GraphQL API v2 when PRODUCT_HUNT_TOKEN is set."""
        if not self._settings.product_hunt_token:
            return ProviderFetchResult(
                provider_name="product_hunt",
                status="unconfigured",
                warnings=["Set PRODUCT_HUNT_TOKEN to enable Product Hunt monitoring."],
            )
        graphql_query = """
        query SearchPosts($first: Int!, $topic: String) {
          posts(first: $first, topic: $topic, order: VOTES) {
            edges {
              node {
                id
                name
                tagline
                description
                website
                votesCount
                commentsCount
                reviewsCount
                reviewsRating
                createdAt
                url
                topics { edges { node { name } } }
                makers { name }
              }
            }
          }
        }
        """
        try:
            async with httpx.AsyncClient(
                timeout=self._settings.http_timeout_seconds,
                headers={
                    **self._headers(),
                    "Authorization": f"Bearer {self._settings.product_hunt_token}",
                },
            ) as client:
                async def fetch_posts(first: int, topic: str | None) -> dict[str, Any]:
                    response = await client.post(
                        "https://api.producthunt.com/v2/api/graphql",
                        json={
                            "query": graphql_query,
                            "variables": {"first": first, "topic": topic},
                        },
                    )
                    response.raise_for_status()
                    return response.json()

                topic = re.sub(r"[^a-z0-9]+", "-", query.lower()).strip("-")
                payload = await fetch_posts(limit, topic or None)
                posts = (payload.get("data") or {}).get("posts") or {}
                edges = posts.get("edges") or []
                used_broad_search = bool(payload.get("errors")) or not edges
                if used_broad_search:
                    fallback_limit = min(max(limit * 2, limit), 20)
                    payload = await fetch_posts(fallback_limit, None)

            if payload.get("errors"):
                return ProviderFetchResult(
                    provider_name="product_hunt",
                    status="error",
                    warnings=["Product Hunt rejected the GraphQL request."],
                )

            posts = (payload.get("data") or {}).get("posts") or {}
            items = []
            for edge in (posts.get("edges") or []):
                node = edge.get("node", {})
                items.append(
                    {
                        "name": node.get("name", ""),
                        "tagline": node.get("tagline", ""),
                        "description": node.get("description", ""),
                        "website": node.get("website"),
                        "votes_count": node.get("votesCount", 0),
                        "comments_count": node.get("commentsCount", 0),
                        "reviews_count": node.get("reviewsCount", 0),
                        "reviews_rating": node.get("reviewsRating"),
                        "launched_at": node.get("createdAt"),
                        "url": node.get("url"),
                        "topics": [
                            t.get("node", {}).get("name", "")
                            for t in node.get("topics", {}).get("edges", [])
                            if t.get("node", {}).get("name")
                        ],
                        "makers": [
                            m.get("name", "")
                            for m in node.get("makers", [])
                            if m.get("name")
                        ],
                    }
                )

            warnings: list[str] = []
            if used_broad_search:
                terms = {
                    term
                    for term in re.findall(r"[a-z0-9]+", query.lower())
                    if len(term) > 1
                    and term not in {
                        "a", "an", "and", "for", "from", "in", "of", "on", "or",
                        "the", "to", "with", "app", "company", "idea", "platform",
                        "product", "solution", "startup", "tool",
                    }
                }
                if terms:
                    for item in items:
                        searchable_terms = set(
                            re.findall(
                                r"[a-z0-9]+",
                                " ".join(
                                    [
                                        item["name"],
                                        item["tagline"],
                                        item["description"],
                                        *item["topics"],
                                    ]
                                ).lower(),
                            )
                        )
                        item["matched_terms"] = sorted(terms & searchable_terms)
                    items = [
                        item for item in items if item.get("matched_terms")
                    ]
                    items.sort(
                        key=lambda item: (
                            len(item["matched_terms"]),
                            item["votes_count"],
                        ),
                        reverse=True,
                    )
                warnings.append(
                    "No topic-specific launches were returned; broader results were filtered against the idea keywords."
                )

            return ProviderFetchResult(
                provider_name="product_hunt",
                status="live",
                items=items[:limit],
                warnings=warnings,
            )
        except httpx.HTTPStatusError as exc:
            return ProviderFetchResult(
                provider_name="product_hunt",
                status="error",
                warnings=[f"Product Hunt fetch failed with HTTP {exc.response.status_code}."],
            )
        except Exception as exc:
            return ProviderFetchResult(
                provider_name="product_hunt",
                status="error",
                warnings=[f"Product Hunt fetch failed ({type(exc).__name__})."],
            )

    async def fetch_linkedin_updates(
        self, query: str, companies: list[str], limit: int = 10
    ) -> ProviderFetchResult:
        """Adapter for LinkedIn company updates (requires authorized API token)."""
        if not self._settings.linkedin_access_token:
            return ProviderFetchResult(
                provider_name="linkedin",
                status="unconfigured",
                warnings=[
                    "Set LINKEDIN_ACCESS_TOKEN (authorized organization scope) to fetch LinkedIn updates."
                ],
            )
        return ProviderFetchResult(
            provider_name="linkedin",
            status="unconfigured",
            warnings=[
                "LinkedIn organization URN mapping required per tracked company before live polling."
            ],
        )

    async def fetch_reddit(
        self, query: str, subreddits: list[str], limit: int = 10
    ) -> ProviderFetchResult:
        """Query Reddit public JSON search endpoint."""
        url = (
            f"https://www.reddit.com/r/{'+'.join(subreddits)}/search.json"
            if subreddits
            else "https://www.reddit.com/search.json"
        )
        params: dict[str, Any] = {"q": query, "sort": "relevance", "limit": limit}
        if subreddits:
            params["restrict_sr"] = 1
        try:
            async with httpx.AsyncClient(
                timeout=self._settings.http_timeout_seconds,
                headers=self._headers(),
            ) as client:
                resp = await client.get(url, params=params)
                resp.raise_for_status()
                payload = resp.json()
            children = payload.get("data", {}).get("children", [])
            items = []
            for child in children[:limit]:
                d = child.get("data", {})
                permalink = d.get("permalink")
                items.append(
                    {
                        "id": str(d.get("id", "")),
                        "title": d.get("title", ""),
                        "author": d.get("author"),
                        "subreddit": d.get("subreddit"),
                        "text": (d.get("selftext") or d.get("title") or "")[:600],
                        "url": f"https://www.reddit.com{permalink}" if permalink else d.get("url"),
                        "created_utc": d.get("created_utc"),
                        "score": int(d.get("score", 0)),
                        "num_comments": int(d.get("num_comments", 0)),
                    }
                )
            return ProviderFetchResult(provider_name="reddit", status="live", items=items)
        except Exception as exc:
            return ProviderFetchResult(
                provider_name="reddit",
                status="error",
                warnings=[f"Reddit fetch failed: {exc}"],
            )

    async def fetch_facebook_communities(
        self, query: str, groups: list[str], limit: int = 10
    ) -> ProviderFetchResult:
        """Adapter for Facebook Groups API when authorized token is provided."""
        if not self._settings.facebook_access_token:
            return ProviderFetchResult(
                provider_name="facebook",
                status="unconfigured",
                warnings=[
                    "Set FACEBOOK_ACCESS_TOKEN with approved group permissions to monitor Facebook communities."
                ],
            )
        return ProviderFetchResult(
            provider_name="facebook",
            status="unconfigured",
            warnings=["Facebook Graph group IDs and app review scope required for live reads."],
        )

    async def fetch_x_trends(self, query: str, limit: int = 10) -> ProviderFetchResult:
        """Query X (Twitter) API v2 recent search when X_BEARER_TOKEN is set."""
        if not self._settings.x_bearer_token:
            return ProviderFetchResult(
                provider_name="x",
                status="unconfigured",
                warnings=["Set X_BEARER_TOKEN to enable X trends and search monitoring."],
            )
        try:
            async with httpx.AsyncClient(
                timeout=self._settings.http_timeout_seconds,
                headers={
                    **self._headers(),
                    "Authorization": f"Bearer {self._settings.x_bearer_token}",
                },
            ) as client:
                resp = await client.get(
                    "https://api.twitter.com/2/tweets/search/recent",
                    params={
                        "query": f"{query} -is:retweet lang:en",
                        "max_results": max(10, min(limit, 100)),
                        "tweet.fields": "created_at,public_metrics,author_id",
                    },
                )
                resp.raise_for_status()
                payload = resp.json()
            items = []
            for tweet in payload.get("data", [])[:limit]:
                metrics = tweet.get("public_metrics", {})
                tid = str(tweet.get("id", ""))
                items.append(
                    {
                        "id": tid,
                        "text": tweet.get("text", ""),
                        "author_id": tweet.get("author_id"),
                        "created_at": tweet.get("created_at"),
                        "url": f"https://x.com/i/web/status/{tid}" if tid else None,
                        "likes": metrics.get("like_count", 0),
                        "comments": metrics.get("reply_count", 0),
                        "shares": metrics.get("retweet_count", 0),
                    }
                )
            return ProviderFetchResult(provider_name="x", status="live", items=items)
        except Exception as exc:
            return ProviderFetchResult(
                provider_name="x",
                status="error",
                warnings=[f"X search failed: {exc}"],
            )

    async def fetch_hacker_news(
        self, query: str, limit: int = 10
    ) -> ProviderFetchResult:
        """Query public Hacker News Algolia Search API (no API key required)."""
        try:
            async with httpx.AsyncClient(
                timeout=self._settings.http_timeout_seconds,
                headers=self._headers(),
            ) as client:
                resp = await client.get(
                    "https://hn.algolia.com/api/v1/search",
                    params={"query": query, "hitsPerPage": limit},
                )
                resp.raise_for_status()
                payload = resp.json()
            items = []
            for hit in payload.get("hits", [])[:limit]:
                object_id = str(hit.get("objectID", ""))
                items.append(
                    {
                        "id": object_id,
                        "title": hit.get("title") or hit.get("story_title") or "",
                        "author": hit.get("author"),
                        "text": (hit.get("story_text") or hit.get("comment_text") or hit.get("title") or "")[:600],
                        "url": hit.get("url")
                        or (f"https://news.ycombinator.com/item?id={object_id}" if object_id else None),
                        "created_at": hit.get("created_at"),
                        "points": int(hit.get("points") or 0),
                        "num_comments": int(hit.get("num_comments") or 0),
                    }
                )
            return ProviderFetchResult(provider_name="hacker_news", status="live", items=items)
        except Exception as exc:
            return ProviderFetchResult(
                provider_name="hacker_news",
                status="error",
                warnings=[f"Hacker News fetch failed: {exc}"],
            )

    async def fetch_youtube_insights(
        self, query: str, limit: int = 10
    ) -> ProviderFetchResult:
        """Query YouTube Data API v3 search endpoint when YOUTUBE_API_KEY is set."""
        if not self._settings.youtube_api_key:
            return ProviderFetchResult(
                provider_name="youtube",
                status="unconfigured",
                warnings=["Set YOUTUBE_API_KEY to enable YouTube startup insights."],
            )
        try:
            async with httpx.AsyncClient(
                timeout=self._settings.http_timeout_seconds,
                headers=self._headers(),
            ) as client:
                resp = await client.get(
                    "https://www.googleapis.com/youtube/v3/search",
                    params={
                        "part": "snippet",
                        "q": query,
                        "type": "video",
                        "maxResults": limit,
                        "key": self._settings.youtube_api_key,
                    },
                )
                resp.raise_for_status()
                payload = resp.json()
            items = []
            for item in payload.get("items", [])[:limit]:
                vid = item.get("id", {}).get("videoId")
                snip = item.get("snippet", {})
                items.append(
                    {
                        "id": vid or "",
                        "title": snip.get("title", ""),
                        "channel": snip.get("channelTitle"),
                        "description": snip.get("description", ""),
                        "published_at": snip.get("publishedAt"),
                        "url": f"https://www.youtube.com/watch?v={vid}" if vid else None,
                    }
                )
            return ProviderFetchResult(provider_name="youtube", status="live", items=items)
        except Exception as exc:
            return ProviderFetchResult(
                provider_name="youtube",
                status="error",
                warnings=[f"YouTube search failed: {exc}"],
            )
