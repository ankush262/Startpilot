import asyncio
import unittest
from unittest.mock import patch

import httpx

from app.core.config import Settings
from app.tools.search_providers import (
    SearchProviderLayer,
    classify_source,
    dedupe_items,
    parse_duckduckgo_html,
    parse_hacker_news,
    parse_reddit,
    parse_rss_items,
)

GOOGLE_RSS = """<?xml version="1.0"?><rss><channel>
<item><title>Edtech startups expand in India - Inc42</title>
<link>https://inc42.com/story/1</link>
<pubDate>Mon, 01 Jun 2026 10:00:00 GMT</pubDate>
<description>Funding &amp; growth news.</description>
<source url="https://inc42.com">Inc42</source></item>
<item><title>Campus marketplace raises seed - YourStory</title>
<link>https://yourstory.com/story/2</link>
<pubDate>Tue, 02 Jun 2026 10:00:00 GMT</pubDate>
<description>Student commerce.</description></item>
</channel></rss>"""

BING_RSS = """<?xml version="1.0"?><rss><channel>
<item><title>Edtech India blog insights</title>
<link>https://medium.com/@founder/edtech-india</link>
<pubDate>Wed, 03 Jun 2026 10:00:00 GMT</pubDate>
<description>Lessons from founders.</description></item>
<item><title>Edtech startups expand in India</title>
<link>https://inc42.com/story/1?utm_source=bing</link>
<description>Duplicate of Google News item.</description></item>
</channel></rss>"""

DDG_HTML = """
<div class="result"><a class="result__a"
 href="//duckduckgo.com/l/?uddg=https%3A%2F%2Fexample.com%2Fcampus%3Fref%3Dddg&amp;rut=x">
 Campus &amp; Marketplace Guide</a>
<a class="result__snippet">How student marketplaces work in India.</a></div>
<div class="result"><a class="result__a"
 href="https://www.reddit.com/r/startups/comments/abc">Reddit thread</a>
<a class="result__snippet">Founders discuss campus commerce.</a></div>
"""


class _Resp:
    def __init__(self, status=200, text="", json_data=None, ctype="text/html"):
        self.status_code = status
        self.text = text
        self._json = json_data
        self.headers = {"content-type": ctype}

    def json(self):
        return self._json

    def raise_for_status(self):
        if self.status_code >= 400:
            req = httpx.Request("GET", "https://example.com")
            raise httpx.HTTPStatusError(
                "err", request=req,
                response=httpx.Response(self.status_code, request=req))


class _MockClient:
    def __init__(self, *a, **kw):
        pass

    async def __aenter__(self):
        return self

    async def __aexit__(self, *a):
        return None

    async def post(self, url, **kw):
        if "serper" in url:
            return _Resp(403)
        return _Resp(404)

    async def get(self, url, **kw):
        if "news.google.com" in url:
            return _Resp(200, text=GOOGLE_RSS, ctype="application/rss+xml")
        if "bing.com/news" in url:
            return _Resp(200, text=BING_RSS, ctype="application/rss+xml")
        if "bing.com/search" in url:
            return _Resp(200, text=BING_RSS, ctype="application/rss+xml")
        if "duckduckgo.com" in url:
            return _Resp(200, text=DDG_HTML)
        if "reddit.com" in url:
            return _Resp(403, text="blocked")
        if "hn.algolia.com" in url:
            return _Resp(200, ctype="application/json", json_data={"hits": [
                {"objectID": "42", "title": "Ask HN: campus marketplace?",
                 "created_at": "2026-06-04T00:00:00Z", "points": 12,
                 "num_comments": 7, "author": "founder"}]})
        if "wikipedia.org" in url:
            return _Resp(200, ctype="application/json", json_data={
                "query": {"search": [{"title": "Electronic commerce",
                                      "snippet": "Online <b>commerce</b>.",
                                      "timestamp": "2026-01-01T00:00:00Z"}]}})
        if "api.github.com" in url:
            return _Resp(200, ctype="application/json", json_data={"items": [
                {"full_name": "org/campus", "html_url": "https://github.com/org/campus",
                 "description": "Campus marketplace", "stargazers_count": 9,
                 "updated_at": "2026-05-01T00:00:00Z"}]})
        return _Resp(404)


class TestParsers(unittest.TestCase):
    def test_google_news_rss_parse(self):
        items = parse_rss_items(GOOGLE_RSS, "google_news_rss", "news", 10)
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0]["title"], "Edtech startups expand in India")
        self.assertEqual(items[0]["publisher"], "Inc42")
        self.assertEqual(items[0]["source_type"], "news")
        self.assertTrue(items[0]["published_at"].startswith("2026-06-01"))

    def test_duckduckgo_uddg_decode(self):
        items = parse_duckduckgo_html(DDG_HTML, 10)
        self.assertEqual(items[0]["url"], "https://example.com/campus?ref=ddg")
        self.assertEqual(items[0]["title"], "Campus & Marketplace Guide")
        self.assertEqual(items[1]["source_type"], "discussions")

    def test_hn_and_reddit_parse(self):
        hn = parse_hacker_news({"hits": [{"objectID": "1", "title": "Ask HN",
                                          "created_at": "2026-01-01T00:00:00Z"}]})
        self.assertEqual(hn[0]["source_type"], "discussions")
        self.assertIn("news.ycombinator.com", hn[0]["url"])
        rd = parse_reddit({"data": {"children": [{"data": {
            "title": "Campus commerce", "permalink": "/r/startups/comments/x",
            "subreddit": "startups", "created_utc": 1767225600, "score": 5}}]}})
        self.assertEqual(rd[0]["publisher"], "r/startups")
        self.assertEqual(rd[0]["source_type"], "discussions")

    def test_classification_and_dedupe(self):
        self.assertEqual(classify_source("https://medium.com/@a/post"), "blogs")
        self.assertEqual(classify_source("https://linkedin.com/posts/x"), "social")
        self.assertEqual(classify_source("https://inc42.com/story"), "news")
        self.assertEqual(classify_source("https://example.com/page"), "web")
        items = dedupe_items([
            {"title": "Same Story", "url": "https://a.com/1?utm=x"},
            {"title": "same story", "url": "https://b.com/2"},
            {"title": "Other", "url": "https://a.com/1"},
        ])
        self.assertEqual(len(items), 1)


class TestLayer(unittest.TestCase):
    def test_serper_403_still_returns_free_results(self):
        layer = SearchProviderLayer(Settings(serper_api_key="x", _env_file=None))
        with patch("app.tools.search_providers.httpx.AsyncClient", _MockClient):
            res = asyncio.run(layer.search("edtech campus India", 12))
        self.assertEqual(res.status, "live")
        self.assertGreaterEqual(len(res.items), 5)
        providers = {i["provider"] for i in res.items}
        self.assertIn("google_news_rss", providers)
        self.assertTrue(any("serper failed with HTTP 403" in w for w in res.warnings))
        self.assertTrue(any("Providers tried" in w for w in res.warnings))
        # duplicate Inc42 story appears once
        self.assertEqual(
            sum(1 for i in res.items if "inc42.com/story/1" in (i["url"] or "")), 1)

    def test_status_lists_free_providers_without_keys(self):
        status = SearchProviderLayer(Settings(_env_file=None)).provider_status()
        self.assertFalse(status["keyed_configured"])
        for name in ("google_news_rss", "bing_rss", "duckduckgo", "reddit",
                     "hacker_news"):
            self.assertIn(name, status["available"])


if __name__ == "__main__":
    unittest.main()
