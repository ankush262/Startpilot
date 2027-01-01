import hashlib
import math
import re
from typing import Protocol

import httpx

from app.core.config import Settings

_WORD_RE = re.compile(r"[a-z0-9]{2,}")


def local_semantic_embedding(text: str, dims: int = 128) -> list[float]:
    """Deterministic zero-dependency projection combining word & trigram features."""
    vec = [0.0] * dims
    tokens = _WORD_RE.findall(text.lower())
    if not tokens:
        return vec

    for tok in tokens:
        _add_feature(vec, f"w:{tok}", 1.5, dims)
        if len(tok) >= 4:
            for i in range(len(tok) - 2):
                _add_feature(vec, f"g:{tok[i:i+3]}", 0.5, dims)

    norm = math.sqrt(sum(v * v for v in vec))
    if norm == 0.0:
        return vec
    return [v / norm for v in vec]


def _add_feature(vec: list[float], feature: str, weight: float, dims: int) -> None:
    digest = hashlib.blake2b(feature.encode("utf-8"), digest_size=8).digest()
    idx = int.from_bytes(digest[:4], "little") % dims
    sign = 1.0 if (digest[4] & 1) == 0 else -1.0
    vec[idx] += sign * weight


def cosine_similarity(a: list[float], b: list[float]) -> float:
    """Compute bounded cosine similarity in [0.0, 1.0] for two equal-length vectors."""
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0.0 or nb == 0.0:
        return 0.0
    raw = dot / (na * nb)
    return max(0.0, min(1.0, (raw + 1.0) / 2.0))


class EmbeddingProvider(Protocol):
    """Port interface for dense text embeddings."""

    async def embed_texts(self, texts: list[str]) -> list[list[float]]: ...


class DefaultEmbeddingProvider:
    """Uses Gemini or OpenAI embeddings when configured, falling back locally."""

    def __init__(self, settings: Settings | None = None, *, use_remote: bool = False) -> None:
        self._settings = settings
        self._use_remote = use_remote

    async def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """Embed a batch of texts into normalized vectors."""
        if not texts:
            return []

        if self._use_remote and self._settings and self._settings.gemini_api_key:
            try:
                vectors: list[list[float]] = []
                async with httpx.AsyncClient(
                    timeout=self._settings.http_timeout_seconds
                ) as client:
                    for text in texts:
                        resp = await client.post(
                            "https://generativelanguage.googleapis.com/v1beta/models/text-embedding-004:embedContent",
                            headers={
                                "Content-Type": "application/json",
                                "x-goog-api-key": self._settings.gemini_api_key,
                            },
                            json={"content": {"parts": [{"text": text[:4000]}]}},
                        )
                        resp.raise_for_status()
                        vectors.append(resp.json()["embedding"]["values"])
                return vectors
            except Exception:
                pass

        return [local_semantic_embedding(t) for t in texts]
