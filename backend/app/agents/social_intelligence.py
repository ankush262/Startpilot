import asyncio
from datetime import datetime, timezone
from typing import Any

from app.agents.base import BaseSpecialistAgent, RunContext
from app.schemas.evidence import ClaimCategory, SourceType
from app.schemas.social_intelligence import (
    CompetitorSocialActivity,
    EngagementMetrics,
    LinkedInCompanyUpdate,
    PlatformSentimentSummary,
    ProductHuntLaunch,
    SentimentBreakdown,
    SentimentLabel,
    SocialCapability,
    SocialIntelligenceReport,
    SocialIntelligenceRequest,
    SocialPlatform,
    SocialPostSignal,
    YouTubeStartupInsight,
)
from app.tools.base import ProviderFetchResult, parse_iso_datetime, score_text_sentiment
from app.tools.social_tools import SocialDataProvider


class SocialIntelligenceAgent(
    BaseSpecialistAgent[SocialIntelligenceRequest, SocialIntelligenceReport]
):
    """Specialist agent delivering 9 social and community intelligence capabilities."""

    agent_name = "social_intelligence"

    def __init__(self, provider: SocialDataProvider) -> None:
        self._provider = provider

    async def run(
        self, request: SocialIntelligenceRequest
    ) -> SocialIntelligenceReport:
        """Execute selected Social Intelligence capabilities concurrently."""
        ctx = RunContext(self.agent_name)
        requested = set(request.capabilities)
        # Keep search queries focused so community search engines (HN/Reddit) match relevant threads.
        query = request.keywords[0] if request.keywords else request.topic

        # Fan out platform fetches concurrently. Also fetch competitor queries if needed.
        tasks: dict[str, Any] = {}
        need_sentiment = SocialCapability.COMMUNITY_SENTIMENT in requested
        need_comp_tracking = (
            SocialCapability.COMPETITOR_SOCIAL_TRACKING in requested
            and bool(request.competitors)
        )

        if SocialCapability.PRODUCT_HUNT_MONITORING in requested:
            tasks["product_hunt"] = self._provider.fetch_product_hunt(
                request.topic, limit=request.max_items_per_platform
            )
        if SocialCapability.LINKEDIN_COMPANY_UPDATES in requested or need_comp_tracking:
            companies = request.linkedin_companies or request.competitors
            tasks["linkedin"] = self._provider.fetch_linkedin_updates(
                query, companies=companies, limit=request.max_items_per_platform
            )
        if SocialCapability.REDDIT_DISCUSSIONS in requested or need_sentiment or need_comp_tracking:
            tasks["reddit"] = self._provider.fetch_reddit(
                query, subreddits=request.subreddits, limit=request.max_items_per_platform
            )
        if SocialCapability.FACEBOOK_COMMUNITIES in requested:
            tasks["facebook"] = self._provider.fetch_facebook_communities(
                query, groups=request.facebook_groups, limit=request.max_items_per_platform
            )
        if SocialCapability.X_TRENDS in requested or need_sentiment or need_comp_tracking:
            tasks["x"] = self._provider.fetch_x_trends(
                query, limit=request.max_items_per_platform
            )
        if SocialCapability.HACKER_NEWS in requested or need_sentiment or need_comp_tracking:
            tasks["hacker_news"] = self._provider.fetch_hacker_news(
                query, limit=request.max_items_per_platform
            )
        if SocialCapability.YOUTUBE_STARTUP_INSIGHTS in requested:
            tasks["youtube"] = self._provider.fetch_youtube_insights(
                f"{request.topic} startup", limit=request.max_items_per_platform
            )

        if need_comp_tracking:
            for comp in request.competitors:
                tasks[f"comp_hn:{comp}"] = self._provider.fetch_hacker_news(
                    comp, limit=min(5, request.max_items_per_platform)
                )
                tasks[f"comp_reddit:{comp}"] = self._provider.fetch_reddit(
                    comp, subreddits=request.subreddits, limit=min(5, request.max_items_per_platform)
                )

        results: dict[str, ProviderFetchResult] = {}
        if tasks:
            keys = list(tasks.keys())
            fetched = await asyncio.gather(*tasks.values())
            for key, res in zip(keys, fetched):
                ctx.record_provider(res)
                results[key] = res

        product_hunt = (
            self._build_product_hunt(results.get("product_hunt"), ctx)
            if SocialCapability.PRODUCT_HUNT_MONITORING in requested
            else []
        )
        linkedin = (
            self._build_linkedin(results.get("linkedin"), ctx)
            if SocialCapability.LINKEDIN_COMPANY_UPDATES in requested
            else []
        )
        reddit = (
            self._normalize_posts(
                SocialPlatform.REDDIT, results.get("reddit"), ctx, request.topic
            )
            if SocialCapability.REDDIT_DISCUSSIONS in requested
            or need_sentiment
            or need_comp_tracking
            else []
        )
        facebook = (
            self._normalize_posts(
                SocialPlatform.FACEBOOK, results.get("facebook"), ctx, request.topic
            )
            if SocialCapability.FACEBOOK_COMMUNITIES in requested
            else []
        )
        x_trends = (
            self._normalize_posts(SocialPlatform.X, results.get("x"), ctx, request.topic)
            if SocialCapability.X_TRENDS in requested
            or need_sentiment
            or need_comp_tracking
            else []
        )
        hacker_news = (
            self._normalize_posts(
                SocialPlatform.HACKER_NEWS, results.get("hacker_news"), ctx, request.topic
            )
            if SocialCapability.HACKER_NEWS in requested
            or need_sentiment
            or need_comp_tracking
            else []
        )
        youtube = (
            self._build_youtube(results.get("youtube"), ctx)
            if SocialCapability.YOUTUBE_STARTUP_INSIGHTS in requested
            else []
        )

        all_posts = [*reddit, *facebook, *x_trends, *hacker_news]
        sentiment = (
            self._compute_community_sentiment(all_posts, product_hunt, youtube, ctx)
            if need_sentiment
            else None
        )
        competitor_tracking = (
            self._track_competitors(request, all_posts, linkedin, product_hunt, results, ctx)
            if SocialCapability.COMPETITOR_SOCIAL_TRACKING in requested
            else []
        )

        return SocialIntelligenceReport(
            project_id=request.project_id,
            topic=request.topic,
            product_hunt_launches=product_hunt if SocialCapability.PRODUCT_HUNT_MONITORING in requested else [],
            linkedin_updates=linkedin,
            reddit_discussions=reddit if SocialCapability.REDDIT_DISCUSSIONS in requested else [],
            facebook_communities=facebook,
            x_trends=x_trends if SocialCapability.X_TRENDS in requested else [],
            hacker_news_discussions=hacker_news if SocialCapability.HACKER_NEWS in requested else [],
            youtube_insights=youtube,
            community_sentiment=sentiment,
            competitor_social_tracking=competitor_tracking,
            citations=ctx.citations.all(),
            evidence_items=ctx.evidence,
            conflicts=ctx.conflicts,
            unknowns=ctx.unknowns,
            metadata=ctx.build_metadata([c.value for c in request.capabilities]),
        )

    def _build_product_hunt(
        self, res: ProviderFetchResult | None, ctx: RunContext
    ) -> list[ProductHuntLaunch]:
        items = res.items if res else []
        if not items:
            ctx.add_unknown(
                topic="product_hunt_monitoring",
                question=(
                    "No Product Hunt launches returned "
                    f"(provider status: {res.status if res else 'missing'})."
                ),
                impact="low",
            )
            return []

        launches: list[ProductHuntLaunch] = []
        for item in items:
            name = item.get("name") or "Unnamed launch"
            tagline = item.get("tagline") or ""
            cid = ctx.citations.register(
                title=f"Product Hunt: {name}",
                url=item.get("url"),
                source_type=SourceType.SOCIAL_POST,
                publisher="Product Hunt",
                published_at=parse_iso_datetime(item.get("launched_at")),
                snippet=tagline,
                confidence=0.8,
            )
            launches.append(
                ProductHuntLaunch(
                    name=name,
                    tagline=tagline,
                    description=item.get("description") or "",
                    website=item.get("website"),
                    votes_count=int(item.get("votes_count") or 0),
                    comments_count=int(item.get("comments_count") or 0),
                    reviews_count=int(item.get("reviews_count") or 0),
                    reviews_rating=item.get("reviews_rating"),
                    matched_terms=item.get("matched_terms", []),
                    topics=item.get("topics", []),
                    launched_at=parse_iso_datetime(item.get("launched_at")),
                    makers=item.get("makers", []),
                    url=item.get("url"),
                    citation_id=cid,
                )
            )
        ctx.add_evidence(
            statement=f"Tracked {len(launches)} Product Hunt launch(es).",
            category=ClaimCategory.FACT,
            confidence=0.8,
            citation_ids=[l.citation_id for l in launches[:5]],
        )
        return launches

    def _build_linkedin(
        self, res: ProviderFetchResult | None, ctx: RunContext
    ) -> list[LinkedInCompanyUpdate]:
        items = res.items if res else []
        if not items:
            ctx.add_unknown(
                topic="linkedin_company_updates",
                question="No LinkedIn company updates retrieved without authorized LinkedIn API access.",
                impact="medium",
            )
            return []

        updates: list[LinkedInCompanyUpdate] = []
        for item in items:
            company = item.get("company_name") or "Unknown company"
            excerpt = item.get("post_excerpt") or item.get("text") or ""
            cid = ctx.citations.register(
                title=f"LinkedIn update: {company}",
                url=item.get("url"),
                source_type=SourceType.SOCIAL_POST,
                publisher="LinkedIn",
                published_at=parse_iso_datetime(item.get("published_at")),
                snippet=excerpt,
                confidence=0.75,
            )
            updates.append(
                LinkedInCompanyUpdate(
                    company_name=company,
                    post_excerpt=excerpt,
                    post_type=item.get("post_type", "company_update"),
                    published_at=parse_iso_datetime(item.get("published_at")),
                    engagement=EngagementMetrics(
                        likes=int(item.get("likes") or 0),
                        comments=int(item.get("comments") or 0),
                        shares=int(item.get("shares") or 0),
                    ),
                    strategic_signal=item.get("strategic_signal")
                    or "Company positioning or hiring/product announcement.",
                    url=item.get("url"),
                    citation_id=cid,
                )
            )
        return updates

    def _normalize_posts(
        self,
        platform: SocialPlatform,
        res: ProviderFetchResult | None,
        ctx: RunContext,
        topic: str,
    ) -> list[SocialPostSignal]:
        """Unified normalizer across Reddit, Facebook, X, and Hacker News."""
        items = res.items if res else []
        if not items:
            ctx.add_unknown(
                topic=f"{platform.value}_monitoring",
                question=f"No {platform.value} posts retrieved for '{topic}' (status={res.status if res else 'missing'}).",
                impact="low" if platform in (SocialPlatform.FACEBOOK, SocialPlatform.X) else "medium",
            )
            return []

        signals: list[SocialPostSignal] = []
        for idx, item in enumerate(items):
            title = item.get("title")
            text = (item.get("text") or title or "").strip()
            combined_text = f"{title or ''} {text}".strip()
            sentiment, score = score_text_sentiment(combined_text)

            published_at = self._parse_timestamp(item.get("created_at"), item.get("created_utc"))
            community = (
                item.get("subreddit")
                or item.get("group_name")
                or item.get("community")
            )
            cid = ctx.citations.register(
                title=title or f"{platform.value} post {item.get('id') or idx + 1}",
                url=item.get("url"),
                source_type=SourceType.COMMUNITY_THREAD,
                publisher=platform.value,
                author=item.get("author") or item.get("author_id"),
                published_at=published_at,
                snippet=text,
                confidence=0.7,
            )
            signals.append(
                SocialPostSignal(
                    platform=platform,
                    external_id=str(item.get("id") or f"{platform.value}_{idx}"),
                    title=title,
                    author_or_handle=item.get("author") or item.get("author_id"),
                    community_or_channel=community,
                    content_excerpt=text[:500],
                    url=item.get("url"),
                    published_at=published_at,
                    engagement=EngagementMetrics(
                        likes=int(item.get("likes") or 0),
                        comments=int(item.get("num_comments") or item.get("comments") or 0),
                        shares=int(item.get("shares") or 0),
                        score=int(item.get("score") or item.get("points") or 0),
                    ),
                    sentiment=sentiment,
                    sentiment_score=score,
                    topics=[topic],
                    citation_id=cid,
                )
            )
        return signals

    def _build_youtube(
        self, res: ProviderFetchResult | None, ctx: RunContext
    ) -> list[YouTubeStartupInsight]:
        items = res.items if res else []
        if not items:
            ctx.add_unknown(
                topic="youtube_startup_insights",
                question="No YouTube startup videos retrieved (set YOUTUBE_API_KEY for live insights).",
                impact="low",
            )
            return []

        insights: list[YouTubeStartupInsight] = []
        for item in items:
            title = item.get("title") or "Untitled video"
            desc = item.get("description") or ""
            sentiment, _ = score_text_sentiment(f"{title} {desc}")
            cid = ctx.citations.register(
                title=f"YouTube: {title}",
                url=item.get("url"),
                source_type=SourceType.VIDEO,
                publisher="YouTube",
                author=item.get("channel"),
                published_at=parse_iso_datetime(item.get("published_at")),
                snippet=desc,
                confidence=0.7,
            )
            insights.append(
                YouTubeStartupInsight(
                    title=title,
                    channel=item.get("channel"),
                    published_at=parse_iso_datetime(item.get("published_at")),
                    views=int(item.get("views") or 0),
                    key_takeaways=[desc[:240]] if desc else [title],
                    sentiment=sentiment,
                    url=item.get("url"),
                    citation_id=cid,
                )
            )
        return insights

    def _compute_community_sentiment(
        self,
        posts: list[SocialPostSignal],
        launches: list[ProductHuntLaunch],
        videos: list[YouTubeStartupInsight],
        ctx: RunContext,
    ) -> SentimentBreakdown:
        if not posts and not launches and not videos:
            ctx.add_unknown(
                topic="community_sentiment",
                question="Insufficient retrieved social signals to compute community sentiment.",
                impact="medium",
            )
            return SentimentBreakdown(
                methodology_note="Zero social items retrieved; no sentiment inferred.",
            )

        counts = {
            SentimentLabel.POSITIVE: 0,
            SentimentLabel.NEUTRAL: 0,
            SentimentLabel.NEGATIVE: 0,
            SentimentLabel.MIXED: 0,
        }
        scores: list[float] = []
        by_platform_map: dict[SocialPlatform, list[float]] = {}
        pos_themes: list[str] = []
        neg_themes: list[str] = []

        for post in posts:
            counts[post.sentiment] += 1
            scores.append(post.sentiment_score)
            by_platform_map.setdefault(post.platform, []).append(post.sentiment_score)
            label_text = (post.title or post.content_excerpt)[:100]
            if post.sentiment == SentimentLabel.POSITIVE and len(pos_themes) < 5:
                pos_themes.append(label_text)
            elif post.sentiment == SentimentLabel.NEGATIVE and len(neg_themes) < 5:
                neg_themes.append(label_text)

        avg = round(sum(scores) / len(scores), 3) if scores else 0.0
        overall = self._label_from_score(avg, counts)

        platform_summaries = [
            PlatformSentimentSummary(
                platform=plat,
                item_count=len(p_scores),
                average_score=round(sum(p_scores) / len(p_scores), 3),
                dominant_sentiment=self._label_from_score(
                    sum(p_scores) / len(p_scores), None
                ),
            )
            for plat, p_scores in by_platform_map.items()
        ]

        if counts[SentimentLabel.POSITIVE] > 0 and counts[SentimentLabel.NEGATIVE] > 0:
            ctx.add_conflict(
                topic="community_sentiment",
                claim_a=f"{counts[SentimentLabel.POSITIVE]} positive community signal(s) observed.",
                claim_b=f"{counts[SentimentLabel.NEGATIVE]} negative community signal(s) observed.",
                source_ids=[p.citation_id for p in posts[:6]],
                resolution_note="Review negative threads directly to identify adoption blockers.",
            )

        ctx.add_evidence(
            statement=(
                f"Analyzed {len(posts)} social post(s): overall sentiment={overall.value} "
                f"(avg_score={avg})."
            ),
            category=ClaimCategory.FACT,
            confidence=0.7,
            citation_ids=[p.citation_id for p in posts[:5]],
        )

        return SentimentBreakdown(
            overall_sentiment=overall,
            overall_score=avg,
            total_items_analyzed=len(posts),
            positive_count=counts[SentimentLabel.POSITIVE],
            neutral_count=counts[SentimentLabel.NEUTRAL],
            negative_count=counts[SentimentLabel.NEGATIVE],
            mixed_count=counts[SentimentLabel.MIXED],
            by_platform=platform_summaries,
            top_positive_themes=pos_themes,
            top_negative_themes=neg_themes,
            methodology_note="Deterministic lexicon-based polarity scoring over retrieved social excerpts.",
        )

    def _track_competitors(
        self,
        request: SocialIntelligenceRequest,
        all_posts: list[SocialPostSignal],
        linkedin_updates: list[LinkedInCompanyUpdate],
        launches: list[ProductHuntLaunch],
        results: dict[str, ProviderFetchResult],
        ctx: RunContext,
    ) -> list[CompetitorSocialActivity]:
        if not request.competitors:
            ctx.add_unknown(
                topic="competitor_social_tracking",
                question="Which competitors should be tracked across social channels?",
                impact="medium",
            )
            return []

        tracked: list[CompetitorSocialActivity] = []
        for comp in request.competitors:
            comp_lower = comp.lower()
            extra_hn = self._normalize_posts(
                SocialPlatform.HACKER_NEWS, results.get(f"comp_hn:{comp}"), ctx, comp
            )
            extra_reddit = self._normalize_posts(
                SocialPlatform.REDDIT, results.get(f"comp_reddit:{comp}"), ctx, comp
            )

            seen_ids: set[str] = set()
            matched_posts: list[SocialPostSignal] = []
            for post in [*all_posts, *extra_hn, *extra_reddit]:
                haystack = f"{post.title or ''} {post.content_excerpt}".lower()
                if comp_lower in haystack and post.citation_id not in seen_ids:
                    seen_ids.add(post.citation_id)
                    matched_posts.append(post)

            matched_li = [
                u for u in linkedin_updates if comp_lower in u.company_name.lower()
            ]
            matched_ph = [
                l
                for l in launches
                if comp_lower in l.name.lower() or comp_lower in l.tagline.lower()
            ]

            platforms: list[SocialPlatform] = sorted(
                {
                    *(p.platform for p in matched_posts),
                    *([SocialPlatform.LINKEDIN] if matched_li else []),
                    *([SocialPlatform.PRODUCT_HUNT] if matched_ph else []),
                },
                key=lambda p: p.value,
            )

            highlights = [
                *(p.title or p.content_excerpt[:120] for p in matched_posts[:4]),
                *(u.post_excerpt[:120] for u in matched_li[:2]),
                *(f"Product Hunt: {l.name} ({l.votes_count} votes)" for l in matched_ph[:2]),
            ]
            cids = [
                *(p.citation_id for p in matched_posts),
                *(u.citation_id for u in matched_li),
                *(l.citation_id for l in matched_ph),
            ]
            avg_score = (
                sum(p.sentiment_score for p in matched_posts) / len(matched_posts)
                if matched_posts
                else 0.0
            )
            gaps: list[str] = []
            if not highlights:
                gaps.append(f"No social mentions retrieved for {comp} across active providers.")
                ctx.add_unknown(
                    topic=f"competitor_social:{comp}",
                    question=f"No live social signals observed for {comp}.",
                    impact="medium",
                )

            tracked.append(
                CompetitorSocialActivity(
                    competitor_name=comp,
                    platforms_observed=platforms,
                    mention_count=len(cids),
                    recent_highlights=highlights,
                    messaging_themes=[u.strategic_signal for u in matched_li[:3]],
                    launch_or_campaign_signals=[
                        f"{l.name}: {l.tagline}" for l in matched_ph[:3]
                    ],
                    audience_sentiment=self._label_from_score(avg_score, None),
                    citation_ids=cids,
                    evidence_gaps=gaps,
                )
            )
        return tracked

    @staticmethod
    def _parse_timestamp(raw_iso: Any, created_utc: Any) -> datetime | None:
        if raw_iso:
            dt = parse_iso_datetime(str(raw_iso))
            if dt:
                return dt
        if created_utc is not None:
            try:
                return datetime.fromtimestamp(float(created_utc), tz=timezone.utc)
            except (TypeError, ValueError):
                return None
        return None

    @staticmethod
    def _label_from_score(
        avg: float, counts: dict[SentimentLabel, int] | None
    ) -> SentimentLabel:
        if counts and counts[SentimentLabel.POSITIVE] > 0 and counts[SentimentLabel.NEGATIVE] > 0:
            if abs(avg) < 0.15:
                return SentimentLabel.MIXED
        if avg >= 0.2:
            return SentimentLabel.POSITIVE
        if avg <= -0.2:
            return SentimentLabel.NEGATIVE
        return SentimentLabel.NEUTRAL
