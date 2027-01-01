from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field

from app.schemas.evidence import (
    AgentRunMetadata,
    EvidenceGap,
    EvidenceItem,
    SourceCitation,
    SourceConflict,
)


class SocialCapability(str, Enum):
    """All 9 capabilities of the Social Intelligence agent."""

    PRODUCT_HUNT_MONITORING = "product_hunt_monitoring"
    LINKEDIN_COMPANY_UPDATES = "linkedin_company_updates"
    REDDIT_DISCUSSIONS = "reddit_discussions"
    FACEBOOK_COMMUNITIES = "facebook_communities"
    X_TRENDS = "x_trends"
    HACKER_NEWS = "hacker_news"
    YOUTUBE_STARTUP_INSIGHTS = "youtube_startup_insights"
    COMMUNITY_SENTIMENT = "community_sentiment"
    COMPETITOR_SOCIAL_TRACKING = "competitor_social_tracking"


class SocialPlatform(str, Enum):
    """Supported social intelligence platforms."""

    PRODUCT_HUNT = "product_hunt"
    LINKEDIN = "linkedin"
    REDDIT = "reddit"
    FACEBOOK = "facebook"
    X = "x"
    HACKER_NEWS = "hacker_news"
    YOUTUBE = "youtube"


class SentimentLabel(str, Enum):
    """Normalized sentiment polarity."""

    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"
    MIXED = "mixed"


class SocialIntelligenceRequest(BaseModel):
    """Input contract for the Social Intelligence agent."""

    project_id: str | None = None
    topic: str = Field(..., min_length=2)
    keywords: list[str] = Field(default_factory=list)
    competitors: list[str] = Field(default_factory=list)
    subreddits: list[str] = Field(default_factory=list)
    linkedin_companies: list[str] = Field(default_factory=list)
    facebook_groups: list[str] = Field(default_factory=list)
    capabilities: list[SocialCapability] = Field(
        default_factory=lambda: list(SocialCapability)
    )
    lookback_days: int = Field(default=30, ge=1, le=365)
    max_items_per_platform: int = Field(default=10, ge=1, le=50)


class EngagementMetrics(BaseModel):
    """Normalized engagement counts across social platforms."""

    likes: int = 0
    comments: int = 0
    shares: int = 0
    score: int = 0
    views: int = 0


class SocialPostSignal(BaseModel):
    """Normalized social signal from Reddit, Facebook, X, Hacker News, etc."""

    platform: SocialPlatform
    external_id: str
    title: str | None = None
    author_or_handle: str | None = None
    community_or_channel: str | None = None
    content_excerpt: str
    url: str | None = None
    published_at: datetime | None = None
    engagement: EngagementMetrics = Field(default_factory=EngagementMetrics)
    sentiment: SentimentLabel = SentimentLabel.NEUTRAL
    sentiment_score: float = Field(default=0.0, ge=-1.0, le=1.0)
    topics: list[str] = Field(default_factory=list)
    citation_id: str


class ProductHuntLaunch(BaseModel):
    """Tracked launch signal from Product Hunt."""

    name: str
    tagline: str
    description: str = ""
    website: str | None = None
    votes_count: int = 0
    comments_count: int = 0
    reviews_count: int = 0
    reviews_rating: float | None = None
    matched_terms: list[str] = Field(default_factory=list)
    topics: list[str] = Field(default_factory=list)
    launched_at: datetime | None = None
    makers: list[str] = Field(default_factory=list)
    url: str | None = None
    citation_id: str


class LinkedInCompanyUpdate(BaseModel):
    """Company update or post tracked from LinkedIn."""

    company_name: str
    post_excerpt: str
    post_type: str = "company_update"
    published_at: datetime | None = None
    engagement: EngagementMetrics = Field(default_factory=EngagementMetrics)
    strategic_signal: str
    url: str | None = None
    citation_id: str


class YouTubeStartupInsight(BaseModel):
    """Startup insight extracted from YouTube video metadata/transcripts."""

    title: str
    channel: str | None = None
    published_at: datetime | None = None
    views: int = 0
    key_takeaways: list[str] = Field(default_factory=list)
    sentiment: SentimentLabel = SentimentLabel.NEUTRAL
    url: str | None = None
    citation_id: str


class PlatformSentimentSummary(BaseModel):
    """Sentiment rollup for a single social platform."""

    platform: SocialPlatform
    item_count: int = 0
    average_score: float = 0.0
    dominant_sentiment: SentimentLabel = SentimentLabel.NEUTRAL


class SentimentBreakdown(BaseModel):
    """Cross-platform community sentiment analysis."""

    overall_sentiment: SentimentLabel = SentimentLabel.NEUTRAL
    overall_score: float = Field(default=0.0, ge=-1.0, le=1.0)
    total_items_analyzed: int = 0
    positive_count: int = 0
    neutral_count: int = 0
    negative_count: int = 0
    mixed_count: int = 0
    by_platform: list[PlatformSentimentSummary] = Field(default_factory=list)
    top_positive_themes: list[str] = Field(default_factory=list)
    top_negative_themes: list[str] = Field(default_factory=list)
    methodology_note: str


class CompetitorSocialActivity(BaseModel):
    """Aggregated social footprint and messaging signals per competitor."""

    competitor_name: str
    platforms_observed: list[SocialPlatform] = Field(default_factory=list)
    mention_count: int = 0
    recent_highlights: list[str] = Field(default_factory=list)
    messaging_themes: list[str] = Field(default_factory=list)
    launch_or_campaign_signals: list[str] = Field(default_factory=list)
    audience_sentiment: SentimentLabel = SentimentLabel.NEUTRAL
    citation_ids: list[str] = Field(default_factory=list)
    evidence_gaps: list[str] = Field(default_factory=list)


class SocialIntelligenceReport(BaseModel):
    """Complete structured output from the Social Intelligence agent."""

    run_id: str | None = None
    output_schema_version: int = 1
    project_id: str | None = None
    topic: str
    product_hunt_launches: list[ProductHuntLaunch] = Field(default_factory=list)
    linkedin_updates: list[LinkedInCompanyUpdate] = Field(default_factory=list)
    reddit_discussions: list[SocialPostSignal] = Field(default_factory=list)
    facebook_communities: list[SocialPostSignal] = Field(default_factory=list)
    x_trends: list[SocialPostSignal] = Field(default_factory=list)
    hacker_news_discussions: list[SocialPostSignal] = Field(default_factory=list)
    youtube_insights: list[YouTubeStartupInsight] = Field(default_factory=list)
    community_sentiment: SentimentBreakdown | None = None
    competitor_social_tracking: list[CompetitorSocialActivity] = Field(
        default_factory=list
    )
    citations: list[SourceCitation] = Field(default_factory=list)
    evidence_items: list[EvidenceItem] = Field(default_factory=list)
    conflicts: list[SourceConflict] = Field(default_factory=list)
    unknowns: list[EvidenceGap] = Field(default_factory=list)
    metadata: AgentRunMetadata
