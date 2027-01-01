from dataclasses import dataclass, field
from datetime import datetime, timezone
import hashlib
import re
from typing import Any

from app.schemas.evidence import SourceCitation, SourceType
from app.schemas.social_intelligence import SentimentLabel


@dataclass
class ProviderFetchResult:
    """Normalized return envelope for external data tool calls."""

    provider_name: str
    status: str  # live | unconfigured | error
    items: list[dict[str, Any]] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


class CitationRegistry:
    """Deduplicating registry that issues stable citation IDs for an agent run."""

    def __init__(self, default_jurisdiction: str = "Global") -> None:
        self._default_jurisdiction = default_jurisdiction
        self._citations: dict[str, SourceCitation] = {}
        self._key_to_id: dict[str, str] = {}

    def register(
        self,
        *,
        title: str,
        source_type: SourceType,
        url: str | None = None,
        publisher: str | None = None,
        author: str | None = None,
        published_at: datetime | None = None,
        jurisdiction: str | None = None,
        snippet: str | None = None,
        confidence: float = 0.7,
    ) -> str:
        """Store or reuse a citation and return its source_id."""
        dedup_key = f"{source_type.value}:{url or title}".lower().strip()
        if dedup_key in self._key_to_id:
            return self._key_to_id[dedup_key]

        digest = hashlib.sha1(dedup_key.encode("utf-8")).hexdigest()[:10]
        source_id = f"src_{digest}"
        citation = SourceCitation(
            source_id=source_id,
            title=title.strip() or "Untitled source",
            url=url,
            source_type=source_type,
            publisher=publisher,
            author=author,
            published_at=published_at,
            retrieved_at=datetime.now(timezone.utc),
            jurisdiction=jurisdiction or self._default_jurisdiction,
            snippet=snippet[:500] if snippet else None,
            confidence=max(0.0, min(1.0, confidence)),
        )
        self._citations[source_id] = citation
        self._key_to_id[dedup_key] = source_id
        return source_id

    def all(self) -> list[SourceCitation]:
        """Return all registered citations in insertion order."""
        return list(self._citations.values())


_POSITIVE_WORDS = frozenset({
    "love", "great", "awesome", "amazing", "helpful", "fast", "clean", "best",
    "recommend", "solid", "impressive", "useful", "solved", "reliable", "easy",
    "smooth", "growth", "traction", "win", "breakthrough", "promising", "good",
})

_NEGATIVE_WORDS = frozenset({
    "hate", "bad", "slow", "broken", "buggy", "expensive", "overpriced", "hard",
    "confusing", "useless", "terrible", "worst", "frustrating", "pain", "issue",
    "problem", "fail", "failing", "crash", "spam", "scam", "blocked", "poor",
})

_NEGATIONS = frozenset({"not", "no", "never", "hardly", "barely", "isnt", "dont"})
_TOKEN_RE = re.compile(r"[a-z0-9']+")


def score_text_sentiment(text: str) -> tuple[SentimentLabel, float]:
    """Deterministically score sentiment polarity in [-1.0, 1.0] from text."""
    if not text:
        return SentimentLabel.NEUTRAL, 0.0

    tokens = _TOKEN_RE.findall(text.lower().replace("'", ""))
    pos_hits = 0
    neg_hits = 0

    for idx, token in enumerate(tokens):
        negated = idx > 0 and tokens[idx - 1] in _NEGATIONS
        if token in _POSITIVE_WORDS:
            if negated:
                neg_hits += 1
            else:
                pos_hits += 1
        elif token in _NEGATIVE_WORDS:
            if negated:
                pos_hits += 1
            else:
                neg_hits += 1

    total = pos_hits + neg_hits
    if total == 0:
        return SentimentLabel.NEUTRAL, 0.0

    score = round((pos_hits - neg_hits) / total, 3)
    if pos_hits > 0 and neg_hits > 0 and abs(score) < 0.25:
        return SentimentLabel.MIXED, score
    if score >= 0.2:
        return SentimentLabel.POSITIVE, score
    if score <= -0.2:
        return SentimentLabel.NEGATIVE, score
    return SentimentLabel.NEUTRAL, score


def parse_iso_datetime(raw: str | None) -> datetime | None:
    """Best-effort ISO-8601 timestamp parser returning UTC-aware datetimes."""
    if not raw:
        return None
    try:
        cleaned = raw.strip().replace("Z", "+00:00")
        dt = datetime.fromisoformat(cleaned)
        if dt.tzinfo is None:
            return dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    except ValueError:
        return None
