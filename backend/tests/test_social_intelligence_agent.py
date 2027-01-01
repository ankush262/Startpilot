import asyncio
import unittest

from app.agents.social_intelligence import SocialIntelligenceAgent
from app.schemas.social_intelligence import (
    SentimentLabel,
    SocialCapability,
    SocialIntelligenceRequest,
    SocialPlatform,
)
from app.tools.base import ProviderFetchResult


class FakeSocialProvider:
    """Deterministic social provider double covering all 7 platforms & 9 capabilities."""

    async def fetch_product_hunt(self, query: str, limit: int = 10) -> ProviderFetchResult:
        return ProviderFetchResult(
            provider_name="product_hunt",
            status="live",
            items=[
                {
                    "name": "AcmeLaunch",
                    "tagline": "AI workflow builder for AcmeAI users",
                    "description": "A workflow tool for early-stage teams.",
                    "website": "https://acmelaunch.example",
                    "votes_count": 420,
                    "comments_count": 45,
                    "reviews_count": 12,
                    "reviews_rating": 4.7,
                    "matched_terms": ["ai", "workflow"],
                    "launched_at": "2026-11-01T08:00:00Z",
                    "url": "https://www.producthunt.com/posts/acmelaunch",
                    "topics": ["Artificial Intelligence", "SaaS"],
                    "makers": ["Jane Founder"],
                }
            ],
        )

    async def fetch_linkedin_updates(
        self, query: str, companies: list[str], limit: int = 10
    ) -> ProviderFetchResult:
        return ProviderFetchResult(
            provider_name="linkedin",
            status="live",
            items=[
                {
                    "company_name": "AcmeAI",
                    "post_excerpt": "AcmeAI announces enterprise SOC2 compliance launch.",
                    "post_type": "announcement",
                    "published_at": "2026-11-10T10:00:00Z",
                    "likes": 180,
                    "comments": 22,
                    "shares": 14,
                    "strategic_signal": "Enterprise readiness push",
                    "url": "https://www.linkedin.com/feed/update/1",
                }
            ],
        )

    async def fetch_reddit(
        self, query: str, subreddits: list[str], limit: int = 10
    ) -> ProviderFetchResult:
        return ProviderFetchResult(
            provider_name="reddit",
            status="live",
            items=[
                {
                    "id": "r1",
                    "title": "AcmeAI pricing is expensive and slow for small startups",
                    "author": "founder_1",
                    "subreddit": "startups",
                    "text": "Great concept but hard and frustrating onboarding with AcmeAI.",
                    "url": "https://www.reddit.com/r/startups/comments/r1",
                    "created_utc": 1762000000,
                    "score": 64,
                    "num_comments": 19,
                }
            ],
        )

    async def fetch_facebook_communities(
        self, query: str, groups: list[str], limit: int = 10
    ) -> ProviderFetchResult:
        return ProviderFetchResult(
            provider_name="facebook",
            status="live",
            items=[
                {
                    "id": "fb1",
                    "title": "SaaS Founders Group thread",
                    "author": "group_member",
                    "group_name": "SaaS Founders",
                    "text": "Founders love fast validation checklists that are easy and helpful.",
                    "url": "https://www.facebook.com/groups/1/posts/fb1",
                    "created_at": "2026-11-12T12:00:00Z",
                    "likes": 15,
                    "comments": 4,
                }
            ],
        )

    async def fetch_x_trends(self, query: str, limit: int = 10) -> ProviderFetchResult:
        return ProviderFetchResult(
            provider_name="x",
            status="live",
            items=[
                {
                    "id": "x1",
                    "text": "Awesome momentum in evidence-backed founder tools this week!",
                    "author_id": "dev_founder",
                    "created_at": "2026-11-15T09:00:00Z",
                    "url": "https://x.com/i/web/status/x1",
                    "likes": 95,
                    "comments": 8,
                    "shares": 12,
                }
            ],
        )

    async def fetch_hacker_news(self, query: str, limit: int = 10) -> ProviderFetchResult:
        return ProviderFetchResult(
            provider_name="hacker_news",
            status="live",
            items=[
                {
                    "id": "hn1",
                    "title": "Show HN: Evidence-grounded startup validation vs AcmeAI",
                    "author": "pg_fan",
                    "text": "Clean workflow and useful citations for early teams.",
                    "url": "https://news.ycombinator.com/item?id=hn1",
                    "created_at": "2026-11-18T14:00:00Z",
                    "points": 140,
                    "num_comments": 32,
                }
            ],
        )

    async def fetch_youtube_insights(self, query: str, limit: int = 10) -> ProviderFetchResult:
        return ProviderFetchResult(
            provider_name="youtube",
            status="live",
            items=[
                {
                    "id": "yt1",
                    "title": "How founders validate B2B ideas fast",
                    "channel": "FounderLab",
                    "description": "Great breakdown of customer discovery and market sizing.",
                    "published_at": "2026-11-05T16:00:00Z",
                    "views": 12500,
                    "url": "https://www.youtube.com/watch?v=yt1",
                }
            ],
        )


class TestSocialIntelligenceAgent(unittest.TestCase):
    def test_all_9_capabilities_and_competitor_tracking(self) -> None:
        agent = SocialIntelligenceAgent(provider=FakeSocialProvider())
        request = SocialIntelligenceRequest(
            project_id="proj_1",
            topic="AI cofounder tools",
            keywords=["startup validation"],
            competitors=["AcmeAI"],
            subreddits=["startups"],
            linkedin_companies=["AcmeAI"],
            facebook_groups=["SaaS Founders"],
        )

        report = asyncio.run(agent.run(request))

        self.assertEqual(len(report.metadata.capabilities_executed), len(SocialCapability))
        self.assertEqual(len(report.product_hunt_launches), 1)
        self.assertEqual(
            report.product_hunt_launches[0].description,
            "A workflow tool for early-stage teams.",
        )
        self.assertEqual(
            report.product_hunt_launches[0].website,
            "https://acmelaunch.example",
        )
        self.assertEqual(report.product_hunt_launches[0].reviews_count, 12)
        self.assertEqual(
            report.product_hunt_launches[0].matched_terms,
            ["ai", "workflow"],
        )
        self.assertEqual(len(report.linkedin_updates), 1)
        self.assertEqual(len(report.reddit_discussions), 1)
        self.assertEqual(len(report.facebook_communities), 1)
        self.assertEqual(len(report.x_trends), 1)
        self.assertEqual(len(report.hacker_news_discussions), 1)
        self.assertEqual(len(report.youtube_insights), 1)

        self.assertIsNotNone(report.community_sentiment)
        self.assertEqual(report.community_sentiment.total_items_analyzed, 4)
        self.assertGreater(report.community_sentiment.positive_count, 0)
        self.assertGreater(report.community_sentiment.negative_count, 0)
        self.assertEqual(report.reddit_discussions[0].sentiment, SentimentLabel.NEGATIVE)

        self.assertEqual(len(report.competitor_social_tracking), 1)
        comp = report.competitor_social_tracking[0]
        self.assertEqual(comp.competitor_name, "AcmeAI")
        self.assertIn(SocialPlatform.REDDIT, comp.platforms_observed)
        self.assertIn(SocialPlatform.HACKER_NEWS, comp.platforms_observed)
        self.assertIn(SocialPlatform.LINKEDIN, comp.platforms_observed)
        self.assertIn(SocialPlatform.PRODUCT_HUNT, comp.platforms_observed)
        self.assertGreaterEqual(comp.mention_count, 4)


if __name__ == "__main__":
    unittest.main()
