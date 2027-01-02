# social.py — Social Intelligence layer: news/blogs/social/discussions/web.
# Search provider layer: keyed APIs if configured, always augmented by free
# Google News RSS / Bing RSS / DuckDuckGo / Reddit / Hacker News.
# Public web results only. No login-walled scraping, no fabricated posts.
# Honest empty state + unknowns listing providers tried/failed.
import asyncio
import re
from collections import Counter
from fastapi import APIRouter
from pydantic import BaseModel, Field
from app.agents.quality import provenance
from app.core.config import get_settings
from app.tools.search_providers import SearchProviderLayer, classify_source, dedupe_items
router = APIRouter(prefix="/agents/social", tags=["Social Intelligence"])


class SocialRequest(BaseModel):
    query: str = ""
    idea_name: str = ""
    sector: str = ""
    customer: str = ""
    location: str = "India"
    competitors: list[str] = Field(default_factory=list)
    source_types: list[str] = Field(
        default_factory=lambda: ["news", "blogs", "social", "discussions", "web"])
    max_items: int = Field(default=24, ge=1, le=50)


# Backwards-compatible alias (older imports/tests may use it).
def classify(url, title=""):
    return classify_source(url, title)


POS = {"growth", "launch", "funding", "profit", "success", "opportunity",
       "demand", "rising", "win", "best"}
NEG = {"fail", "loss", "complaint", "problem", "expensive", "fraud",
       "decline", "risk", "challenge", "struggle"}


def sentiment(text):
    w = set(re.findall(r"[a-z]+", text.lower()))
    p, n = len(w & POS), len(w & NEG)
    return ("positive" if p > n else "negative" if n > p else "neutral",
            round((p - n) / max(1, p + n), 2))


@router.get("/status")
async def status():
    layer = SearchProviderLayer(get_settings())
    providers = layer.provider_status()
    return {"agent": "Social Intelligence",
            "sources": ["news", "blogs", "social", "discussions", "web"],
            "search_providers": providers,
            "available_providers": providers["available"],
            "keyed_configured": providers["keyed_configured"],
            "note": ("Works without any key via Google News RSS, Bing RSS, "
                     "DuckDuckGo, Reddit and Hacker News. Public results "
                     "only; empty means providers failed, not invented news.")}


@router.post("/run")
async def run(req: SocialRequest):
    base = req.query.strip() or " ".join(
        x for x in [req.idea_name, req.sector, req.customer, req.location] if x
    ) or "startup India"
    queries = {
        "news": f"{base} news",
        "blogs": f"{base} blog article insights",
        "social": f"{base} LinkedIn Twitter YouTube discussion",
        "discussions": f"{base} reddit forum community discussion",
        "web": base,
    }
    layer = SearchProviderLayer(get_settings())
    wanted = [st for st in req.source_types if st in queries] or ["web"]
    per_type = max(6, min(15, req.max_items))
    results = await asyncio.gather(*(
        layer.search(queries[st], per_type, kinds={st}) for st in wanted
    ))
    warnings: list[str] = []
    raw: list[dict] = []
    for st, res in zip(wanted, results):
        warnings.extend(res.warnings)
        for it in res.items:
            raw.append({**it, "requested_type": st})
    items = []
    for it in dedupe_items(raw):
        title = (it.get("title") or "").strip()
        if not title:
            continue
        text = f"{title} {it.get('snippet', '')}"
        label, score = sentiment(text)
        items.append({
            "title": title, "url": it.get("url"),
            "snippet": it.get("snippet", ""),
            "publisher": it.get("publisher"),
            "published_at": str(it.get("published_at")) if it.get("published_at") else None,
            "source_type": it.get("source_type") or classify(it.get("url"), title),
            "requested_type": it.get("requested_type"),
            "provider": it.get("provider"),
            "sentiment": label, "sentiment_score": score,
            "competitor_mentions": [c for c in req.competitors
                                    if c.lower() in text.lower()],
        })
    # Round-robin across requested types so one type cannot flood the feed.
    buckets: dict[str, list[dict]] = {}
    for it in items:
        buckets.setdefault(it["requested_type"], []).append(it)
    ordered: list[dict] = []
    depth = max((len(v) for v in buckets.values()), default=0)
    for idx in range(depth):
        for st in wanted:
            bucket = buckets.get(st, [])
            if idx < len(bucket):
                ordered.append(bucket[idx])
    items = ordered[:req.max_items]
    words = Counter(
        w for i in items
        for w in re.findall(r"[a-z]{4,}", (i["title"] + " " + i["snippet"]).lower())
        if w not in {"with", "from", "that", "this", "your", "startup", "india", "about"})
    themes = [w for w, _ in words.most_common(8)]
    counts = Counter(i["sentiment"] for i in items)
    type_counts = Counter(i["source_type"] for i in items)
    provider_counts = Counter(i["provider"] for i in items if i.get("provider"))
    failed = sorted({w.split(" failed")[0] for w in warnings if " failed" in w})
    unknowns = []
    if not items:
        unknowns.append(
            "No live results returned from any provider "
            f"(tried free Google News/Bing/DuckDuckGo/Reddit/Hacker News"
            f"{'; failed: ' + ', '.join(failed) if failed else ''}). "
            "No news was fabricated; retry or add a keyed provider.")
    elif failed:
        unknowns.append(
            f"Some providers failed and coverage may be partial: {', '.join(failed)}.")
    if items and not any(i["source_type"] == "discussions" for i in items):
        unknowns.append("No public discussion/forum results found for this query.")
    return {"agent": "Social Intelligence", "query": base, "items": items,
            "themes": themes,
            "pain_points": [i["title"] for i in items if i["sentiment"] == "negative"][:5],
            "trending_topics": themes[:5], "sentiment_counts": dict(counts),
            "source_type_counts": dict(type_counts),
            "provider_counts": dict(provider_counts),
            "warnings": warnings[:12], "unknowns": unknowns,
            "provenance": provenance(
                "deterministic", req, sources_count=len(items),
                confidence=round(min(.85, .2 + len(items) * .03), 2) if items else 0,
                basis=("Confidence reflects number of openable public sources "
                       "returned across search providers; sentiment is a "
                       "keyword-based estimate."))}
